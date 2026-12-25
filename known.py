"""Is this pair already known? Run it before you tell anyone about a join. No packages, no network.

  python known.py K.6765                 what the registry says about one piece
  python known.py K.6765 "K 08464"       ... and whether the two are already on record together
  python known.py --file pairs.csv       many pairs, one "A,B" per line (a line with other text, such as a heading, stops the run)

Numbers may be written as in eBL, CDLI or by hand: K.6765, K 06765, k6765; Rm-II.33, Rm 2, 33; 1881,0204.210, 1881-02-04, 0210, 81-2-4, 210.

It reads known-joins/, a list of joins that others have stated, with sources. The list is INCOMPLETE, so there is no answer "new". The best answer is
"not found in these sources", and then a person opens the eBL and CDLI pages, whose addresses are printed.

Own records: if you have a folder with single eBL records (one JSON or JSON.gz file per piece, as the site gives them), set EBL_RECORDS to it. The program
reads the joins from there too and says which pieces have no record. It downloads nothing, and the records do not belong in this repository.

Exit code: 0 nothing found, 1 there is something to read, 2 wrong input."""

import collections, csv, gzip, json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REG = ROOT / "known-joins"
COLUMNS = ["a", "b", "relation", "source", "source_id", "url", "stated_by", "stated_date", "checked_on"]
SAME = ("join", "same tablet (gap)", "same tablet (unspecified)")  # stated as one tablet
RELATIONS = SAME + ("suggested", "rejected")
STATUS = {  # known-joins/contradicted.csv: our own marks, the lines of the sources stay as they are
    "text contradicts": "the same place of the text survives on both pieces, so they look like two tablets",
    "source disagrees with itself": "the source also says the opposite",
    "our reading in doubt": "our program read this link out of a list in a remark, and that reading is in doubt",
}
MARKS = ["a", "b", "status", "source_id", "evidence", "checked_on"]
SOURCES = {"tlhdig": "TLHdig 0.4", "cdli": "CDLI catalogue, 2022", "ebl-2023": "eBL snapshot, 2023", "hepi": "named in hepi"}
EBL = {
    "K",
    "Sm",
    "DT",
    "Rm",
    "BM",
    "Si",
    "Th",
    "IM",
    "ND",
    "VAT",
    "CBS",
    "YBC",
    "NBC",
    "Ni",
    "N",
    "UM",
    "HS",
    "MMA",
}  # written K.1, not K 1
CASE = {x.lower(): x for x in EBL | {"Sp"}}


def tidy(s):
    """One spelling for the forms that differ most: dates of purchase, the numbered collections Rm-II, Rm-IV, Sp-II, Sp-III, and leading zeros."""
    s = re.sub(r"\s+", " ", s.replace("\u00a0", " ")).strip(" ;:+")
    s = re.sub(r"^(?:Bu|Th|Ki)\.? ?(?=(?:1[89])?\d\d-)", "", s, flags=re.I)
    m = re.match(r"^((?:1[89])?\d\d)-(\d{1,2})-(\d{1,2})(?: ?(Bu|Th|Ki|AH|A)\b\.?)? ?[,.] ?0*(\d+ ?[A-Za-z]?)$", s, re.I)
    if m and 1 <= int(m[2]) <= 12 and 1 <= int(m[3]) <= 31:
        mark = f".{m[4].upper()}" if (m[4] or "").upper() in ("AH", "A") else ""
        return f"{m[1] if len(m[1]) == 4 else '18' + m[1]},{int(m[2]):02d}{int(m[3]):02d}{mark}.{m[5]}"
    if re.match(r"^\d{4},\d{4}\.", s):
        return re.sub(r"\.0+(?=\d)", ".", s)
    roman = {"2": "II", "3": "III", "4": "IV"}
    s = re.sub(
        r"^(Rm|Sp)[ .-]*(IV|III|II|[234])(?:[.,] ?| )0*(\d+)",
        lambda m: f"{m[1].capitalize()}-{roman.get(m[2], m[2].upper())}.{m[3]}",
        s,
        flags=re.I,
    )
    return re.sub(r"(?<!\d)0+(?=\d)", "", s)


