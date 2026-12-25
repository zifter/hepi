"""T3 and T4 on the tuning half: several signals together, ranked by the model of evalr.py, cross-validated by tablet group.

Usage: combine.py T3 | T4  ->  work/results/<ID>.csv. First: encoder.py all, and for T3 also encoder.py surviving."""

import csv, pickle, sys, time
import numpy as np
import evalr as E, retrieve as R, signals as B
from common import RESULTS, WORK, load

TOP = 300
NONE = 10**5  # the partner is not among the candidates


def groups(qs):
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            x = par[x]
        return x

    for a, b in R.P["all_known"]:
        par[find(a)] = find(b)
    return np.unique([find(q) for q in qs], return_inverse=True)[1]


def encoder(which, qi):
    """Similarity query x all fragments: the best pair of windows."""
    z = np.load(WORK / f"encoder-{which}.npz")
    own, v = z["own"], z["v"]
    m = np.full((len(qi), len(R.IDS)), -1, "f4")
    for r, q in enumerate(qi):
        np.maximum.at(m[r], own, (v[own == q] @ v.T).max(0))
    m[np.arange(len(qi)), qi] = -9
    return m


def signals(Q, which):
    """{signal: query x all fragments} and the sizes of the pieces, from all signs or from surviving signs only."""
    qi = np.array([R.IX[q] for q in Q])
    if which == "surviving":
        sc, n, ll, _ = B.kept_scores(qi, pickle.load(open(WORK / "parse.pkl", "rb")))
    else:
        sc = R.scores(list(Q))
        n = np.array([sum(g != "X" for l in R.S[i] for g in l) for i in R.IDS], float)
        ll = np.array([max([len(l) for l in R.S[i]] or [0]) for i in R.IDS], float)
    return {**sc, "encoder": encoder(which, qi)}, n, ll


def build(Q, sc, n, ll):
    """[(candidates, features, is it the partner)]: everything among the first 300 of at least one signal."""
    rows = []
    for r, (q, t) in enumerate(Q.items()):
        k = R.IX[q]
        bad = [R.IX[x] for x in R.KNOWN[q] - t] + [k]
        rk = B.ranks_all(sc, list(sc), r, bad)
        c = np.unique(np.concatenate([np.where(rk[x] <= TOP)[0] for x in sc]))
        c = c[~np.isin(c, bad)]
        X = np.array(B.block(list(sc), sc, r, c, rk) + B.meta_block(c, k, n, ll), float).T
        rows.append((c, X, np.isin(c, [R.IX[x] for x in t])))
    return rows


def crossval(rows, g, seed=0):
    """Place of the partner for every query. The model never sees the tablet group it is asked about."""
    u = np.unique(g)
    np.random.default_rng(seed).shuffle(u)
    out = np.zeros(len(rows), int)
    for part in np.array_split(u, 5):
        te = np.isin(g, part)
        m = E.fit([rows[k] for k in np.where(~te)[0]])
        for k in np.where(te)[0]:
            X, y = rows[k]
            s = E.score(m, X)
            out[k] = (s > s[y].max()).sum() + 1 if y.any() else NONE
    return out


def write(name, g, cols):
    """One row per query, tablets renumbered at random and rows shuffled."""
    rg = np.random.default_rng()
    code = rg.permutation(g.max() + 1) + 1
    with open(RESULTS / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", *cols])
        w.writerows([code[g[i]], *(int(v[i]) for v in cols.values())] for i in rg.permutation(len(g)))
    for k, v in cols.items():
        print(f"{k:32}", " ".join(f"top-{n} {np.mean(v <= n):.3f}" for n in (1, 10, 50, 300)))


if __name__ == "__main__":
    t0 = time.time()
    Q = R.queries("dev")
    g = groups(Q)
    alone = lambda m: np.array([R.rank_of(m[r], q, t) for r, (q, t) in enumerate(Q.items())])
    if sys.argv[1] == "T3":
        cols = {}
        for which, pre in (("all", "rank_"), ("surviving", "surviving_")):
            sc, n, ll = signals(Q, which)
            cols[pre + "sign_search"], cols[pre + "encoder_alone"] = alone(sc["sign"]), alone(sc["encoder"])
            for name, use in (("combined", [x for x in sc if x != "encoder"]), ("combined_with_encoder", list(sc))):
                cols[pre + name] = crossval([(X, y) for _, X, y in build(Q, {x: sc[x] for x in use}, n, ll)], g)
        write("T3", g, cols)
    elif sys.argv[1] == "T4":
        from layout import Layout

        rows, F, cols = build(Q, *signals(Q, "all")), load(), {}
        arms = {"base": None, "layout_all_text": Layout(F, R.IDS), "layout_surviving": Layout(F, R.IDS, True)}
        for name, L in arms.items():
            use = [(X if L is None else np.hstack([X, L.features(R.IX[q], c)]), y) for q, (c, X, y) in zip(Q, rows)]
            for s in range(3):
                cols[f"{name}_{s + 1}"] = crossval(use, g, s)
            print(name, round(time.time() - t0), "s", flush=True)
        write("T4", g, cols)
    else:
        sys.exit(__doc__)
    print(round(time.time() - t0), "s")
