"""Pairs of neighbouring surviving signs: the is-it-a-copy signal, as a matrix."""

import numpy as np, scipy.sparse as sp


def bigrams(P, ids):
    voc, r, c, sz = {}, [], [], []
    for k, i in enumerate(ids):
        s, n = set(), 0
        for x in P[i]:
            pr = None
            for rd, sg, st, *_ in x.get("toks", []):
                if rd == "..." or st >= 2:
                    pr = None
                    continue
                for g in sg or ():
                    if g == "X":
                        pr = None
                        continue
                    n += 1
                    if pr:
                        s.add((pr, g))
                    pr = g
        sz.append(n)
        for t in s:
            r.append(k)
            c.append(voc.setdefault(t, len(voc)))
    G = sp.csr_matrix((np.ones(len(r), "f4"), (r, c)), (len(ids), len(voc)))
    w = np.log(len(ids) / np.asarray(G.sum(0)).ravel()).astype("f4")
    return G, (np.array(sz), np.asarray(G @ w).ravel()), w
