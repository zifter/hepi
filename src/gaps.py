"""G1: hides surviving signs and collects what other tablets and a language model would put there.

Usage: gaps.py tune | check [tablets]  ->  work/gaps-<half>.pkl, after manuscripts.py

Tablets are halved by a hash of their name; all pieces of one tablet go to the same half. Lines of the same tablet are never used as copies."""

import collections, ctypes, hashlib, os, pickle, subprocess, sys, time
from pathlib import Path
import numpy as np
from common import WORK

CAP, TOP = 3000, 60  # word groups in more lines than CAP say nothing; at most TOP lines are aligned
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
sha = lambda s: int(hashlib.sha256(s.encode()).hexdigest(), 16)
PLACES = [(p, z) for p in ("mid", "edge") for z in ("1", "2-3", "4-10")]


def compiled():
    so = WORK / "gap.so"
    if not so.exists():
        cc = os.environ.get("CC", "cc")
        subprocess.run([cc, "-O3", "-march=native", "-shared", "-fPIC", "-o", str(so), str(Path(__file__).with_name("gap.c"))], check=True)
    return ctypes.CDLL(str(so))


class Base:
    """All lines in one long row of signs, with an index of pairs and triples of neighbouring signs."""

    def __init__(s):
        d = pickle.load(open(WORK / "manuscripts.pkl", "rb"))
        s.R, s.alt, s.genre, s.voc = d["R"], d["alt"], d["genre"], d["voc"]
        L = [l for r in s.R for l in r["L"]]
        s.S, s.B, s.st = (np.concatenate([l[k] for l in L]).astype(t) for k, t in ((0, "i4"), (1, "i4"), (2, "i1")))
        s.at = np.r_[0, np.cumsum([len(l[0]) for l in L])].astype("i8")
        rows = [len(r["L"]) for r in s.R]
        s.l0, s.own, s.n = np.r_[0, np.cumsum(rows)], np.repeat(np.arange(len(s.R)), rows), len(L)
        s.tab = np.array([r["tab"] for r in s.R])[s.own]

        def rare(a, size):
            c = np.bincount(a[a >= 0], minlength=size)
            return np.clip(-np.log((c + 1) / c.sum()), 1.5, 8).astype("f4")

        s.isf, s.ibf = rare(s.S, len(s.voc)), rare(s.B, len(d["reads"]))
        s.V = len(s.voc)
        l, g = s.grams(s.S, np.repeat(np.arange(s.n), np.diff(s.at)))
        s.u, inv, c = np.unique(g, return_inverse=True, return_counts=True)
        s.w = np.where(c <= CAP, np.log(s.n / c), 0).astype("f4")
        s.gl, s.g0 = l[np.lexsort((l, inv))], np.r_[0, np.cumsum(c)]
        i, before, after = np.arange(s.n), np.r_[-1, s.own[:-1]] == s.own, np.r_[s.own[1:], -1] == s.own
        s.a0, s.a1 = s.at[np.where(before, i - 1, i)], s.at[np.where(after, i + 2, i + 1)]  # a line with its neighbours
        s.lib, s.T3, s.bytab = compiled(), {}, collections.defaultdict(list)
        for i, r in enumerate(s.R):
            s.bytab[r["tab"]].append(i)
        s.half = {t: "check" if sha("restore|" + min(s.R[i]["id"] for i in v)) % 2 else "tune" for t, v in s.bytab.items()}

    def grams(s, S, ln):
        S = S.astype("i8")
        a = np.where((S[:-1] >= 0) & (S[1:] >= 0) & (ln[:-1] == ln[1:]))[0]
        b = a[:-1][np.diff(a) == 1]
        b = b[ln[b] == ln[b + 2]]
        return np.r_[ln[a], ln[b]], np.r_[S[a] * s.V + S[a + 1], (S[b] * s.V + S[b + 1]) * s.V + S[b + 2] + s.V * s.V]

    def line(s, l):
        return s.S[s.at[l] : s.at[l + 1]]

    def near(s, qs, tab):
        """Lines of other tablets like the middle one of qs = [(signs, weight, shift)]."""
        sc = np.zeros(s.n + 2, "f4")
        for q, w, d in qs:
            g = np.unique(s.grams(np.asarray(q, "i4"), np.zeros(len(q), int))[1])
            for x, y in zip(g, np.searchsorted(s.u, g)):
                if y < len(s.u) and s.u[y] == x and s.w[y] > 0:
                    r = np.unique(s.gl[s.g0[y] : s.g0[y + 1]])
                    for e, f in ((0, 1.0),) if d == 0 else ((-d, 1.0), (0, 0.5)):
                        np.add.at(sc, np.clip(r + e, 0, s.n), w * f * s.w[y])
        sc = sc[: s.n]
        c = np.where(sc > 3)[0]
        c = c[s.tab[c] != tab]
        return c[np.argsort(-sc[c], kind="stable")[:TOP]]

    def triples(s, i):
        if i not in s.T3:
            s.T3[i] = {g for l in s.R[i]["L"] for g in zip(l[0].tolist(), l[0][1:].tolist(), l[0][2:].tolist()) if min(g) >= 0}
        return s.T3[i]

    def twin(s, a, c):
        """Share of the triples of record a that record c also has, and their number. Nearly all of many: one text recorded twice, not a copy."""
        x = s.triples(a)
        return len(x & s.triples(c)) / max(1, len(x)), len(x)

    def align(s, q, qb, g, k, c):
        out = np.zeros((len(c), 9), "f4")
        q, qb = np.ascontiguousarray(q, "i4"), np.ascontiguousarray(qb, "i4")
        a, b = s.a0[c].copy(), s.a1[c].copy()
        if len(c):
            s.lib.run(len(c), ptr(q), ptr(qb), g, len(q), k, ptr(s.S), ptr(s.B), ptr(a), ptr(b), ptr(s.isf), ptr(s.ibf), ptr(out))
        return out


