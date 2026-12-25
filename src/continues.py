"""K3: can "the lines continue each other" be judged by a rule? Known joins and copies from labels.py -> work/results/K3.csv.

Usage: continues.py [pairs of each kind], after parse.py and labels.py

The lines of both pieces are laid on a common text: the full text of one of them, or of a third manuscript. Signs in [ ] only help to find the place;
what counts is which places SURVIVE on each piece. Strict rule: at least two lines in a row continue from one piece into the other, and fewer places than
lines survive on both. Soft rule: few places survive on both, or at least two lines continue."""

import collections, csv, difflib, json, pickle, random, sys, time, zlib
import numpy as np
from common import RESULTS, WORK

GAP = 14  # signs that may be missing between the two ends of a line


def lines_of(ls):
    """[(side and column, left edge broken, right edge broken, [(sign or None, survives)])]"""
    out = []
    for x in ls:
        if "toks" not in x:
            continue
        t = []
        for r, s, st, *_ in x["toks"]:
            t += [(None, False)] if r == "..." else [(g if g != "X" else None, st < 2) for g in s or ()]
        out.append(((x["surf"], x["col"]), x["lb"] or bool(t) and not t[0][1], x["rb"] or bool(t) and not t[-1][1], t))
    return out


class Bank:
    def __init__(s, P):
        s.D = {i: lines_of(v) for i, v in P.items()}
        s.has, s.tri, s.df = collections.defaultdict(set), {}, collections.Counter()
        for i, d in s.D.items():
            k = set()
            for *_, t in d:
                g = [x[0] for x in t]
                k |= {tuple(g[j : j + 3]) for j in range(len(g) - 2) if None not in g[j : j + 3]}
                s.df.update(x for x in g if x)
            s.tri[i] = k
            for q in k:
                s.has[q].add(i)
        s.n = sum(s.df.values())

    def weight(s, g):
        return min(6.0, max(0.7, 0.5 * np.log2(s.n / (1 + s.df[g]))))

    def third(s, a, b, ban, top=6):
        """Manuscripts that share text with both pieces, without known pieces of the same tablets."""

        def near(i):
            c = collections.Counter()
            for q in sorted(s.tri[i]):
                if len(s.has[q]) <= 400:
                    for d in s.has[q]:
                        c[d] += 1 / np.log2(1 + len(s.has[q]))
            return c

        x, y = near(a), near(b)
        z = {d: min(x[d], y[d]) for d in x if d in y and d not in (a, b) and d not in ban}
        return sorted((d for d in z if z[d] > 0.5), key=lambda d: (-round(z[d], 9), d))[:top]


def place(X, T, w):
    """Lays every line of X on the signs T: up to four places each, then the best chain that keeps the order. -> {line: {sign number: place in T}}"""
    N, G, C, there = len(T), 1.5, [], set(T)
    for li, (*_, t) in enumerate(X):
        q = [(k, x[0]) for k, x in enumerate(t) if x[0]]
        if len(q) < 2:
            continue
        H, idx = np.zeros((len(q) + 1, N + 1)), np.arange(N + 1)
        W = [np.where(T == g, w(g), -2.0) for _, g in q]
        for i in range(1, len(q) + 1):
            r = np.r_[0, np.maximum(0, np.maximum(H[i - 1, :-1] + W[i - 1], H[i - 1, 1:] - G))]
            H[i] = np.maximum(r, np.maximum.accumulate(r + G * idx) - G * idx)
        E = H.max(0).copy()
        lim = max(7.0, 0.45 * sum(w(g) for _, g in q if g in there))
        for _ in range(4):
            j = int(E.argmax())
            if E[j] < lim:
                break
            i, m, jj = int(H[:, j].argmax()), {}, j
            sc = H[i, j]
            while i > 0 and jj > 0 and H[i, jj] > 1e-9:
                if abs(H[i, jj] - H[i - 1, jj - 1] - W[i - 1][jj - 1]) < 1e-6:
                    if W[i - 1][jj - 1] > 0:
                        m[q[i - 1][0]] = jj - 1
                    i, jj = i - 1, jj - 1
                elif abs(H[i, jj] - H[i - 1, jj] + G) < 1e-6:
                    i -= 1
                else:
                    jj -= 1
            if len(m) >= 2:
                C.append((li, min(m.values()), max(m.values()), sc, m))
            E[max(0, jj - 1) : j + 3] = 0
    C.sort(key=lambda c: (c[0], c[1]))
    best, prev = [c[3] for c in C], [-1] * len(C)
    for a in range(len(C)):
        for b in range(a):
            if C[b][0] < C[a][0] and C[b][2] <= C[a][1] + 1 and best[b] + C[a][3] > best[a]:
                best[a], prev[a] = best[b] + C[a][3], b
    out, k = {}, int(np.argmax(best)) if best else -1
    while k >= 0:
        out[C[k][0]] = C[k][4]
        k = prev[k]
    return out


def survive(X, T, w, own):
    """{line: places of T that survive on this piece}. A sign that was not matched takes its place from the nearest one that was."""
    out = {}
    if own:
        p = 0
        for li, (*_, t) in enumerate(X):
            out[li] = {p + k for k, x in enumerate(t) if x[1]}
            p += len(t)
    else:
        for li, m in place(X, T, w).items():
            ks = sorted(m)
            near = lambda k: min(ks, key=lambda z: abs(z - k))
            out[li] = {m[near(k)] + k - near(k) for k, x in enumerate(X[li][3]) if x[1]}
    return {k: v for k, v in out.items() if v}


