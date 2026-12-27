"""Parses ATF down to single signs: preserved / damaged / restored in [ ], side, column, line number, ruling below the line.

The signs field of the snapshot also contains RESTORED signs, so every sign gets its state back here.
Output: work/parse.pkl = {id: [line, ...]}, line = dict(surf, col, num, prime, rule, toks=[(reading, signs, state, word, language)], lb, rb).
State: 0 intact, 1 damaged (# or a bracket inside the sign), 2 lost (inside [ ]), 3 added by the editor (< >).

This is the corrected parser of 2026-12-27. The published numbers were counted with parse_old.py; JOINS_PARSER=old brings it back. What differs:
  1. The signs of a line are shared out among its readings by the probability P(signs | reading). Before, any split seen once was free of charge, so a sign
     of a reading with several signs could slip to its neighbour.
  2. A lone "|" or "&" (they divide languages and columns and have no sign) and marks such as "!qt" divide, they are no readings.
  3. "raš!(BI)": the reading is raš, the bracket only names the sign on the clay. Before, both ran together into "rašBI".
  4. ":" and ":." on the clay have a sign of their own and are readings. Text in < >, erased text (°...\\) and normalised text (%n) get no signs.
  5. "MIN<(a-kal)>": what the editor added is kept apart from the surviving MIN.
  6. "°lu\\li°": the erased lu and the li written over it are two readings; the sign belongs to li.
  7. CDLI has no signs field: read_cdli puts in the place of "ša!(TA)" what is on the clay, TA."""

import collections, json, math, multiprocessing as mp, pickle, re, time
import parse_old as OLD
from common import DATA, JOBS, PARSER, WORK

LINE = OLD.LINE
RAW = OLD.read_line
SEPS = re.compile(r"(?<![^\s()\[\]<>])(?:\||&\d*|!(?:qt|bs|cm|zz|wt))(?![^\s()\[\]<>])")
GLUE = re.compile(r"(?<=[^\s\-.{}:<(\[])<(?=\()")
HINT = re.compile(r"(?<=[^\W\d_]|[₀-₉ₓ!?#*])\((\|[^|()]+\||[A-ZŠṢṬḪĜŊ][^\s()\[\]{}\-]*)\)")
ALPHA, WMAX = 1.0, 6
LEN = {0: 1e-4, 1: 0.8, 2: 0.15, 3: 0.04, 4: 0.008, 5: 0.0015, 6: 0.0004}  # how many signs a reading has, before anything is known about it
DIVS = re.compile(r"(?<![^\s()\[\]<>])(::|:\.|:)(?=[\s\[\])(?!#<>]|$)")
DIV = {"::": "\ue010", ":.": "\ue011", ":": "\ue012"}  # marks from the private area of Unicode: the old reader carries them through like letters
UNDIV = {v: k for k, v in DIV.items()}
ERASED = re.compile(r"°([^°\\]*)\\")
DEAD = "\ue013"
NOSIGN = "<>"


def read_line(txt, lost):
    """Characters of a line -> readings. lost: a [ was left open on the previous line.

    Returns (toks, lost, {number of the reading: name of its sign, or NOSIGN}). NOSIGN: nothing in the signs field answers to this reading."""
    txt = GLUE.sub("-<", SEPS.sub(" ", txt))
    names, hints = [], {}

    def hint(m):
        names.append(re.sub(r"[#?!*]", "", m[1]))
        return chr(0xE100 + len(names) - 1) + "#" * ("#" in m[1])

    if "(" in txt:
        txt = HINT.sub(hint, txt)
    if "°" in txt:
        txt = ERASED.sub(lambda m: "°" + re.sub(r"(\w)", r"\1" + DEAD, m[1]) + "\\-", txt)
    if ":" in txt:
        txt = DIVS.sub(lambda m: DIV[m[1]], txt)
    toks, lost = RAW(txt, lost)
    for k, t in enumerate(toks):
        r = t[0]
        if not r.isascii():
            q = [c for c in r if 0xE100 <= ord(c) < 0xE100 + len(names)]
            if q:
                hints[k] = names[ord(q[-1]) - 0xE100]
            if DEAD in r:
                hints[k] = NOSIGN
            if q or DEAD in r:
                t[0] = "".join(c for c in r if c not in q and c != DEAD)
            for v, c in UNDIV.items():
                if v in t[0]:
                    t[0] = c
        if r != "..." and (t[2] == 3 or t[4] == "n"):
            hints[k] = NOSIGN
    return toks, lost, hints


