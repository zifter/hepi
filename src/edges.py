"""All line-to-line matches between different fragments, on surviving signs only -> work/edges<k>.npz.

Usage: edges.py <parts> <part number>. Pre-filter: shared bigrams that occur in at most CAP lines, then the alignment in sw.c."""

import pickle, sys, time
import numpy as np, scipy.sparse as sp
from common import WORK
from lines import Corpus, sw

CAP, TOPN, MIN = 400, 120, 9.0


class Index:
    def __init__(s, C, cap=CAP, topn=TOPN, vmin=MIN):
        s.C = C
        s.topn, s.vmin = topn, vmin
        r, g = C.grams()
        s.u, inv, c = np.unique(g, return_inverse=True, return_counts=True)
        ok = c <= cap
        s.w = np.where(ok, np.log(C.n / c), 0).astype("f4")
        k = ok[inv]
        s.W = sp.csr_matrix((np.ones(k.sum(), "f4"), (r[k], inv[k])), (C.n, len(s.u)))
        s.W.data[:] = 1
        s.WT = s.W.T.tocsr()
        s.idf = C.idf()

    def rows(s, Q):
        if Q is s.C:
            return s.W
        r, g = Q.grams()
        j = np.searchsorted(s.u, g)
        j[j == len(s.u)] = 0
        k = (s.u[j] == g) & (s.w[j] > 0)
        W = sp.csr_matrix((np.ones(k.sum(), "f4"), (r[k], j[k])), (Q.n, len(s.u)))
        W.data[:] = 1
        return W

    def edges(s, Q, sel=None, chunk=1500, ban=None):
        """sel: line numbers in Q. ban(q_rows, c_rows) -> mask of forbidden pairs."""
        W = s.rows(Q)
        sel = np.arange(Q.n) if sel is None else np.asarray(sel)
        D = sp.diags(s.w)
        O = [[], [], [], []]
        for z in range(0, len(sel), chunk):
            i = sel[z : z + chunk]
            X = (W[i] @ D @ s.WT).tocsr()
            r = np.repeat(np.arange(len(i)), np.diff(X.indptr))
            c, v = X.indices, X.data
            k = v > min(7.5, s.vmin)
            if Q is s.C:
                k &= Q.own[i[r]] != Q.own[c]
            r, c, v = r[k], c[k], v[k]
            if not len(r):
                continue
            o = np.lexsort((-v, r))
            r, c = r[o], c[o]
            st = np.searchsorted(r, r)
            k = np.arange(len(r)) - st < s.topn
            r, c = r[k], c[k]
            a = i[r]
            if ban is not None:
                k = ~ban(a, c)
                a, c = a[k], c[k]
            sc, span = sw(Q, a, s.C, c, s.idf)
            k = (sc >= s.vmin) & (span[:, 4] >= 2)
            O[0].append(a[k])
            O[1].append(c[k])
            O[2].append(sc[k])
            O[3].append(span[k])
        return [np.concatenate(x) if x else np.zeros((0, 5) if n == 3 else 0) for n, x in enumerate(O)]


if __name__ == "__main__":
    t = time.time()
    P = pickle.load(open(WORK / "parse.pkl", "rb"))
    C = Corpus(P)
    I = Index(C)
    n, k = (int(x) for x in sys.argv[1:3])
    sel = np.arange(C.n)[C.nk > 1]
    sel = sel[len(sel) * k // n : len(sel) * (k + 1) // n]
    a, c, v, sp_ = I.edges(C, sel)
    np.savez(WORK / f"edges{k}.npz", a=a.astype("i4"), c=c.astype("i4"), v=v, s=sp_[:, :4].astype("i2"), m=sp_[:, 4].astype("i2"))
    print(k, "lines", len(sel), "matches", len(a), round(time.time() - t), "s")
