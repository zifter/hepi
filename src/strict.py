"""The strict count of restorations (needs no labels).

A pair (q, c) is tainted if some sign triple restored in one and surviving in the other has fewer than two outside witnesses:
the other piece may then be the source of the restoration. All restored text of a tainted pair is ignored (KR = RR = 0)."""

import numpy as np, scipy.sparse as sp


def tri(P, ids):
    voc = {}
    K, R = [], []
    for i in ids:
        k, r = set(), set()
        for x in P[i]:
            ch, st = [], []
            for rd, s, z, *_ in [*x.get("toks", ()), ("...", (), 0)]:
                if rd == "..." or z == 3:
                    for a in range(len(ch) - 2):
                        if "X" not in ch[a : a + 3]:
                            (r if any(st[a : a + 3]) else k).add(voc.setdefault(tuple(ch[a : a + 3]), len(voc)))
                    ch, st = [], []
                    continue
                ch += list(s or ())
                st += [z == 2] * len(s or ())
        K.append(k)
        R.append(r - k)
    m = lambda S: sp.csr_matrix(
        (
            np.ones(sum(map(len, S)), "f4"),
            np.concatenate([np.fromiter(s, "i8", len(s)) for s in S]),
            np.r_[0, np.cumsum([len(s) for s in S])],
        ),
        (len(ids), len(voc)),
    )
    return m(K), m(R)


mask = lambda M, ok: (lambda X: (X.eliminate_zeros(), X)[1])((M @ sp.diags(ok.astype("f4"))).tocsr())
dense = lambda A, B: np.asarray((A @ B.T).todense(), "f4")


def taint(P, ids, qi):
    K, R = tri(P, ids)
    d = np.asarray(K.sum(0)).ravel()
    K2, R2 = mask(K, d <= 2), mask(R, d <= 2)
    return dense(R2[qi], K2) + dense(K2[qi], R2) > 0


def scores(W, qi, bad, parts=None):
    KK, KR, RR = parts or W.parts(qi)
    s = KK + np.where(bad, 0, KR + RR)
    s[np.arange(len(qi)), qi] = -9
    return s


def feats(s, W, r, c):
    z = []
    for p in (1, 0.5):
        v = s[r] / W.nF**p
        so = np.sort(v)
        z += [np.log(len(v) - np.searchsorted(so, v[c], "right") + 1.0), v[c] / (so[-20] + 1e-6)]
    return np.array(z).T