def show(s):
    """The spelling used in the registry: eBL style for the collections of EBL, otherwise as the source has it, without leading zeros."""
    s = tidy(s)
    m = re.match(r"^([A-Za-z]+)[ .,]*(\d.*)$", s)
    name = m and CASE.get(m[1].lower())
    if name or re.match(r"^\d{4},\d{4}\.", s):  # eBL writes K.3061.A, CDLI K 03061a
        return re.sub(r"(?<=\d)\.? ?([A-Za-z])$", lambda x: "." + x[1].upper(), f"{name}.{m[2]}" if name else s)
    return s


def key(s):
    """The same for every spelling of one number."""
    s = re.sub(r"^([a-z]+)(?=\d)", r"\1.", tidy(s).lower())
    s = re.sub(r"[\s.,/_-]+", ".", s).strip(".")
    return re.sub(r"(\d)\.([a-z])$", r"\1\2", s)


def rows():
    """Every line of the registry as a dict."""
    for f in sorted(REG.glob("*/links*.csv")):
        with open(f, encoding="utf8", newline="") as h:
            yield from csv.DictReader(h)


def marks():
    """Every line of contradicted.csv as a dict. An empty source_id: the mark is for the pair, whoever states it."""
    with open(REG / "contradicted.csv", encoding="utf8", newline="") as h:
        return list(csv.DictReader(h))


def own_records(folder):
    """({key: spelling} of the pieces with a record here, lines in the form of the registry). One level of files, no subfolders."""
    have, out = {}, []
    for f in sorted(Path(folder).expanduser().iterdir()):
        if not f.name.endswith((".json", ".json.gz")):
            continue
        with (gzip.open if f.suffix == ".gz" else open)(f, "rt", encoding="utf8") as h:
            d = json.load(h)
        num = lambda n: n if isinstance(n, str) else ".".join(x for x in (n["prefix"], n["number"], n["suffix"]) if x)
        if not isinstance(d, dict) or "joins" not in d or not (d.get("museumNumber") or d.get("_id")):
            print(f"  {f.name}: not a single eBL record with a field 'joins', skipped", file=sys.stderr)
            continue
        me = num(d.get("museumNumber") or d["_id"])
        have[key(me)] = me
        before = None  # the last piece; groups are separated by a gap, the pieces inside a group touch
        for g in d["joins"] or []:
            for k, x in enumerate(g):
                n = num(x["museumNumber"])
                if before and key(before) != key(n):
                    out.append(dict(a=before, b=n, relation="join" if k else "same tablet (gap)", source="your eBL records", source_id=me,
                                    url=f"https://www.ebl.lmu.de/library/{me}", note="" if x.get("isChecked", True) else "not checked by eBL"))  # fmt: skip
                before = n
    return have, out


