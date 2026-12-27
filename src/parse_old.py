"""The OLD parser, kept unchanged so that the published numbers can be counted again. For new work use parse.py.

All numbers published before 2026-12-27 were counted with it. Known error: in learn() and align() a sign of a reading with several signs can slip to
the neighbouring reading, and next to a bracket a surviving sign can then count as lost, or a lost one as surviving. To use it, set
JOINS_PARSER=old for all steps of a run and start with src/parse.py: manuscripts.py and hit_pieces.py have to know the parser too.

Parses ATF down to single signs: preserved / damaged / restored in [ ], side, column, line number, ruling below the line.

The signs field of the snapshot also contains RESTORED signs, so every sign gets its state back here.
Output: work/parse.pkl = {id: [line, ...]}, line = dict(surf, col, num, prime, rule, toks=[(reading, signs, state, word, language)], lb, rb).
State: 0 intact, 1 damaged (# or a bracket inside the sign), 2 lost (inside [ ]), 3 added by the editor (< >)."""

import collections, json, re, time
from common import DATA, WORK, save_parse

LINE = re.compile(r"^(\S+)\.\s(.*)$")
SEP = set("-. \t{}:")
FLAG = set("#?!*°\\")


def read_line(txt, lost):
    """Characters of a line -> signs. lost: a [ was left open on the previous line. Returns (signs, lost)."""
    txt = re.sub(r"@(?:bib|url|i|akk|sux)\{[^}]*\}(?:\{[^}]*\})?", " ", txt)
    txt = re.sub(r"\(\$_+\$\)|\$_+\$", " ", txt)
    txt = re.sub(r"(?<!\S)\|(?!\S)", " ", txt)  # a lone bar only divides two languages; inside a word it marks a compound sign
    toks = []
    cur = []
    word = 0
    lang = ""
    omitted = 0
    removed = 0
    i = 0
    pipe = False

    def flush():
        nonlocal cur
        if not cur:
            return
        s = "".join(c for c, *_ in cur if c not in FLAG and c not in "()")
        fl = [c for c, *_ in cur]
        st = [l for c, l, o in cur if c not in FLAG]
        om = [o for c, l, o in cur if c not in FLAG]
        cur = []
        if not s or not st:
            return
        if all(st):
            state = 2
        elif any(st) or "#" in fl:
            state = 1
        else:
            state = 0
        if any(om):
            state = 3
        toks.append([s, None, state, word, lang])

    while i < len(txt):
        ch = txt[i]
        if ch == "%":
            m = re.match(r"%(\w+)", txt[i:])
            if m:
                flush()
                lang = m[1]
                i += len(m[0])
                continue
        if ch == "[":
            lost = True
            i += 1
            continue
        if ch == "]":
            lost = False
            i += 1
            continue
        if ch == "<":
            if txt[i : i + 2] == "<<":
                removed += 1
                i += 2
                continue
            omitted += 1
            i += 1
            continue
        if ch == ">":
            if txt[i : i + 2] == ">>" and removed:
                removed -= 1
                i += 2
                continue
            omitted = max(0, omitted - 1)
            i += 1
            continue
        if ch == "|":
            pipe = not pipe
            cur.append((ch, lost, omitted))
            i += 1
            continue
        if txt[i : i + 3] == "...":
            flush()
            toks.append(["...", (), 2, word, lang])
            i += 3
            continue
        if ch in "⸢⸣,;":
            i += 1
            continue
        if pipe and ch not in " \t":
            cur.append((ch, lost, omitted))
            i += 1
            continue
        if ch in SEP:
            flush()
            if ch in " \t":
                word += 1
            i += 1
            continue
        if ch in "()":
            i += 1
            continue
        cur.append((ch, lost, omitted))
        i += 1
    flush()
    return toks, lost


