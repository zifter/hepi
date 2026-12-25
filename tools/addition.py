"""New material for an old question: reads a folder, checks its format, and joins it to the open data.

Usage: addition.py FOLDER    checks the format and prints the md5 of every file

The folder holds addition.json (what it is and where it comes from) and at least one of
  fragments.json              pieces, each written like a record of the eBL snapshot
  pairs.csv                   a,b,kind,type,sure,source: joins and copies stated by somebody
  cdli.atf + cdli_cat.csv     tablets in the format of CDLI (only I1 and G1 read them)
The format is explained in hypotheses/README.md. Plain Python without packages."""

import collections, csv, hashlib, io, json, re, sys
from datetime import date
from pathlib import Path

FIELDS = ("name", "version", "source", "licence", "date", "files")
FILES = ("fragments.json", "pairs.csv", "cdli.atf", "cdli_cat.csv")
COLUMNS = ["a", "b", "kind", "type", "sure", "source"]
CAT = ("id_text", "genre", "period", "museum_no", "accession_no")
PIECE = {  # what the programs read; a point leads into an inner record
    "_id": str, "atf": str, "signs": str, "notes.text": str, "introduction.text": str, "description": str, "publication": str, "genres": list,
    "width": dict, "length": dict, "thickness": dict, "script.period": str, "museumNumber.prefix": str, "museumNumber.number": str,
    "accession": str, "externalNumbers": dict, "collection": str,
}  # fmt: skip
SAME_TEXT = 10  # two records with the same signs, at least this many of them readable, are one piece recorded twice
# Nearly the same signs: one tablet recorded twice under two numbers, or a very good copy; nobody can tell from the text. src/near.py measures both
# errors on the open snapshot; log/2026-12-25-count-again-with-new-material.md has them. Chosen before any trial with planted doubles.
NEAR = 0.55  # twice the common rows of three signs, divided by the sum of both
LEAST = 10  # with fewer rows of three signs the text says nothing; such a piece is known by its numbers only
MODES = ("train", "test", "search")
SUPPORT = {"T7": MODES, "K1": MODES, "K2": ("test",), "I1": MODES, "G1": MODES}
READS = {i: ("fragments.json", "cdli.atf") if i in ("I1", "G1") else ("fragments.json", "pairs.csv") for i in SUPPORT}  # one of these must be there
NOT_HERE = {  # of the cards that run in full, why these cannot take new data yet
    ("K2", "train"): "K2 trains nothing: it is one fixed formula. Use --to test.",
    ("K2", "search"): "K2 searches nothing: it judges given pairs. Use --to test.",
    "K3": "continues.py chooses its two halves by itself, inside the tuning half; there is no way yet to hand it a new tablet.",
    "T3": "the encoder would have to learn again for every set of new texts, and its numbers differ from run to run; its folds also have to be frozen first.",
    "T4": "it stands on the encoder of T3, and its folds are dealt again whenever a tablet is added.",
    "T5": "its deciding number comes from folds that are dealt again whenever a tablet is added. The held-out part of it is in the table of T7.",
    "T6": "shift.py builds its own artificial breaks from the whole snapshot; new pieces would change the old cases too.",
    "T13": "it searches Hittite texts from TLHdig, which has another format.",
    "K6": "it judges Hittite pairs from TLHdig, which has another format.",
}

md5 = lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()
readable = lambda f: [s for s in f["signs"].split() if s != "X"]
LINE = re.compile(r"^\S+\.\s.*$")


def triples(lines):
    """Rows of three signs that follow each other and can be read. A sign is a name or a number; X and numbers below 0 are lost ones."""
    lost = lambda x: x == "X" or not isinstance(x, str) and x < 0
    return {tuple(l[k : k + 3]) for l in lines for k in range(len(l) - 2) if not any(map(lost, l[k : k + 3]))}


