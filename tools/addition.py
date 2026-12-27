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

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import known

FIELDS = ("name", "version", "source", "licence", "date", "files")
FILES = ("fragments.json", "pairs.csv", "cdli.atf", "cdli_cat.csv")
COLUMNS = ["a", "b", "kind", "type", "sure", "source"]
CAT = ("id_text", "genre", "period", "museum_no", "accession_no")
PIECE = {  # what the programs read; a point leads into an inner record
    "_id": str, "atf": str, "signs": str, "notes.text": str, "introduction.text": str, "description": str, "publication": str, "genres": list,
    "width": dict, "length": dict, "thickness": dict, "script.period": str, "museumNumber.prefix": str, "museumNumber.number": str, "museumNumber.suffix": str,
    "accession": str, "externalNumbers": dict, "collection": str,
}  # fmt: skip
SAME_TEXT = 10  # two records with the same signs, at least this many of them readable, are one piece recorded twice
# Nearly the same signs: one tablet recorded twice under two numbers, or a very good copy; nobody can tell from the text. src/near.py measures both
# errors on the open snapshot; log/2026-12-25-count-again-with-new-material.md has them and the rules by which these numbers were chosen.
NEAR = 0.55  # twice the common rows of three signs, divided by the sum of both
INSIDE = 0.9  # or this share of the rows of a new text lies in one old text: a part of an old piece ...
ROWS = 20  # ... if both have at least so many rows
LEAST = 10  # with fewer rows of three signs the text says nothing; such a piece is known by its numbers only
BIGGEST = {"addition.json": 10**6, "fragments.json": 3 * 10**8, "pairs.csv": 10**8, "cdli.atf": 3 * 10**8, "cdli_cat.csv": 3 * 10**8}  # bytes
MODES = ("train", "test", "search")
SUPPORT = {"T7": MODES, "K1": MODES, "K2": ("test",), "I1": MODES, "G1": MODES}
READS = {i: ("fragments.json", "cdli.atf") if i in ("I1", "G1") else ("fragments.json", "pairs.csv") for i in SUPPORT}  # one of these must be there
NOT_HERE = {  # of the cards that run in full, why these cannot take new data yet; a newer card says it itself, in full.no_new_material
    ("K2", "train"): "K2 trains nothing: it is one fixed formula. Use --to test.",
    ("K2", "search"): "K2 searches nothing: it judges given pairs. Use --to test.",
    "K3": "continues.py chooses its two halves by itself, inside the tuning half; there is no way yet to hand it a new tablet.",
    "T3": "the encoder would have to learn again for every set of new texts, and its numbers differ from run to run; its folds also have to be frozen first.",
    "T4": "it stands on the encoder of T3, and its folds are dealt again whenever a tablet is added.",
    "T5": "its deciding number comes from folds that are dealt again whenever a tablet is added. The held-out part of it is in the table of T7.",
    "T6": "shift.py builds its own artificial breaks from the whole snapshot; new pieces would change the old cases too.",
    "T13": "it searches Hittite texts from TLHdig, which has another format.",
    "K6": "it judges Hittite pairs from TLHdig, which has another format.",
    "S7": "it reads sizes and field numbers from the CDLI catalogue, not texts, and new finds can tie two places into one, which would move tablets between the halves.",
}

md5 = lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()
readable = lambda f: [s for s in f["signs"].split() if s != "X"]
LINE = re.compile(r"^\S+\.\s.*$")


def triples(lines):
    """Rows of three signs that follow each other and can be read. A sign is a name or a number; X and numbers below 0 are lost ones."""
    lost = lambda x: x == "X" or not isinstance(x, str) and x < 0
    return {tuple(l[k : k + 3]) for l in lines for k in range(len(l) - 2) if not any(map(lost, l[k : k + 3]))}