def parse(f):
    """Lines of one fragment with the state of every sign."""
    out = []
    surf, col, lost = "", 0, False
    sg = f["signs"].split("\n")
    k = 0
    for l in f["atf"].split("\n"):
        if l.startswith("@"):
            t = l[1:].strip().rstrip("?!'").lower()
            lost = False
            if t.startswith("column"):
                m = re.search(r"\d+", l)
                col = int(m[0]) if m else 0
            elif t.startswith(
                (
                    "obverse",
                    "reverse",
                    "bottom",
                    "top",
                    "edge",
                    "left",
                    "right",
                    "envelope",
                    "tablet",
                    "surface",
                    "face",
                    "seal",
                    "object",
                    "fragment",
                )
            ):
                surf = re.split(r"[ ?!']", t)[0]
                col = 0
            elif t.startswith(("colophon", "date", "catchline")):
                out.append(dict(mark=t.split()[0], surf=surf, col=col))
            continue
        if l.startswith("$"):
            if "ruling" in l and out:
                last = next((x for x in reversed(out) if "toks" in x), None)
                if last is not None and last["surf"] == surf and last["col"] == col:
                    last["rule"] = 2 if "double" in l else 1
                else:
                    out.append(dict(mark="rule", surf=surf, col=col))
            elif "ruling" in l:
                out.append(dict(mark="rule", surf=surf, col=col))
            elif (
                re.match(
                    r"\$ (end of (side|obverse|reverse|column|surface|tablet)|rest of (side|obverse|reverse|column) blank|edge|bottom)", l
                )
                or "bottom edge" in l
                or "lower edge" in l
            ):
                out.append(dict(mark="end", surf=surf, col=col))
            elif "blank" in l:
                out.append(dict(mark="blank", surf=surf, col=col))
            continue
        if l.startswith(("#", "//", "&")) or not l.strip():
            continue
        m = LINE.match(l)
        if not m:
            continue
        toks, lost = read_line(m[2], lost)
        n = re.search(r"\d+", m[1])
        real = [t for t in toks]
        lb = bool(real) and real[0][2] == 2
        rb = bool(real) and real[-1][2] == 2
        out.append(
            dict(
                surf=surf,
                col=col,
                num=int(n[0]) if n else 0,
                prime="'" in m[1],
                lab=m[1],
                rule=0,
                toks=toks,
                lb=lb,
                rb=rb,
                sg=sg[k].split() if k < len(sg) else [],
            )
        )
        k += 1
    return out, k, len([x for x in sg])


key = lambda r: r.lower().replace("ₓ", "")


def learn(P):
    """Dictionary reading -> ABZ signs: first from lines with equal counts, then by aligning the rest."""
    C = collections.defaultdict(collections.Counter)

    def lines():
        for ls in P.values():
            for x in ls:
                if "toks" in x:
                    yield x

    for x in lines():
        t = [y for y in x["toks"] if y[0] != "..."]
        if len(t) == len(x["sg"]):
            for a, b in zip(t, x["sg"]):
                C[a[0]][(b,)] += 1
    for _ in range(2):
        best = {r: {s: n for s, n in c.items() if n >= max(1, 0.02 * sum(c.values()))} for r, c in C.items()}
        N = collections.defaultdict(collections.Counter)
        for x in lines():
            a = align([y for y in x["toks"] if y[0] != "..."], x["sg"], best)
            for t, s in a:
                N[t[0]][s] += 1
        C = N
    best = {r: {s: n for s, n in c.items()} for r, c in C.items()}
    for x in lines():
        for t, s in align([y for y in x["toks"] if y[0] != "..."], x["sg"], best):
            t[1] = s
    return C


def align(t, s, best):
    n, m = len(t), len(s)
    if n == m and all((b,) in best.get(a[0], {}) for a, b in zip(t, s)):
        return [(a, (b,)) for a, b in zip(t, s)]
    INF = 1e9
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    B = [[0] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    lo = abs(n - m) + 6
    for i in range(1, n + 1):
        kn = best.get(t[i - 1][0], {})
        isx = t[i - 1][0] in ("x", "X")
        for j in range(max(0, i - lo), min(m, i + lo) + 1):
            for w in range(0, min(j, 5) + 1):
                p = D[i - 1][j - w]
                if p >= INF:
                    continue
                sq = tuple(s[j - w : j])
                c = (
                    0.0
                    if sq in kn
                    else (
                        (0.0 if sq == ("X",) else 3.0) if isx else (1.0 + 0.8 * abs(w - 1) + (1.2 if "X" in sq else 0) + (0.5 if kn else 0))
                    )
                )
                if p + c < D[i][j]:
                    D[i][j] = p + c
                    B[i][j] = w
    if D[n][m] >= INF:
        return [(a, ()) for a in t]
    out = []
    j = m
    for i in range(n, 0, -1):
        w = B[i][j]
        out.append((t[i - 1], tuple(s[j - w : j])))
        j -= w
    return out[::-1]


def main():
    t0 = time.time()
    F = json.load(open(DATA / "fragments.json", encoding="utf8"))
    P = {}
    mism = 0
    for f in F:
        ls, k, n = parse(f)
        P[f["_id"]] = ls
        mism += k != n and bool(f["atf"].strip())
    print("fragments", len(P), "line count differs from the signs field", mism, round(time.time() - t0), "s", flush=True)
    C = learn(P)
    print("readings", len(C), round(time.time() - t0), "s")
    st = collections.Counter()
    eq = tot = 0
    for ls in P.values():
        for x in ls:
            if "toks" not in x:
                continue
            sg = [g for y in x["toks"] for g in (y[1] or ())]
            tot += 1
            eq += sg == x["sg"]
            for y in x["toks"]:
                if y[0] != "...":
                    st[y[2]] += len(y[1] or ())
            del x["sg"]
    print(
        "lines whose signs were recovered exactly",
        eq,
        "of",
        tot,
        "| signs by state (0 intact, 1 damaged, 2 in brackets, 3 added)",
        dict(st),
    )
    save_parse(P, WORK, "old")
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__":
    raise SystemExit("Set JOINS_PARSER=old and run src/parse.py")