class Language:
    """Which sign follows which: chains of up to four signs (Witten and Bell). The counts of the tablet in question are taken out."""

    def __init__(s, B):
        s.B = B
        s.C = s.count(B.R)
        s.h, s.t = ([collections.Counter() for _ in range(4)] for _ in range(2))
        after, before = collections.defaultdict(list), collections.defaultdict(list)
        for k in range(1, 4):
            for g, c in s.C[k].items():
                s.h[k][g[:-1]] += c
                s.t[k][g[:-1]] += 1
                if k < 3 or c > 1:
                    after[g[:-1]].append((c, g[-1]))
                if k < 3:
                    before[g[1:]].append((c, g[0]))
        top = lambda d: {k: [x for _, x in sorted(v, key=lambda z: (-z[0], z[1]))[:25]] for k, v in d.items()}
        s.after, s.before = top(after), top(before)
        s.n, s.V = sum(s.C[0].values()), len(s.C[0])
        s.often = [g for (g,), _ in s.C[0].most_common(15)]
        s.without(None)

    @staticmethod
    def count(R):
        C = [collections.Counter() for _ in range(4)]
        for r in R:
            for l in r["L"]:
                cur = []
                for g in l[0].tolist():
                    if g < 0:
                        cur = []
                        continue
                    cur.append(g)
                    for k in range(min(4, len(cur))):
                        C[k][tuple(cur[-k - 1 :])] += 1
        return C

    def without(s, tab):
        s.d = s.count([s.B.R[i] for i in s.B.bytab[tab]]) if tab is not None else [{}] * 4
        s.dh, s.dt = ([collections.Counter() for _ in range(4)] for _ in range(2))
        s.memo = {}
        for k in range(1, 4):
            for g, c in s.d[k].items():
                s.dh[k][g[:-1]] += c
                s.dt[k][g[:-1]] += s.C[k][g] == c

    def pair(s, g):
        return s.C[1].get(g, 0) - s.d[1].get(g, 0)

    def p(s, ctx, g):
        key = ctx, g = ctx[-3:], g
        if key in s.memo:
            return s.memo[key]
        q = (s.C[0].get((g,), 0) - s.d[0].get((g,), 0) + 0.5) / (s.n + 0.5 * s.V)
        for m in range(1, len(ctx) + 1):
            c = ctx[-m:]
            h = s.h[m].get(c, 0) - s.dh[m].get(c, 0)
            if h <= 0:
                break
            t = s.t[m][c] - s.dt[m].get(c, 0)
            q = (s.C[m].get(c + (g,), 0) - s.d[m].get(c + (g,), 0) + t * q) / (h + t)
        s.memo[key] = q
        return q

    def chain(s, ctx, seq):
        o = 0.0
        for g in seq:
            o += np.log(s.p(ctx, g))
            ctx = (ctx + (g,))[-3:]
        return o

    def fill(s, L, R, k, beam=12):
        """k signs between L and R (neighbours that survive, may be empty) -> [(signs, log chance)]."""
        L, R, H = L[-3:], R[:3], [(0.0, ())]
        for i in range(k):
            Z = []
            for v, q in H:
                o = set(s.often)
                if L or not R:
                    c = (L + q)[-3:]
                    for m in range(1, len(c) + 1):
                        o.update(s.after.get(c[-m:], ()))
                    if i == k - 1 and R:
                        o.update(s.before.get(R[:1], ()))
                        o.update(s.before.get(R[:2], ()))
                    Z += [(v + np.log(s.p(c, g)), q + (g,)) for g in o]
                else:
                    c = (q + R)[:3]
                    for m in (1, 2):
                        o.update(s.before.get(c[:m], ()))
                    Z += [(s.chain((), (g,) + q + R), (g,) + q) for g in o]
            if (L or not R) and i == k - 1 and R:
                Z = [(v + s.chain((L + q)[-3:], R), q) for v, q in Z]
            H = sorted(Z, reverse=True)[:beam]
        return [(q, float(v)) for v, q in H]

    def common(s, L, R, k):
        """The commonest sign after this neighbour (or before it), again and again."""
        o = ()
        for _ in range(k):
            if L:
                c = (L + o)[-1:]
                o += (max(s.after.get(c, s.often)[:25], key=lambda g: s.pair(c + (g,))),)
            else:
                r = (o + R)[:1]
                o = (max(s.before.get(r, s.often)[:25], key=lambda g: s.pair((g,) + r)),) + o
        return o