def on_text(B, a, b, tid):
    """Both pieces on one common text: lines that continue with one shift (n), how many of them closely (near), places surviving on both."""
    T = np.array([x[0] or "" for *_, t in B.D[tid] for x in t], object)
    if len(T) < 4:
        return None
    X, Y = B.D[a], B.D[b]
    U, V = survive(X, T, B.weight, tid == a), survive(Y, T, B.weight, tid == b)
    if not U or not V:
        return dict(laid=len(U) + len(V), both=0, n=0, near=0)
    both = {p for p in set().union(*U.values()) & set().union(*V.values()) if 0 <= p < len(T) and T[p]}
    c = collections.defaultdict(dict)
    for i, u in U.items():
        for j, v in V.items():
            for s, g in ((0, min(v) - max(u) - 1), (1, min(u) - max(v) - 1)):
                l, r = (X[i], Y[j]) if s == 0 else (Y[j], X[i])
                k = s, j - i, X[i][0], Y[j][0]
                if -1 <= g <= GAP and l[2] and r[1] and (i not in c[k] or g < c[k][i]):
                    c[k][i] = g
    v = max(c.values(), key=lambda v: (len(v), -sum(v.values()))) if c else {}
    return dict(laid=len(U) + len(V), both=len(both), n=len(v), near=sum(g <= 2 for g in v.values()))


def direct(A, B, least=0.45):
    """Lines of the two pieces matched in order, without a common text: how many signs survive on both."""

    def blocks(D):
        o = collections.OrderedDict()
        for key, _, _, t in D:
            o.setdefault(key, []).append([(g or "X", k) for g, k in t])
        return o.values()

    def sim(a, b):
        p, q = ({(x[0], y[0]) for x, y in zip(t, t[1:]) if "X" not in (x[0], y[0])} for t in (a, b))
        return len(p & q) / max(1, min(len(p), len(q))) if len(p & q) >= 2 else 0.0

    most, both = 0, 0
    for a in blocks(A):
        for b in blocks(B):
            m, n = len(a), len(b)
            S = [[sim(x, y) for y in b] for x in a]
            D = [[0.0] * (n + 1) for _ in range(m + 1)]
            for i in range(m):
                for j in range(n):
                    D[i + 1][j + 1] = max(D[i][j + 1], D[i + 1][j], D[i][j] + (S[i][j] if S[i][j] >= least else -9))
            i, j, M = m, n, []
            while i and j:
                if D[i][j] == D[i - 1][j]:
                    i -= 1
                elif D[i][j] == D[i][j - 1]:
                    j -= 1
                else:
                    i, j = i - 1, j - 1
                    M.append((i, j))
            if len(M) <= most:
                continue
            most, both = len(M), 0
            for p, q in M:
                x, y = a[p], b[q]
                for r in difflib.SequenceMatcher(None, [g for g, _ in x], [g for g, _ in y], False).get_matching_blocks():
                    both += sum(x[r.a + k][1] and y[r.b + k][1] for k in range(r.size) if x[r.a + k][0] != "X")
    return both


def judge(B, a, b, ban):
    r = [x for x in (on_text(B, a, b, t) for t in [a, b] + B.third(a, b, ban)) if x]
    best = max(r, key=lambda x: (x["n"] + 0.5 * x["near"] - 0.5 * x["both"], x["laid"]), default=dict(n=0, both=0))
    top, same = max((x["both"] for x in r), default=0), direct(B.D[a], B.D[b])
    n, both = best["n"], best["both"]
    return n, both, top, same, int(n >= 2 and both < n), int(same <= 4 and (top <= 2 or n >= 2))


def main(most):
    t0 = time.time()
    B = Bank(pickle.load(open(WORK / "parse.pkl", "rb")))
    ok = lambda i: i in B.D and len(B.D[i]) > 2
    L = [p for p in json.load(open(WORK / "labels.json")) if not p["doubt"] and ok(p["a"]) and ok(p["b"])]
    kin = collections.defaultdict(set)
    for p in L:
        if p["kind"] == "join":
            kin[p["a"]].add(p["b"])
            kin[p["b"]].add(p["a"])
    rg, rows = random.Random(11), []
    for kind, want in (("touching join", ("join", "contact")), ("join with a gap", ("join", "gap")), ("copy", ("copy", ""))):
        S = [p for p in L if (p["kind"], p["type"]) == want]
        rg.shuffle(S)
        S, par = S[:most], {}

        def find(x):
            while par.setdefault(x, x) != x:
                x = par[x]
            return x

        for p in S:
            par[find(p["group"])] = find(p["group_b"])
        for p in S:
            # the soft rule was chosen on half 0 of the tablets
            half = zlib.crc32(min(p["group"], p["group_b"]).encode()) % 2
            rows.append([kind + find(p["group"]), kind, half, *judge(B, p["a"], p["b"], kin[p["a"]] | kin[p["b"]])])
        z = [r for r in rows if r[1] == kind and r[2] == 1]
        say = lambda k: round(float(np.mean([r[k] for r in z])), 3)
        print(f"{kind}: {len(S)} pairs, {len(z)} in the half that counts; strict {say(7)}, soft {say(8)}; {time.time() - t0:.0f} s", flush=True)
    rg = random.Random()
    code = {g: k + 1 for k, g in enumerate(rg.sample(sorted({r[0] for r in rows}), len({r[0] for r in rows})))}
    rg.shuffle(rows)
    with open(RESULTS / "K3.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("group kind half lines_continue shared_best shared_max shared_directly strict_rule_passes soft_rule_passes".split())
        w.writerows([code[r[0]], *r[1:]] for r in rows)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 450)
