"""Search signals computed from SURVIVING signs only, and the baseline feature block built from them."""

import numpy as np
import retrieve as R

TOP = 300  # a candidate must be in the top 300 of at least one signal
_f = [R.F[i] for i in R.IDS]
_code = lambda v: np.unique(v, return_inverse=True)[1]
A = dict(
    per=_code([f["script"]["period"] for f in _f]),
    pre=_code([f["museumNumber"]["prefix"] for f in _f]),
    col=_code([f["collection"] for f in _f]),
    w=np.array([f["width"].get("value") or np.nan for f in _f], float),
    h=np.array([f["length"].get("value") or np.nan for f in _f], float),
    num=np.array([int(f["museumNumber"]["number"]) if f["museumNumber"]["number"].isdigit() else -(10**6) for f in _f], float),
)


def kept_lines(P, i):
    """Runs of consecutive surviving signs (any loss ends a run)."""
    out = []
    for x in P[i]:
        if "toks" not in x:
            continue
        cur = []
        for r, s, st, *_ in x["toks"]:
            if r == "..." or st >= 2:
                if cur:
                    out.append(cur)
                    cur = []
                continue
            cur += list(s or ())
        if cur:
            out.append(cur)
    return out


def block(names, sc, r, c, rk):
    return [np.log(rk[n][c]) for n in names] + [sc[n][r][c] for n in names] + [sc[n][r][c] / (np.sort(sc[n][r])[-20] + 1e-6) for n in names]


def meta_block(c, k, n1, ll1):
    same = A["pre"][c] == A["pre"][k]
    return [
        A["per"][c] == A["per"][k],
        A["col"][c] == A["col"][k],
        same,
        same * (np.abs(A["num"][c] - A["num"][k]) < 100),
        np.nan_to_num(np.abs(np.log(A["w"][c] / A["w"][k])), nan=0.5),
        np.nan_to_num(np.abs(np.log(A["h"][c] / A["h"][k])), nan=0.5),
        np.log1p(n1[c]),
        np.full(len(c), np.log1p(n1[k])),
        np.log1p(ll1[c]),
        np.abs(np.log1p(ll1[c]) - np.log1p(ll1[k])),
    ]


def ranks_all(sc, names, r, bad):
    rk = {}
    for n in names:
        s = sc[n][r].copy()
        s[bad] = -99
        o = np.argsort(-s, kind="stable")
        z = np.empty(len(o))
        z[o] = np.arange(1, len(o) + 1)
        rk[n] = z
    return rk


def kept_scores(qi, P):
    S = {i: kept_lines(P, i) for i in R.IDS}
    M = R.matrix([R.grams(S[i], (1, 2, 3)) for i in R.IDS])
    M1 = R.l2(M)
    D = lambda A, B: np.asarray((A @ B.T).todense(), "f4")
    sc = dict(
        sign=D(M1[qi], M1),
        sign_big=D(M1[qi], R.l2(M, 0.5)),
        word=D(R.wd1[qi], R.wd1),
        word_big=D(R.wd1[qi], R.l2(R.wd, 0.5)),
        sign_via=D(R.expand(M1, qi), M1),
        word_via=D(R.expand(R.wd1, qi), R.wd1),
    )
    for m in sc.values():
        m[np.arange(len(qi)), qi] = -9
    n1 = np.array([sum(g != "X" for l in S[i] for g in l) for i in R.IDS], float)
    ll1 = np.array([max([len(l) for l in S[i]] or [0]) for i in R.IDS], float)
    return sc, n1, ll1, M