class Registry:
    def __init__(self, records=None):
        self.by, self.name, self.up = collections.defaultdict(list), {}, {}
        self.have, own = own_records(records) if records else (None, [])
        self.mark = collections.defaultdict(list)
        for m in marks():
            self.mark[frozenset((key(m["a"]), key(m["b"])))].append(m)
        first = {}  # one record of CDLI or TLHdig describes one object, also when it lists the pieces under two sets of numbers
        for r in [*rows(), *own]:
            a, b = key(r["a"]), key(r["b"])
            self.name.setdefault(a, r["a"])
            self.name.setdefault(b, r["b"])
            self.by[a].append(r)
            self.by[b].append(r)
            if r["relation"] in SAME:
                self.up[self.root(a)] = self.root(b)
                if r["source"] in ("cdli", "tlhdig"):
                    x = first.setdefault((r["source"], r["source_id"].split(" ")[0] if r["source"] == "cdli" else r["source_id"]), a)
                    self.up[self.root(a)] = self.root(x)
        p = REG / "ebl-2023" / "pieces.txt"
        self.snapshot = {key(x) for x in p.read_text(encoding="utf8").split("\n") if x and x[0] != "#"} if p.exists() else set()
        self.open = collections.defaultdict(list)
        for f in sorted(REG.glob("*/unresolved*.csv")):
            with open(f, encoding="utf8", newline="") as h:
                for r in csv.DictReader(h):
                    for n in re.split(r"\(\+\)|[+&]|\(\?\)", r["as_written"]):
                        if re.search(r"\d", n):
                            self.open[key(n.strip(" ?"))].append(r)

    def root(self, x):
        self.up.setdefault(x, x)
        while self.up[x] != x:
            self.up[x] = self.up[self.up[x]]
            x = self.up[x]
        return x

    def tablet(self, x):
        """All pieces that the sources, taken together, put on one tablet with x."""
        r = self.root(key(x))
        return {y for y in self.up if self.root(y) == r}

    def pair(self, a, b):
        """verdict: same (stated, directly or through other pieces) | suggested | rejected | none; lines: what is said about these two pieces directly."""
        a, b = key(a), key(b)
        lines = [r for r in self.by.get(a, []) if {key(r["a"]), key(r["b"])} == {a, b}]
        kinds = {r["relation"] for r in lines}
        same = a != b and self.root(a) == self.root(b)
        return dict(verdict="same" if same else "suggested" if "suggested" in kinds else "rejected" if "rejected" in kinds else "none",
                    lines=lines, direct=bool(kinds & set(SAME)), disputed="rejected" in kinds and same)  # fmt: skip

    def doubts(self, a, b, source_id=None):
        """Our marks for a pair; with source_id those for this line of the registry."""
        L = self.mark.get(frozenset((key(a), key(b))), [])
        return [m for m in L if source_id is None or m["source_id"] in ("", source_id)]

    def path(self, a, b):
        """The shortest chain of stated links from a to b; [] if they are linked only by standing in one record under different numbers."""
        a, b = key(a), key(b)
        seen, queue = {a: None}, collections.deque([a])
        while queue:
            x = queue.popleft()
            if x == b:
                out = []
                while seen[x]:
                    out.append(seen[x][1])
                    x = seen[x][0]
                return out[::-1]
            for r in self.by.get(x, []):
                y = key(r["b"]) if key(r["a"]) == x else key(r["a"])
                if r["relation"] in SAME and y not in seen:
                    seen[y] = (x, r)
                    queue.append(y)
        return []


def doubt(m):
    return f"DOUBTED BY US, {m['status']}: {STATUS[m['status']]}. See {m['evidence']}"


def line(r, R=None):
    extra = "".join(f", {x}" for x in (r.get("stated_by"), r.get("stated_date"), r.get("note")) if x)
    return f"  {r['a']} and {r['b']}: {r['relation'].upper()}, {SOURCES.get(r['source'], r['source'])}, {r['source_id']}{extra}\n      {r['url']}" + "".join(
        f"\n      {doubt(m)}" for m in (R.doubts(r["a"], r["b"], r["source_id"]) if R else ())
    )


