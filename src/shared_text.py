"""Similarity of the surviving text of two fragments (states 0 and 1): which lines and signs both preserve, and whether it is the same passage."""

import collections, pickle
from common import WORK

N = 4


def colophon_grams(P):
    """N-grams from marked colophons and colophon samples: library formulas, not a place in a composition."""
    o = set()
    for i, ls in P.items():
        on = i.startswith("Asb.")
        at = None
        for x in ls:
            if "toks" not in x:
                at = (x["surf"], x["col"]) if x["mark"] == "colophon" else at
                continue
            if on or at == (x["surf"], x["col"]):
                g = [z for t in x["toks"] for z in (t[1] or ())]
                o |= {tuple(g[j : j + N]) for j in range(len(g) - N + 1)}
    return o


def runs(ls):
    """Surviving runs: [(line, [signs])]; a run ends at a loss or at an unreadable X."""
    out = []
    k = 0
    col = None  # colophons are skipped: different compositions share them
    for x in ls:
        if "toks" not in x:
            if x["mark"] == "colophon":
                col = x["surf"], x["col"]
            continue
        if col == (x["surf"], x["col"]):
            k += 1
            continue
        cur = []
        for r, s, st, *_ in x["toks"]:
            if r == "..." or st >= 2 or not s or "X" in s:
                if cur:
                    out.append((k, cur))
                    cur = []
                continue
            cur += list(s)
        if cur:
            out.append((k, cur))
        k += 1
    return out


class Text:
    def __init__(self):
        P = pickle.load(open(WORK / "parse.pkl", "rb"))
        self.R = {i: runs(P[i]) for i in P}
        self.n = {i: sum(len(s) for _, s in r) for i, r in self.R.items()}
        self.col = colophon_grams(P)
        self.G = {}
        self.df = collections.Counter()
        self.rep = set()  # rep: the n-gram occurs twice in one fragment, i.e. the text repeats itself
        self.inv = collections.defaultdict(list)
        for i, r in self.R.items():
            g = collections.defaultdict(list)
            pos = 0
            for l, s in r:
                for j in range(len(s) - N + 1):
                    g[tuple(s[j : j + N])].append((l, pos + j))
                pos += len(s) + 50
            g = {t: v for t, v in g.items() if t not in self.col}
            self.G[i] = g
            for t, v in g.items():
                self.df[t] += 1
                self.inv[t].append(i)
                if len(v) > 1:
                    self.rep.add(t)
        self.L = {i: self.lines(i) for i in self.R}
        self.E = {i: self.ends(P[i]) for i in P}

    def ends(self, ls):
        """Per line: the first two and last two surviving readings, if that edge is broken."""
        out = {}
        k = 0
        for x in ls:
            if "toks" not in x:
                continue
            v = [r for r, s, st, *_ in x["toks"] if st < 2 and r != "..."]
            out[k] = (tuple(v[:2]) if x["lb"] and len(v) > 2 else None, tuple(v[-2:]) if x["rb"] and len(v) > 2 else None)
            k += 1
        return out

    def lines(self, i):
        d = collections.defaultdict(list)
        for l, s in self.R[i]:
            d[l].append(tuple(s))
        return {l: tuple(v) for l, v in d.items()}

    def tri(self, i):
        return {tuple(s[j : j + 3]) for _, s in self.R[i] for j in range(len(s) - 2)}

    def contain(self, a, b):
        A, B = self.tri(a), self.tri(b)
        m = min(len(A), len(B))
        return (len(A & B) / m if m else 0.0), m

    def same_lines(self, a, b):
        """Share of the smaller fragment's lines (3+ surviving signs) that the other record repeats sign for sign with the same breaks: a sign of repeated text."""
        f = lambda i: {v for v in self.L[i].values() if sum(map(len, v)) >= 3}
        A, B = f(a), f(b)
        m = min(len(A), len(B))
        return (len(A & B) / m if m else 0.0), m

    def place(self, a, b, maxdf=40, norep=True):
        """Longest chain of shared n-grams in the same order: (signs, lines in a, lines in b, longest unbroken run, density, share of identical breaks, comparable breaks).

        Density = matching share of the surviving signs between the first and last shared line (smaller piece): low for shared formulas, high for copies."""
        A, B = self.G[a], self.G[b]
        m = [
            (p, q, l, k)
            for t in (A.keys() & B.keys())
            if self.df[t] <= maxdf and not (norep and t in self.rep)
            for l, p in A[t]
            for k, q in B[t]
        ]
        if not m:
            return 0, 0, 0, 0, 0.0, 0.0, 0
        m.sort()
        ln = []
        pr = []
        m = m[:1500]
        for x, (p, q, *_) in enumerate(m):
            b_, w = 0, -1
            for y in range(x):
                if m[y][0] < p and m[y][1] < q and ln[y] > b_:
                    b_, w = ln[y], y
            ln.append(b_ + 1)
            pr.append(w)
        x = max(range(len(m)), key=ln.__getitem__)
        C = []
        while x >= 0:
            C.append(m[x])
            x = pr[x]
        C.reverse()
        cov = {p + d for p, *_ in C for d in range(N)}
        run = best_run = 1
        for u, v in zip(C, C[1:]):
            run = run + 1 if v[0] == u[0] + 1 and v[1] == u[1] + 1 else 1
            best_run = max(best_run, run)
        sp = lambda i, k: sum(len(v) for l, v in self.R[i] if C[0][k] <= l <= C[-1][k])
        return (
            len(cov),
            len({c[2] for c in C}),
            len({c[3] for c in C}),
            best_run + N - 1,
            round(len(cov) / max(1, min(sp(a, 2), sp(b, 3))), 2),
            *self.edges(a, b, C),
        )

    def edges(self, a, b, C):
        """Real copies break differently; identical breaks suggest one text recorded twice."""
        e = [(x, y) for l, k in {(c[2], c[3]) for c in C} for x, y in zip(self.E[a][l], self.E[b][k]) if x and y]
        return (round(sum(x == y for x, y in e) / len(e), 2) if e else 0.0), len(e)

    def candidates(self, maxdf=40, least=3):
        c = collections.Counter()
        for t, v in self.inv.items():
            if 2 <= len(v) <= maxdf and t not in self.rep:
                v = sorted(v)
                for x in range(len(v)):
                    for y in range(x + 1, len(v)):
                        c[v[x], v[y]] += 1
        return {p: n for p, n in c.items() if n >= least}
