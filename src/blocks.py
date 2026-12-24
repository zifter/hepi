"""Groups line matches into aligned stretches: side of fragment a against side of fragment c, on one diagonal (shift within 1) -> work/blocks.pkl.

Usage: blocks.py <parts>, after all parts of edges.py."""

import pickle, sys
import numpy as np
from common import WORK
from lines import Corpus

COST, TMIN = 5.0, 18.0


def align_blocks(ua, ra, uc, rc, v, tmin=TMIN):
    """Groups of matches (side a, side c) -> best diagonal. Returns the blocks (ua, uc, d = ra - rc, T, n, r0, r1) and the block number of each match, or -1."""
    d = ra - rc
    o = np.lexsort((d, uc, ua))
    A, C, D, V, R = ua[o], uc[o], d[o], v[o], ra[o]
    n = len(o)
    if not n:
        z = np.zeros(0, int)
        return dict(ua=z, uc=z, d=z, T=np.zeros(0), n=z, r0=z, r1=z), np.zeros(0, int)
    ng = np.r_[True, (A[1:] != A[:-1]) | (C[1:] != C[:-1])]
    nd = ng | np.r_[True, D[1:] != D[:-1]]
    di = np.cumsum(nd) - 1
    ds = np.where(nd)[0]
    s = np.add.reduceat(V - COST, ds) + COST
    g = (np.cumsum(ng) - 1)[ds]
    dd = D[ds]
    b = s.copy()
    near = (g[1:] == g[:-1]) & (dd[1:] == dd[:-1] + 1)
    b[1:][near] += 0.5 * np.maximum(s[:-1][near] - COST, 0)
    b[:-1][near] += 0.5 * np.maximum(s[1:][near] - COST, 0)
    q = np.lexsort((-b, g))
    f = q[np.r_[True, g[q][1:] != g[q][:-1]]]
    f = f[b[f] >= tmin]
    best = np.full(g.max() + 1, 10**6)
    best[g[f]] = dd[f]
    lab = np.full(g.max() + 1, -1)
    lab[g[f]] = np.arange(len(f))
    on = np.abs(D - best[g[di]]) <= 1
    L = np.where(on, lab[g[di]], -1)
    e = np.empty(n, int)
    e[o] = L
    k = L >= 0
    r0 = np.full(len(f), 10**6)
    r1 = np.full(len(f), -1)
    cnt = np.bincount(L[k], minlength=len(f))
    np.minimum.at(r0, L[k], R[k])
    np.maximum.at(r1, L[k], R[k])
    return dict(ua=A[ds[f]], uc=C[ds[f]], d=dd[f], T=b[f], n=cnt, r0=r0, r1=r1), e


if __name__ == "__main__":
    P = pickle.load(open(WORK / "parse.pkl", "rb"))
    C = Corpus(P)
    z = [np.load(WORK / f"edges{k}.npz") for k in range(int(sys.argv[1]))]
    E = {k: np.concatenate([x[k] for x in z]) for k in "acvsm"}
    a, c = E["a"].astype("i8"), E["c"].astype("i8")
    B, e = align_blocks(C.uid[a], C.row[a], C.uid[c], C.row[c], E["v"].astype(float))
    k = e >= 0
    o = np.argsort(e[k], kind="stable")
    E = {q: v[k][o] for q, v in E.items()}
    E["g"] = e[k][o]
    pickle.dump((B, E), open(WORK / "blocks.pkl", "wb"), 4)
    print("blocks", len(B["T"]), "matches kept", k.sum())
