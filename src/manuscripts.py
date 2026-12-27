"""G1, I1: one collection of lines from eBL and CDLI -> work/manuscripts.pkl.

Usage: manuscripts.py, after prepare.py, parse.py and labels.py. Needs the snapshot and CDLI (fetch.py text --only cdli).

A line is a row of signs: a number for a sign that survives, -1 for one lost or unreadable place, -2 for a break of unknown length. What an editor wrote in
[ ] or < > is not kept at all, so it can be neither question nor answer. Names of texts (// in eBL, >>Q in CDLI) are kept apart and never searched.
From CDLI: literary, lexical, scholarly and school texts and everything with a >>Q, without the earliest script."""

import collections, csv, json, pickle, re, sys, time
import numpy as np
from common import DATA, PARSER, WORK, load
from parse import LINE, read_cdli

if PARSER == "old":  # the published numbers
    from parse_old import read_line as read_cdli

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
BASE = lambda r: re.sub(r"(?<=[aeiu])m$", "", re.sub(r"[₀-₉0-9ₓ@].*$", "", r).lower())  # without index and final m: šu₂ = šu, tum = tu
JOIN = re.compile(r"(?:\+/\(\+\)|\(\+\)|\+|joins?)\s*((?:[A-Z][A-Za-z\-]*|\d{4},\d{4})\.\d+(?:\.[A-Za-z0-9\-]+)?)")
ALIAS = [  # the same text under several names
    (r"^(Ḫḫ|Ḫarra|Urra|Ura|Ur₅-ra)\b", "Ura"),
    (r"^(Šumma [ĀA]lu|Ālu|Šumma ālu)\b", "Ālu"),
    (r"^(Šumma [Ii]zbu|Izbu)\b", "Izbu"),
    (r"^(Lugale|Lugal-e|Lugal)\b", "Lugale"),
    (r"^(Udug-?[hḫ]ul|U[HḪ]|Udug)\b", "Udugḫul"),
    (r"^Ee\b|^Enūma [Ee]liš", "Ee"),
    (r"^L I\.2 SB", "Ee"),
    (r"^L I\.4 SB", "Gilg"),
    (r"^(Gilgameš|Gilgamesh|Gilg\.?)\b", "Gilg"),
    (r"^D II\.6 SB", "D II.6"),
    (r"^(EAE|Enūma Anu Enlil)\b", "EAE"),
    (r"^(HUL\.BA\.ZI\.ZI|Hulbazizi|Ḫulbazizi)\b", "Ḫulbazizi"),
    (r"^Udugḫul Ḫul\b", "Udugḫul"),
    (r"^[Šš]u-?[iʾ]+l+a\b", "Šuila"),
    (r"^cf ", ""),
    (r"^(Tīrānu|Tīrānū)\b", "Tīrānū"),
    (r"^L I\.1 SB", "Atr SB"),
    (r"^L I\.1 OB", "Atr OB"),
]


def roman(s):
    v = [dict(zip("IVXLC", (1, 5, 10, 50, 100)))[c] for c in s]
    return sum(-a if b > a else a for a, b in zip(v, v[1:] + [0]))


def work(s):
    """(text and tablet, line) from an eBL reference; None for "cf." and for references to another fragment."""
    s = s.strip()
    if re.match(r"^(cf|F |see|vgl)", s) or "cf." in s[:6]:
        return None
    m = re.match(r"^\((.+)\)$", s)
    m = re.match(r"^(.*\S)\s+(\d+)['’ʾ]?[a-z]?(?:[-–/f].*)?$", m[1] if m else s)
    if not m:
        return None
    w, n = m[1].replace('"', "").replace("Tablet ", "").rstrip(",. §"), int(m[2])
    for a, b in ALIAS:
        w = re.sub(a, b, w)
    w = re.sub(r"\b[IVXLC]+\b(?!\.)", lambda k: str(roman(k[0])), w)
    w = re.sub(r"\s+(-|ms\.?.*)$", "", w).strip()
    return (w, n) if len(w) > 1 and not re.match(r"^[A-Z][A-Za-z-]*\.\d", w) else None


def named(atf):
    """[(text, line)] for every line of an eBL record."""
    out = []
    for l in atf.split("\n"):
        if l.startswith("//"):
            w = work(re.sub(r"^//\s*", "", l)) if out else None
            if w:
                out[-1].append(w)
        elif l[:1] not in ("#", "$", "&", "@", ":", "") and LINE.match(l):
            out.append([])
    return out


def cdli_line(l, sign):
    """CDLI spelling to ours, readings to signs. In "ša!(TA)" the sign on the clay counts, TA; the old parser read "šaTA"."""
    l = l.replace("_", " ").replace("($", " ").replace("$)", " ")
    l = re.sub(r"%\w+|\$\w*" if "s," in l or "t," in l else r"%\w+|=\S*|,|\$\w*", " ", l)
    for pair in ("sz š", "SZ Š", "s, ṣ", "S, Ṣ", "t, ṭ", "T, Ṭ", "' ʾ", "j g", "J G"):
        l = l.replace(*pair.split())
    l = re.sub(r"(\d+)\([^()]*\)", r"\1", l)
    l = re.sub(r"(?<=[^\W\d_])\d+", lambda m: m[0].translate(SUB), l)
    get = lambda r: sign.get(r) or sign.get(r.lower()) or sign.get(r.upper())
    return [(t[0], get(t[0]) if t[0] not in ("x", "X", "...") else None, t[2]) for t in read_cdli(l, False)[0]]