def piece(R, s):
    k = key(s)
    print(f"== {R.name.get(k, show(s))}")
    L = R.by.get(k, [])
    mates = sorted(R.tablet(s) - {k})
    if mates:
        print(f"  Stated to be one tablet with: {', '.join(R.name.get(x, x) for x in mates)}")
    for r in L:
        print(line(r, R))
    for r in R.open.get(k, []):
        print(f'  Not understood, please read it yourself: "{r["as_written"]}" ({r["reason"]})\n      {r["url"]}')
    hit = {r["source"] for r in L}
    print("  Where we looked:")
    for x in ("tlhdig", "cdli"):
        print(
            f"    {SOURCES[x]}: "
            + (
                "see above"
                if x in hit
                else "no join listed under this number. This list cannot tell whether the source has the piece at all"
            )
        )
    seen = (
        "see above"
        if "ebl-2023" in hit
        else "the piece is there, and its remarks name no join"
        if k in R.snapshot
        else "NO RECORD of this piece"
    )
    print(f"    {SOURCES['ebl-2023']}: {seen}. Its field for joins is empty for every piece, so only remarks were read")
    if R.have is None:
        print("    eBL today: NOT CHECKED. The registry has no current eBL records")
    elif k in R.have:
        print(
            "    Your eBL records: "
            + ("see above" if any(r["source"] == "your eBL records" for r in L) else "the record is there and lists no join")
        )
    else:
        print("    Your eBL records: NO RECORD of this piece, so its joins are unknown")
    print(f"    Open it yourself: https://www.ebl.lmu.de/library/{show(s).replace(' ', '%20')}")
    return bool(L or R.open.get(k))


def both(R, a, b):
    p = R.pair(a, b)
    A, B = (R.name.get(key(x), show(x)) for x in (a, b))
    if key(a) == key(b):
        print(f"\nThe two numbers are the same piece: {A}")
        return False
    print(f"\nPAIR {A} and {B}: ", end="")
    if p["verdict"] == "same":
        print("ALREADY KNOWN as one tablet" + ("" if p["direct"] else ", through other pieces or numbers"))
        if not p["direct"]:
            way = R.path(a, b)
            print(
                "\n".join(line(r, R) for r in way) if way else "  one source record lists both, under different sets of numbers: see the lines above"
            )
    elif p["verdict"] == "suggested":
        print("ALREADY SUGGESTED by someone, not stated as certain")
    elif p["verdict"] == "rejected":
        print("REJECTED by someone")
    else:
        print(
            "not found in these sources. This does NOT mean that it is new: the registry is incomplete. Open both eBL pages and the CDLI pages first"
        )
    if p["disputed"]:
        print("  THE SOURCES DISAGREE: at least one of them rejects this pair")
    if not p["lines"]:  # otherwise the marks stand under the lines
        for m in R.doubts(a, b):
            print("  " + doubt(m))
    for r in p["lines"]:
        print(line(r, R))
    return p["verdict"] != "none"


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    records = os.environ.get("EBL_RECORDS")
    if records and not Path(records).expanduser().is_dir():
        print("EBL_RECORDS is not a folder:", records)
        return 2
    if a[0] == "--file" and len(a) == 2:
        pairs = [
            [x.strip() for x in l.split(",")] if l.count(",") == 1 else next(csv.reader([l]))
            for l in Path(a[1]).read_text(encoding="utf8").split("\n")
            if l.strip()
        ]
        wrong = [p for p in pairs if len(p) != 2 or not all(re.search(r"\d", x) for x in p)]
        if wrong:
            print('these lines are not pairs (put a number with a comma in "quotes"):', wrong[:3])
            return 2
        R = Registry(records)
        found = 0
        for p in pairs:
            v = R.pair(*p)["verdict"]
            found += v != "none"
            print(
                f"{p[0]}\t{p[1]}\t{ {'same': 'already known', 'suggested': 'already suggested', 'rejected': 'rejected', 'none': 'not found in these sources'}[v] }"
            )
        print(f"{found} of {len(pairs)} pairs are on record. Look at each with: python known.py A B")
        return int(found > 0)
    if len(a) > 2 or not all(re.search(r"\d", x) for x in a):
        print('Give one or two numbers, each in quotes if it has a space: python known.py "Rm 2, 33" K.6765')
        return 2
    R = Registry(records)
    hit = [piece(R, x) for x in a]
    if len(a) == 2:
        hit.append(both(R, *a))
    return int(any(hit))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