def nearest(new, old):
    """{new: old} for texts so alike that they may be one tablet. new: {name: triples}, old: pairs (name, triples)."""
    at, best = collections.defaultdict(list), {}
    for i, s in new.items():
        if len(s) >= LEAST:
            for t in s:
                at[t].append(i)
    for j, s in old:
        if len(s) >= LEAST:
            for i, n in collections.Counter(i for t in s if t in at for i in at[t]).items():
                x = 2 * n / (len(s) + len(new[i]))
                if i != j and x >= NEAR and x > best.get(i, (0,))[0]:
                    best[i] = x, j
    return {i: j for i, (_, j) in best.items()}


def get(d, path):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def piece_problems(f, n):
    if not isinstance(f, dict):
        return [f"fragments.json: piece {n}: not a record"]
    who = f"fragments.json: piece {n} ({f.get('_id', 'no _id')})"
    out = [f"{who}: '{k}' is missing or is not a {t.__name__}" for k, t in PIECE.items() if not isinstance(get(f, k), t)]
    if isinstance(f.get("_id"), str) and not re.fullmatch(r"[^\s.]+\.\S+", f["_id"]):
        out.append(f"{who}: the number must look like K.1234")
    if isinstance(f.get("genres"), list) and not all(isinstance(get(g, "category"), list) and g["category"] for g in f["genres"]):
        out.append(f"{who}: every genre needs a list 'category'")
    for k in ("width", "length", "thickness"):
        v = get(f, k + ".value")
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0):
            out.append(f"{who}: {k}.value must be a number of centimetres")
    return out