def read_cdli(txt, lost):
    """For lines without a signs field (CDLI): (toks, lost). A reading with a hint is named by the sign on the clay, whose signs the dictionary knows."""
    toks, lost, hints = read_line(txt, lost)
    for k, name in hints.items():
        if name != NOSIGN:
            toks[k][0] = name
    return toks, lost


def parse(f):
    """Lines of one fragment. The signs are not shared out yet: until fill() a line keeps its signs in "sg" and its hints in "hint"."""
    H = []

    def reader(txt, lost):
        toks, lost, hints = read_line(txt, lost)
        H.append(hints)
        return toks, lost

    OLD.read_line = reader  # OLD.parse calls read_line by its name
    try:
        ls, k, n = OLD.parse(f)
    finally:
        OLD.read_line = RAW
    for x, h in zip([x for x in ls if "toks" in x], H):
        x["hint"] = h
        x["sg"] = [g for g in x["sg"] if g not in ("|", "&")]
    return ls, k, n


class Model:
    """P(signs | reading) = (count + ALPHA * P0) / (total + ALPHA), P0 = length * how common the signs are.
    A common reading hardly ever takes new signs, a rare one takes them freely."""

    def __init__(self, C, uni):
        self.C = C
        self.n = {r: sum(c.values()) for r, c in C.items()}
        t = sum(uni.values())
        self.q = {g: math.log(0.5 * n / t + 1e-6) for g, n in uni.items()}
        self.memo = {}

    def cost(self, r, seq):
        k = (r, seq)
        v = self.memo.get(k)
        if v is None:
            p0 = LEN[len(seq)] * math.exp(sum(self.q.get(g, -14.0) for g in seq))
            if (r in ("x", "X")) != ("X" in seq) and seq:
                p0 *= 1e-4  # an unreadable sign goes to "x" only, and the other way round
            v = self.memo[k] = -math.log((self.C.get(r, {}).get(seq, 0) + ALPHA * p0) / (self.n.get(r, 0) + ALPHA) + 1e-300)
        return v


def align(rd, sg, M):
    """Readings and signs of one line -> the signs of each reading. All signs are given out, in their order."""
    n, m = len(rd), len(sg)
    if not n:
        return []
    INF = 1e18
    D = [0.0] + [INF] * m
    B = []
    lo = abs(n - m) + 8
    sg = tuple(sg)
    for i in range(1, n + 1):
        r = rd[i - 1]
        E = [INF] * (m + 1)
        b = [0] * (m + 1)
        for j in range(max(0, i - 1 - lo), min(m, i - 1 + lo) + 1):
            p = D[j]
            if p >= INF:
                continue
            for w in range(0, min(WMAX, m - j) + 1):
                c = p + M.cost(r, sg[j : j + w])
                if c < E[j + w]:
                    E[j + w] = c
                    b[j + w] = w
        D = E
        B.append(b)
    if D[m] >= INF:
        return [()] * n
    out = []
    j = m
    for b in reversed(B):
        w = b[j]
        out.append(sg[j - w : j])
        j -= w
    return out[::-1]


def keyof(x):
    """What decides the split of a line: its readings (a hinted sign under its own name) and its signs."""
    h = x["hint"]
    return tuple(h.get(k, t[0]) for k, t in enumerate(x["toks"]) if t[0] != "..."), tuple(x["sg"])


_M = None


def _job(part):
    return [align(r, s, _M) for r, s in part]


def solve(keys, M, procs):
    global _M
    _M = M
    parts = [keys[i : i + 2000] for i in range(0, len(keys), 2000)]
    if procs == 1:
        return [y for p in parts for y in _job(p)]
    with mp.get_context("fork").Pool(procs) as pool:
        return [y for v in pool.imap(_job, parts) for y in v]