def nearest(new, old):
    """{new: old} for texts so alike that they may be one tablet, or that the new one may be a part of the old one.
    new: {name: triples}, old: pairs (name, triples)."""
    at, best = collections.defaultdict(list), {}
    for i, s in new.items():
        if len(s) >= LEAST:
            for t in s:
                at[t].append(i)
    for j, s in old:
        if len(s) >= LEAST:
            for i, n in collections.Counter(i for t in s if t in at for i in at[t]).items():
                x = 2 * n / (len(s) + len(new[i]))
                part = min(len(s), len(new[i])) >= ROWS and n >= INSIDE * len(new[i])
                if i != j and (x >= NEAR or part) and x > best.get(i, (0,))[0]:
                    best[i] = x, j
    return {i: j for i, (_, j) in best.items()}


def get(d, path):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def writable(x):
    """JSON may hold half of a character, which no file can keep."""
    try:
        return bool(json.dumps(x, ensure_ascii=False).encode("utf8"))
    except UnicodeEncodeError:
        return False


def piece_problems(f, n):
    if not isinstance(f, dict):
        return [f"fragments.json: piece {n}: not a record"]
    who = f"fragments.json: piece {n} ({f.get('_id', 'no _id')})"
    if not writable(f):
        return [f"fragments.json: piece {n}: holds half of a character (a lone surrogate such as \\ud800)"]
    out = [f"{who}: '{k}' is missing or is not a {t.__name__}" for k, t in PIECE.items() if not isinstance(get(f, k), t)]
    if isinstance(f.get("_id"), str):
        if not re.fullmatch(r"[\w ,?-]+(\.[\w ,?-]+)+", f["_id"]) or not re.search(r"\d", f["_id"]) or len(f["_id"]) > 60:
            out.append(f"{who}: the number must look like K.1234")
        elif not out and f["_id"] != ".".join(x for x in map(f["museumNumber"].get, ("prefix", "number", "suffix")) if x):
            out.append(f"{who}: '_id' and 'museumNumber' name different pieces")
    word = lambda x: isinstance(x, str) and x.strip()
    if isinstance(f.get("genres"), list) and not all(isinstance(get(g, "category"), list) and g["category"] and all(map(word, g["category"])) for g in f["genres"]):
        out.append(f"{who}: every genre needs a list 'category' of words")
    if isinstance(f.get("externalNumbers"), dict) and not all(isinstance(v, str) for v in f["externalNumbers"].values()):
        out.append(f"{who}: every number in 'externalNumbers' must be text")
    for k in ("width", "length", "thickness"):
        v = get(f, k + ".value")
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v < 1000):  # NaN fails too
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
        s.problems += [f"{n}: larger than {b // 10**6} MB" for n, b in BIGGEST.items() if (s.folder / n).is_file() and (s.folder / n).stat().st_size > b]
        if s.problems:
            return
        try:
            s.meta = json.loads(p.read_text(encoding="utf8"))
        except (ValueError, RecursionError) as e:
            s.problems.append(f"addition.json is not valid JSON: {e}")
            return
        if not isinstance(s.meta, dict):
            s.meta = {}
        if not writable(s.meta):
            s.meta = {}
            s.problems.append("addition.json: holds half of a character (a lone surrogate such as \\ud800)")
            return
        s.describe()
        for name, read in (("fragments.json", s.read_pieces), ("pairs.csv", s.read_pairs), ("cdli.atf", s.read_cdli)):
            if (s.folder / name).is_file():
                try:
                    read()
                except (ValueError, csv.Error, RecursionError) as e:
                    s.problems.append(f"{name}: cannot be read: {e}")

    def describe(s):
        m, bad = s.meta, s.problems
        bad += [f"addition.json: '{k}' is missing" for k in FIELDS if not m.get(k)]
        bad += [f"addition.json: '{k}' must be text" for k in FIELDS[:-1] if m.get(k) and not isinstance(m[k], str)]
        if isinstance(m.get("name"), str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", m["name"]):
            bad.append("addition.json: 'name' may hold small letters, digits and hyphens, such as new-joins-2027")
        if isinstance(m.get("version"), str) and not re.fullmatch(r"[A-Za-z0-9.]+", m["version"]):
            bad.append("addition.json: 'version' may hold letters, digits and points")
        if m.get("url") and not re.fullmatch(r"https?://[^\s<>\"]+", str(m["url"])):
            bad.append("addition.json: 'url' must begin with https:// or http://")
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
                (not all(re.search(r"\d", d[k]) for k in "ab"), "both numbers are needed"),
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
            cat = list(csv.DictReader(f, restkey="too many"))
        lost = [k for k in CAT if cat and k not in cat[0]]
        if not cat or lost:
            s.problems.append("cdli_cat.csv: " + (f"columns missing: {', '.join(lost)}" if lost else "empty"))
            return
        rows = {}
        for n, r in enumerate(cat, 1):
            i = "P" + (r["id_text"] or "").strip().zfill(6)
            if None in r.values() or "too many" in r:
                s.problems.append(f"cdli_cat.csv: row {n}: not as many cells as the first line")
            elif not re.fullmatch(r"P\d{6}", i) or i in rows:
                s.problems.append(f"cdli_cat.csv: row {n}: id_text must be a number of up to six digits, each only once")
            else:
                rows[i] = r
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


def numbers(text):
    """The keys of all museum numbers in one cell: "BM 012345 + 33333" names two pieces. A number without a collection says nothing."""
    out, letters = set(), ""
    for x in re.split(r"[+&;=]", re.sub(r"\([^()]*\)", lambda m: "+" if m[0] == "(+)" else " ", text or "")):
        x = x.strip()
        if re.fullmatch(r"\d+ ?[A-Za-z]?", x):
            x = letters and f"{letters} {x}"
        elif m := re.match(r"(\d+-\d+-\d+(?: ?[A-Z]+)?,|[^\d]*[^\W\d][^\d]*(?=\d))", x):  # 1881-02-04, 210 + 211 or BM 33 + 34
            letters = m[0].strip(" .")
        if re.search(r"\d", x) and not re.search(r"\bn\.?n\b", x):
            out.add(known.key(x))
    return out


ANOTHER = "pieces already in the snapshot under another number"


def merge(old, add):
    """(new pieces, stated pairs, {reason: number dropped}, what is left of the dropped ones). old: the snapshot as a list. An old piece is never replaced.

    The last part keeps what says "one tablet", also from a dropped piece or pair, so that no link between two tablets is lost:
      ties    pairs of numbers, one tablet     gone   dropped records; their remarks are still read
      twins   new pieces with nearly the same text; both stay, and count as one tablet     short   new pieces with too little text to compare
      names   the keys of all numbers named here that are not in the snapshot, to know them again after a test"""
    drop, keep, gone, alias, ties = collections.Counter(), [], [], {}, []
    key, rows = known.key, lambda f: [l.split() for l in f["signs"].split("\n")]
    ids = {key(f["_id"]): f["_id"] for f in old}
    for f in old:
        for k in numbers(f["accession"]):
            ids.setdefault(k, f["_id"])
    text = {f["signs"]: f["_id"] for f in old if len(readable(f)) >= SAME_TEXT}
    signs = {x for f in old for x in f["signs"].split()}
    T = {n: triples(rows(f)) for n, f in enumerate(add.pieces)}
    near = nearest(T, ((f["_id"], triples(rows(f))) for f in old))
    here = {f["_id"].lower() for f in old}
    mine, short = {}, 0
    for n, f in enumerate(add.pieces):
        i, k = f["_id"], key(f["_id"])
        lots = {k} | numbers(f["accession"])
        lines = [l for l in f["atf"].split("\n") if LINE.match(l) and not l.startswith(("@", "$", "#", "//", "&"))]
        strange, same = {x for x in readable(f)} - signs, None
        if i.lower() in here:
            why = "pieces already in the snapshot"
        elif same := next((ids[x] for x in sorted(lots) if x in ids), None):
            why = ANOTHER
        elif same := next((mine[x] for x in sorted(lots) if x in mine), None):
            why = "pieces listed twice"
        elif not readable(f):
            why = "pieces without a readable sign"
        elif len(lines) != len(f["signs"].split("\n")):
            why = "pieces whose lines of text and lines of signs differ in number"
        elif 2 * len(strange) > len(set(readable(f))):
            why = "pieces with signs that the snapshot does not know"
        elif same := text.get(f["signs"]):
            why = "pieces with exactly the text of another piece"
        elif n in near:
            why, same = "pieces with nearly the text of an old piece, or a part of it: recorded twice, or a very good copy", near[n]
        else:
            keep.append(f)
            short += len(T[n]) < LEAST
            mine |= dict.fromkeys(lots, i)
            if len(readable(f)) >= SAME_TEXT:
                text[f["signs"]] = i
            continue
        drop[why] += 1
        gone.append(f)
        if same:
            ties.append([i, same])
            alias |= dict.fromkeys(lots, same)
    name = lambda x: ids.get(key(x)) or mine.get(key(x)) or alias.get(key(x))
    kinds = collections.defaultdict(set)
    for d in add.pairs:
        kinds[frozenset((name(d["a"]), name(d["b"])))].add(d["kind"])
    pairs, seen = [], set()
    for d in add.pairs:
        a, b = name(d["a"]), name(d["b"])
        k = frozenset((a, b))
        if d["kind"] == "join":  # also if the pair is dropped below, sure or not: it may still be one tablet
            ties.append([a or known.show(d["a"]), b or known.show(d["b"])])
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
    new = {f["_id"]: triples(rows(f)) for f in keep}
    twins = sorted(map(list, nearest(new, new.items()).items()))
    names = {key(x[k]) for x in add.pairs for k in "ab"}
    for f in keep + gone:
        names |= {key(f["_id"])} | numbers(f["accession"]) | numbers(f["externalNumbers"].get("cdliNumber"))
    is_old = lambda k: (ids.get(k) or alias.get(k) or "").lower() in here
    rest = dict(ties=[t for t in ties if t[0] != t[1]], gone=gone, twins=twins, short=short, names=sorted(k for k in names if k and not is_old(k)))
    return keep, pairs, dict(drop), rest


def merge_cdli(old, add, out):
    """Writes the CDLI files with the new tablets into the folder out. Returns (new numbers, {reason: number dropped}, links): a cell
    with several museum numbers says that they are one tablet, also in a row that is thrown out; links are pairs (new number, old number or key).
    The texts themselves are compared later, in added.py texts: only there CDLI and eBL are written in the same signs."""
    drop, keep, museum = collections.Counter(), {}, lambda r: numbers(r["museum_no"]) | numbers(r["accession_no"])
    csv.field_size_limit(10**8)
    out.mkdir(parents=True, exist_ok=True)
    names = "cdliatf_unblocked.atf", "cdli_cat.csv"
    for n in names:
        (out / n).unlink(missing_ok=True)
    if not add.tablets:
        for n in names:
            (out / n).symlink_to((old / n).resolve())
        return [], {}, []
    asked = {i: museum(r) for i, (r, _) in add.tablets.items()}
    asked, who = {i: k for i, k in asked.items() if len(k) <= 12}, collections.defaultdict(set)  # manuscripts.py reads no longer lists either
    named = set().union(*asked.values())
    ids, taken = set(), set()
    with open(old / names[1], encoding="utf8", errors="replace", newline="") as f:
        r = csv.DictReader(f)
        head = r.fieldnames
        for x in r:
            ids.add("P" + x["id_text"].zfill(6))
            taken |= museum(x)
            for k in museum(x) & named:
                who[k].add("P" + x["id_text"].zfill(6))
    for i, (row, t) in add.tablets.items():
        if i in ids:
            drop["CDLI tablets already in the catalogue"] += 1
        elif museum(row) & taken:
            drop["CDLI tablets already in the catalogue under another number"] += 1
        else:
            keep[i] = row, t
            taken |= museum(row)
    for n in names:
        raw = (old / n).read_bytes()
        with open(out / n, "wb") as f:
            f.write(raw + (b"" if raw.endswith(b"\n") else b"\n"))
    with open(out / names[0], "a", encoding="utf8") as f:
        f.writelines(t for _, t in keep.values())
    with open(out / names[1], "a", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, head, extrasaction="ignore", restval="", lineterminator="\n")
        w.writerows(r for r, _ in keep.values())
    return sorted(keep), dict(drop), sorted([i, x] for i, ks in asked.items() for k in ks for x in {k} | who[k])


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