class Addition:
    """meta, pieces, pairs, tablets (CDLI: {number: (catalogue row, text)}), problems. Nothing may be counted while there are problems."""

    def __init__(s, folder):
        s.folder, s.meta, s.pieces, s.pairs, s.tablets, s.problems = Path(folder), {}, [], [], {}, []
        p = s.folder / "addition.json"
        if not p.is_file():
            s.problems.append(f"{p.name} is missing in {s.folder.name}: it says what the data are and where they come from")
            return
        try:
            s.meta = json.loads(p.read_text(encoding="utf8"))
        except ValueError as e:
            s.problems.append(f"addition.json is not valid JSON: {e}")
            return
        if not isinstance(s.meta, dict):
            s.meta = {}
        s.describe()
        for name, read in (("fragments.json", s.read_pieces), ("pairs.csv", s.read_pairs), ("cdli.atf", s.read_cdli)):
            if (s.folder / name).is_file():
                try:
                    read()
                except (ValueError, csv.Error) as e:
                    s.problems.append(f"{name}: cannot be read: {e}")

    def describe(s):
        m, bad = s.meta, s.problems
        bad += [f"addition.json: '{k}' is missing" for k in FIELDS if not m.get(k)]
        bad += [f"addition.json: '{k}' must be text" for k in FIELDS[:-1] if m.get(k) and not isinstance(m[k], str)]
        if isinstance(m.get("name"), str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", m["name"]):
            bad.append("addition.json: 'name' may hold small letters, digits and hyphens, such as new-joins-2027")
        if isinstance(m.get("version"), str) and not re.fullmatch(r"[A-Za-z0-9.]+", m["version"]):
            bad.append("addition.json: 'version' may hold letters, digits and points")
        try:
            date.fromisoformat(str(m.get("date")))
        except ValueError:
            bad.append("addition.json: 'date' must look like 2027-01-31")
        have = {n for n in FILES if (s.folder / n).is_file()}
        said = m.get("files") if isinstance(m.get("files"), dict) else {}
        if not have:
            bad.append("no data: add " + ", ".join(FILES[:2]) + " or " + " + ".join(FILES[2:]))
        if len(have & set(FILES[2:])) == 1:
            bad.append("cdli.atf and cdli_cat.csv belong together, one of them is missing")
        for n in sorted(have | set(said)):
            if n not in have:
                bad.append(f"addition.json names {n}, but there is no such data file")
            elif said.get(n) != md5(s.folder / n):
                why = "differs from the file; if you changed the data, raise the version too" if said.get(n) else "is missing"
                bad.append(f"addition.json: the md5 of {n} {why}. The file has {md5(s.folder / n)}")

    def read_pieces(s):
        s.pieces = json.loads((s.folder / "fragments.json").read_text(encoding="utf8"))
        if not isinstance(s.pieces, list):
            s.problems.append("fragments.json: must be a list of records")
            s.pieces = []
        for n, f in enumerate(s.pieces, 1):
            s.problems += piece_problems(f, n)

    def read_pairs(s):
        rows = list(csv.reader(io.StringIO((s.folder / "pairs.csv").read_text(encoding="utf8"))))
        if not rows or rows[0] != COLUMNS:
            s.problems.append("pairs.csv: the first line must be " + ",".join(COLUMNS))
            return
        for n, r in enumerate(rows[1:], 2):
            if len(r) != len(COLUMNS):
                s.problems.append(f"pairs.csv: line {n}: {len(r)} cells instead of {len(COLUMNS)}")
                continue
            d = {k: v.strip() for k, v in zip(COLUMNS, r)}
            for bad, what in (
                (not d["a"] or not d["b"], "both numbers are needed"),
                (d["kind"] not in ("join", "copy"), "kind must be join (one tablet) or copy (another tablet with the same text)"),
                (d["kind"] == "join" and d["type"] not in ("contact", "gap", "unknown"), "type of a join must be contact, gap or unknown"),
                (d["kind"] == "copy" and d["type"], "a copy has no type, leave it empty"),
                (d["sure"] not in ("yes", "no"), "sure must be yes or no"),
                (not d["source"], "say who stated it, or where"),
            ):
                if bad:
                    s.problems.append(f"pairs.csv: line {n}: {what}")
            s.pairs.append(d)

    def read_cdli(s):
        if not (s.folder / "cdli_cat.csv").is_file():
            return
        with open(s.folder / "cdli_cat.csv", encoding="utf8", newline="") as f:
            cat = list(csv.DictReader(f))
        lost = [k for k in CAT if cat and k not in cat[0]]
        if not cat or lost:
            s.problems.append("cdli_cat.csv: " + (f"columns missing: {', '.join(lost)}" if lost else "empty"))
            return
        rows = {"P" + r["id_text"].zfill(6): r for r in cat}
        for t in re.split(r"^(?=&)", (s.folder / "cdli.atf").read_text(encoding="utf8"), flags=re.M):
            if not t.strip():
                continue
            i = t[1:8]
            if not re.match(r"&P\d{6}\b", t):
                s.problems.append(f"cdli.atf: a text must begin with &P and six digits, not with '{t[:20].strip()}'")
            elif i not in rows:
                s.problems.append(f"cdli.atf: {i} is not in cdli_cat.csv")
            elif i in s.tablets:
                s.problems.append(f"cdli.atf: {i} occurs twice")
            else:
                s.tablets[i] = rows[i], t if t.endswith("\n") else t + "\n"

    def about(s):
        """What a record keeps of it."""
        return {k: s.meta[k] for k in FIELDS} | ({"url": s.meta["url"]} if s.meta.get("url") else {})

    def key(s):
        return hashlib.sha256(json.dumps(s.meta["files"], sort_keys=True).encode()).hexdigest()[:12]


def merge(old, add):
    """(new pieces, stated pairs, {reason: number dropped}). old: the snapshot as a list. An old piece is never replaced."""
    drop, keep, alias = collections.Counter(), [], {}
    known = {f["_id"].lower(): f["_id"] for f in old}
    lots = {f["accession"].lower(): f["_id"] for f in old if f["accession"]}
    text = {f["signs"]: f["_id"] for f in old if len(readable(f)) >= SAME_TEXT}
    for f in add.pieces:
        i, low = f["_id"], f["_id"].lower()
        lines = [l for l in f["atf"].split("\n") if LINE.match(l) and not l.startswith(("@", "$", "#", "//", "&"))]
        if low in known:
            drop["pieces already in the snapshot"] += 1
        elif low in lots:
            drop["pieces already in the snapshot under another number"] += 1
            alias[low] = lots[low]
        elif low in alias or low in {x["_id"].lower() for x in keep}:
            drop["pieces listed twice"] += 1
        elif not readable(f):
            drop["pieces without a readable sign"] += 1
        elif len(lines) != len(f["signs"].split("\n")):
            drop["pieces whose lines of text and lines of signs differ in number"] += 1
        elif f["signs"] in text:
            drop["pieces with exactly the text of another piece"] += 1
            alias[low] = text[f["signs"]]
        else:
            keep.append(f)
            if len(readable(f)) >= SAME_TEXT:
                text[f["signs"]] = i
    known |= {f["_id"].lower(): f["_id"] for f in keep}
    name = lambda x: known.get(x.lower()) or alias.get(x.lower())
    kinds = collections.defaultdict(set)
    for d in add.pairs:
        kinds[frozenset((name(d["a"]), name(d["b"])))].add(d["kind"])
    pairs, seen = [], set()
    for d in add.pairs:
        a, b = name(d["a"]), name(d["b"])
        k = frozenset((a, b))
        if not a or not b:
            drop["pairs with a piece that has no text here"] += 1
        elif a == b:
            drop["pairs of a piece with itself"] += 1
        elif len(kinds[k]) > 1:
            drop["pairs called both join and copy"] += 1
        elif k in seen:
            drop["pairs listed twice"] += 1
        else:
            seen.add(k)
            pairs.append(d | {"a": a, "b": b})
    return keep, pairs, dict(drop)


def merge_cdli(old, add, out):
    """Writes the CDLI files with the new tablets into the folder out. Returns (new numbers, {reason: number dropped})."""
    drop, keep, museum = collections.Counter(), {}, lambda r: re.sub(r"\W", "", (r["museum_no"] or "").lower())
    csv.field_size_limit(10**8)
    out.mkdir(parents=True, exist_ok=True)
    names = "cdliatf_unblocked.atf", "cdli_cat.csv"
    for n in names:
        (out / n).unlink(missing_ok=True)
    if not add.tablets:
        for n in names:
            (out / n).symlink_to((old / n).resolve())
        return [], {}
    ids, numbers = set(), set()
    with open(old / names[1], encoding="utf8", errors="replace", newline="") as f:
        r = csv.DictReader(f)
        head = r.fieldnames
        for x in r:
            ids.add("P" + x["id_text"].zfill(6))
            numbers.add(museum(x))
    numbers.discard("")
    for i, (row, t) in add.tablets.items():
        if i in ids:
            drop["CDLI tablets already in the catalogue"] += 1
        elif museum(row) in numbers:
            drop["CDLI tablets already in the catalogue under another number"] += 1
        else:
            keep[i] = row, t
            numbers |= {museum(row)} - {""}
    for n in names:
        raw = (old / n).read_bytes()
        with open(out / n, "wb") as f:
            f.write(raw + (b"" if raw.endswith(b"\n") else b"\n"))
    with open(out / names[0], "a", encoding="utf8") as f:
        f.writelines(t for _, t in keep.values())
    with open(out / names[1], "a", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, head, extrasaction="ignore", restval="", lineterminator="\n")
        w.writerows(r for r, _ in keep.values())
    return sorted(keep), dict(drop)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    a = Addition(sys.argv[1])
    for n in FILES:
        if (a.folder / n).is_file():
            print(f'"{n}": "{md5(a.folder / n)}"')
    print(*a.problems, sep="\n", end="\n" if a.problems else "")
    print(f"{len(a.pieces)} pieces, {len(a.pairs)} pairs, {len(a.tablets)} CDLI tablets, {len(a.problems)} problems")
    sys.exit(bool(a.problems))