def questions(B, split, tabs, seed=7):
    """At most one gap of each kind (place x length) per eBL tablet. Only undamaged signs are hidden."""
    ebl = lambda t: [i for i in B.bytab[t] if B.R[i]["src"] == 0]
    T = sorted(t for t, h in B.half.items() if h == split and ebl(t))
    T = [T[i] for i in np.random.default_rng(seed).permutation(len(T))[:tabs]]
    Q = []
    for t in T:
        g = np.random.default_rng([seed, sha(min(B.R[i]["id"] for i in B.bytab[t])) >> 224])
        for pos, z in PLACES:
            k, C = 1 if z == "1" else int(g.integers(2, 4)) if z == "2-3" else int(g.integers(4, 11)), []
            for l in [l for i in ebl(t) for l in range(B.l0[i], B.l0[i + 1])]:
                S, st = B.line(l), B.st[B.at[l] : B.at[l + 1]]
                ok, n = S >= 0, len(S)
                if ok.sum() < k + 2:
                    continue
                for i in range(n - k + 1):
                    if not (ok & (st == 0))[i : i + k].all():
                        continue
                    left, right = i > 0 and ok[i - 1], i + k < n and ok[i + k]
                    lb, rb = i > 0 and st[i - 1] in (2, 9), i + k < n and st[i + k] in (2, 9)  # a real break
                    if pos == "mid" and left and right:
                        C.append((l, i, 0))
                    if pos == "edge" and left and rb and ok[:i].sum() >= 2:
                        C.append((l, i, 1))
                    if pos == "edge" and right and lb and ok[i + k :].sum() >= 2:
                        C.append((l, i, -1))
            if C:
                l, i, side = C[g.integers(len(C))]
                Q.append(dict(tab=t, l=int(l), i=int(i), k=k, side=side, pos=pos, z=z))
    return Q