def main():
    t0 = time.time()
    P, F = pickle.load(open(WORK / "parse.pkl", "rb")), load()
    seen = collections.defaultdict(collections.Counter)
    for f in P.values():
        for x in f:
            for r, s, *_ in x.get("toks", ()):
                if s and r != "..." and "X" not in s:
                    seen[r][tuple(s)] += 1
    sign = {r: c.most_common(1)[0][0] for r, c in seen.items()}
    voc, reads, R, both = {}, {}, [], collections.Counter()

    def stream(toks):
        s, b, st = [], [], []
        for r, g, z in toks:
            if r == "...":
                if not s or s[-1] != -2:
                    s.append(-2), b.append(-1), st.append(9)
                continue
            for x in g or ("X",):
                if z >= 2 or x == "X":
                    s.append(-1), b.append(-1), st.append(2 if z >= 2 else 8)
                    continue
                a = voc.setdefault(x, len(voc))
                y = reads.setdefault(BASE(r), len(reads)) if len(g) == 1 and BASE(r) else -1
                s.append(a), b.append(y), st.append(z)
                both[a, y] += y >= 0
        return np.array(s, "i4"), np.array(b, "i4"), np.array(st, "i1")

    def add(i, src, lines, lab, group=()):
        L = [stream(x) for x in lines]
        if sum((x[0] >= 0).sum() for x in L) >= 3:
            R.append(dict(id=i, src=src, L=L, lab=lab, grp=group))

    for i in sorted(P):
        X = [x for x in P[i] if "toks" in x]
        lb = named(F[i]["atf"])
        if not i.startswith("Asb.") and "Test" not in i:  # texts put together from many tablets
            add(i, 0, [[t[:3] for t in x["toks"]] for x in X], lb if len(lb) == len(X) else [[]] * len(X))
    print("eBL", len(R), "records", flush=True)
    cat, n0, cur, buf, lab = {}, len(R), None, [], []
    csv.field_size_limit(10**8)
    for r in csv.DictReader(open(DATA / "cdli/cdli_cat.csv", encoding="utf8", errors="replace")):
        cat["P" + r["id_text"].zfill(6)] = r["genre"], r["period"], r["museum_no"] + " + " + r["accession_no"]

    def flush():
        g = cat.get(cur, ("", "", ""))
        wanted = any(k in g[0] for k in ("Literary", "Lexical", "Scientific", "School")) or any(lab)
        if cur and buf and wanted and not g[1].startswith("Uruk"):
            add(cur, 1, [cdli_line(x, sign) for x in buf], list(lab), g)

    for l in open(DATA / "cdli/cdliatf_unblocked.atf", encoding="utf8", errors="replace"):
        l = l.rstrip("\n")
        if l[:1] == "&":
            flush()
            cur, buf, lab = l[1:8], [], []
        elif l.startswith(">>Q") and lab:
            if m := re.match(r">>(Q\d+(?:\.\d+)?)\s+(\d+)", l):
                lab[-1].append((m[1], int(m[2])))
        elif (m := re.match(r"^[\w.]*\d+['’]?\S*\.\s(.*)$", l)) and l[0] not in "#$@>&":
            buf.append(m[1])
            lab.append([])
    flush()
    print("CDLI", len(R) - n0, "records,", sum(any(r["lab"]) for r in R[n0:]), "with a named text", flush=True)

    # one tablet: every known link, even a doubtful one, and the same piece in both collections
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def tie(a, b):
        par[find(a)] = find(b)

    for p in json.load(open(WORK / "labels.json")):
        if p["kind"] == "join":
            tie(p["a"], p["b"])
    K = json.load(open(WORK / "pairs.json"))
    copies = {frozenset((p["a"], p["b"])) for p in K["pairs"] if p["kind"] == "dupl"}
    for a, b in K["all_known"]:
        if frozenset((a, b)) not in copies:
            tie(a, b)
    low = {i.lower(): i for i in P}
    for i in P:
        for m in JOIN.finditer(F[i]["notes"]["text"]):
            if m[1].lower() in low:
                tie(i, low[m[1].lower()])
        if c := F[i]["externalNumbers"].get("cdliNumber"):
            tie(i, c)
    number = re.compile(r"\b([A-Z][A-Za-z]*(?:[ -]II)?|\d{4},\d{4})[ .,]+0*(\d+[A-Za-z]?)\b")
    for p, c in cat.items():
        k = [low[x] for a, b in number.findall(c[2]) if (x := f"{a}.{b}".lower().replace(" ", "-")) in low]
        if len(k) <= 12:
            for x in k:
                tie(x, p)
    code = {}
    for r in R:
        r["tab"] = code.setdefault(find(r["id"]), len(code))
    total, alt = collections.Counter(), collections.defaultdict(set)
    for (a, _), n in both.items():
        total[a] += n
    for (a, y), n in both.items():
        if y >= 0 and n >= 5 and n >= 0.02 * total[a]:
            alt[a].add(y)  # readings that a sign really has
    genre = {i: " ".join(w for x in F[i]["genres"] for w in x["category"]) for i in P}
    pickle.dump(dict(R=R, voc=voc, reads=reads, alt=dict(alt), genre=genre), open(WORK / "manuscripts.pkl", "wb"), 4)
    print(len(R), "records on", len(code), "tablets", round(time.time() - t0), "s")


if __name__ == "__main__":
    if not (DATA / "cdli" / "cdliatf_unblocked.atf").is_file():
        sys.exit("CDLI is missing: python src/fetch.py text --only cdli")
    main()