def learn(P, rounds=7, procs=JOBS, say=print):
    """Dictionary reading -> signs: first from lines with equal counts, then by aligning everything again and again.
    Returns (Model, {key of a line: its split}); the counts are in Model.C."""
    K = collections.Counter(keyof(x) for ls in P.values() for x in ls if "toks" in x)
    keys = [k for k in K if k[0] and k[1]]
    uni = collections.Counter()
    C = collections.defaultdict(collections.Counter)
    for r, s in keys:
        n = K[r, s]
        C[NOSIGN][()] += n * r.count(NOSIGN)
        for g in s:
            uni[g] += n
        if len(r) == len(s) and NOSIGN not in r and all((a in ("x", "X")) == (b == "X") for a, b in zip(r, s)):
            for a, b in zip(r, s):
                C[a][(b,)] += n
    C[NOSIGN][()] += 1000
    old = None
    for it in range(rounds):
        A = solve(keys, Model(C, uni), procs)
        changed = sum(a != b for a, b in zip(A, old)) if old else len(A)
        old = A
        C = collections.defaultdict(collections.Counter)
        for (r, s), a in zip(keys, A):
            for x, y in zip(r, a):
                C[x][y] += K[r, s]
        say(f"round {it + 1}: lines with a new split {changed} of {len(keys)}")
        if it in (1, 2, 3):
            say(f"  signs given back to a neighbour: {repair(C, keys, A, K)}")
        elif changed < 20:
            break
    return Model(C, uni), dict(zip(keys, A))


def repair(C, keys, A, K):
    """"nin-urta": urta occurs only after nin, so a sign of nin can settle on urta for good. If the usual split of the neighbour is longer by exactly this
    sign, the counts are moved; the next round decides by itself what is more likely."""
    top = {r: max(c.items(), key=lambda z: (z[1], z[0])) for r, c in C.items() if c}
    moves = collections.Counter()
    for (r, s), a in zip(keys, A):
        for i in range(len(r) - 1):
            x, y, u, v = r[i], r[i + 1], a[i], a[i + 1]
            for p, d, one, two in ((x, top[x][0], u, v), (y, top[y][0], v, u)):
                if one == d or len(d) <= len(one) or not two:
                    continue
                k = len(d) - len(one)
                if len(two) <= k:
                    continue
                if p is x and d[: len(one)] == one and two[:k] == d[len(one) :]:
                    moves[x, u, d, y, v, v[k:]] += K[r, s]
                if p is y and d[k:] == one and two[-k:] == d[:k]:
                    moves[y, v, d, x, u, u[:-k]] += K[r, s]
    n = 0
    for (p, a, d, q, b, e), c in moves.items():
        if NOSIGN in (p, q) or top[q][0] != b:
            continue  # only a neighbour that usually has the extra sign is touched
        for r, f, t in ((p, a, d), (q, b, e)):
            m = min(c, C[r][f])
            C[r][f] -= m
            C[r][t] += m
            if C[r][f] <= 0:
                C[r].pop(f)
        n += c
    return n


def fill(ls, A, M=None):
    """Writes the signs into the readings and drops the helper fields."""
    for x in ls:
        if "toks" not in x:
            continue
        k = keyof(x)
        a = A.get(k)
        if a is None:
            a = align(*k, M) if k[1] and M else [()] * len(k[0])
        for t, y in zip([t for t in x["toks"] if t[0] != "..."], a):
            t[1] = tuple(y)
        x.pop("hint", None)
        x.pop("sg", None)
    return ls


def main():
    t0 = time.time()
    P = {f["_id"]: parse(f)[0] for f in json.load(open(DATA / "fragments.json", encoding="utf8"))}
    print("fragments", len(P), round(time.time() - t0), "s", flush=True)
    M, A = learn(P, say=lambda s: print(s, round(time.time() - t0), "s", flush=True))
    for ls in P.values():
        fill(ls, A)
    st = collections.Counter()
    for ls in P.values():
        for x in ls:
            for r, s, z, *_ in x.get("toks", ()):
                st[z] += len(s) if r != "..." else 0
    print("readings", len(M.C), "| signs by state (0 intact, 1 damaged, 2 in brackets, 3 added)", dict(st))
    pickle.dump(P, open(WORK / "parse.pkl", "wb"))
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__":
    print("parser:", PARSER, "(the published numbers were counted with the old one)")
    OLD.main() if PARSER == "old" else main()