def view(B, q):
    """What the program sees: both parts of the line and the lines above and below. At a break everything beyond the gap is hidden, and the same number of
    signs on that side of the neighbouring lines, if they break off there too."""
    l, i, k, sd = q["l"], q["i"], q["k"], q["side"]
    f = lambda x: (B.S[B.at[x] : B.at[x + 1]], B.B[B.at[x] : B.at[x + 1]])
    S, b = f(l)
    cut, none = np.array([-2], "i4"), np.array([-1], "i4")
    L, R = ((S[:i], b[:i]) if sd != -1 else (cut, none)), ((S[i + k :], b[i + k :]) if sd != 1 else (cut, none))
    beside = []
    for x in (l - 1, l + 1):
        if x < 0 or x >= B.n or B.own[x] != B.own[l]:
            beside.append((S[:0], b[:0]))
            continue
        s2, b2 = f(x)
        kn, st = np.where(s2 >= 0)[0], B.st[B.at[x] : B.at[x + 1]]
        if sd == 1 and len(kn) and kn[-1] + 1 < len(s2) and st[kn[-1] + 1] in (2, 9):
            c = kn[-k] if len(kn) >= k else 0
            s2, b2 = np.r_[s2[:c], cut], np.r_[b2[:c], none]
        if sd == -1 and len(kn) and kn[0] > 0 and st[kn[0] - 1] in (2, 9):
            c = kn[k - 1] + 1 if len(kn) >= k else len(s2)
            s2, b2 = np.r_[cut, s2[c:]], np.r_[none, b2[c:]]
        beside.append((s2, b2))
    return L, R, beside


def solve(B, M, q):
    """Adds the answer, the proposals of copies and those of the language model."""
    L, R, nb = view(B, q)
    l, k = q["l"], q["k"]
    a = B.at[l] + q["i"]
    q["true"], q["reads"] = (tuple(int(x) for x in v[a : a + k]) for v in (B.S, B.B))
    M.without(q["tab"])
    qs = [(np.r_[L[0], -1, R[0]], 1.0, 0), (nb[0][0], 0.5, -1), (nb[1][0], 0.5, 1)]
    S, b = (np.r_[nb[0][z], L[z], R[z], nb[1][z]] for z in (0, 1))
    q["ctx"], q["ctxn"] = int((L[0] >= 0).sum() + (R[0] >= 0).sum()), int((nb[0][0] >= 0).sum() + (nb[1][0] >= 0).sum())
    c = B.near(qs, q["tab"])
    A = B.align(S, b, len(nb[0][0]) + len(L[0]), k, c)
    q["copy"] = []  # (signs, score before, score after, exact signs before, after, tablet, share of common triples, triples)
    for z in np.where(A[:, 0] >= 0)[0]:
        o = B.a0[c[z]] + int(A[z, 0])
        s = tuple(int(x) for x in B.S[o : o + k])
        q["copy"].append((s, float(A[z, 1]), float(A[z, 2]), int(A[z, 3]), int(A[z, 4]), int(B.tab[c[z]]), *B.twin(B.own[l], B.own[c[z]])))

    def run(x, d):  # surviving signs right beside the gap
        y = x[::d].tolist()
        return tuple(y[: next((n for n, v in enumerate(y) if v < 0), len(y))])[::d]

    lc, rc = run(L[0], -1), run(R[0], 1)
    q["lm"], q["freq"] = M.fill(lc, rc, k), M.common(lc, rc, k)
    return q


if __name__ == "__main__":
    if sys.argv[1:2] not in (["tune"], ["check"]):
        sys.exit(__doc__)
    t, tabs = time.time(), int(sys.argv[2]) if len(sys.argv) > 2 else 6000
    B = Base()
    M = Language(B)
    Q = questions(B, sys.argv[1], tabs)
    print(B.n, "lines;", len(Q), "gaps;", round(time.time() - t), "s", flush=True)
    for n, q in enumerate(Q, 1):
        solve(B, M, q)
        if n % 2000 == 0:
            print(" ", n, round(time.time() - t), "s", flush=True)
    pickle.dump(Q, open(WORK / f"gaps-{sys.argv[1]}.pkl", "wb"), 4)
