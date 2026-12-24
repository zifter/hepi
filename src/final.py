"""T7: search through the same composition. Five frozen feature sets, trained on dev; no choices are made here.

Usage:
  final.py half     train on half of the dev groups, score the other half (a quick check of the whole path)
  final.py train    train on all of dev -> work/model.pkl
  final.py heldout  apply the model to the held-out half -> work/results/heldout.json

The held-out half is SPENT: it was scored once under a rule written in advance. Run `heldout` to reproduce that number, not to pick a better model."""

import csv, json, pickle, sys, time
import numpy as np
import evalr as E
from common import RESULTS, WORK

OPEN = ["copy", "over", "third", "nbk", "meta", "hab"]
REST = ["comp", "other", "share", "rec2", "nb"]  # OPEN never sees restorations, REST does
SETS = {
    "baseline": ["base"],
    "reciprocal": ["base", "rec"],
    "all restorations": ["base", "rec"] + REST + OPEN,
    "strict": ["base", "rec"] + OPEN + ["strict"],
    "no restorations": ["base", "rec"] + OPEN,
}
clean = lambda x: np.where(np.isfinite(x), x, np.nan).astype(float)


def med(rows, blocks):
    """Medians and columns with missing values: computed once on the training rows and stored with the model."""
    o = {}
    for b in blocks:
        A = np.vstack([clean(r["F"][b]) for r in rows])
        m = np.isnan(A).mean(0)
        o[b] = np.nan_to_num(np.nanmedian(A, 0)), np.where((m > 0.005) & (m < 0.995))[0]
    return o


def fill(x, md):
    x = clean(x)
    m, ix = md
    return np.hstack([np.where(np.isnan(x), m, x), (~np.isnan(x[:, ix])).astype(float)])


def design(rows, blocks, md):
    return [np.hstack([fill(r["F"][b], md[b]) for b in blocks]) for r in rows]


def pool(r, blocks):
    """Candidates a feature set may rank: only those its own signals can reach."""
    if set(blocks) <= {"base", "rec"}:
        return r["in0"]
    return (
        np.ones(len(r["c"]), bool)
        if set(blocks) & set(REST + ["strict"])
        else r["in0"] | (r["F"]["third"][:, 0] <= np.log(300.5)) & (r["F"]["third"][:, 1] > 0)
    )


def train(rows):
    o = {}
    for n, b in SETS.items():
        md = med(rows, b)
        o[n] = b, md, E.fit([(x[pool(r, b)], r["y"][pool(r, b)]) for x, r in zip(design(rows, b, md), rows)])
    return o


def predict(models, rows):
    """Score of every candidate; -inf = outside this set's candidate list."""
    o = {}
    for n, (b, md, (lr, hs)) in models.items():
        o[n] = []
        for x, r in zip(design(rows, b, md), rows):
            k = pool(r, b)
            s = np.full(len(k), -np.inf)
            s[k] = E.score((lr, hs), x[k])
            o[n].append(s)
    return o


def ci(x, g, m, W):
    w, x = W[:, m], x[m]
    k = w.sum(1) > 0
    q = np.quantile((w * x).sum(1)[k] / w.sum(1)[k], [0.025, 0.975])
    return [round(float(v), 3) for v in (x.mean(), *q)]


def table(K, above, g, both, path):
    """One row per query, without fragment numbers: tablets are renumbered at random and the rows are shuffled. verify.py counts from this file."""
    rg = np.random.default_rng()
    code = rg.permutation(g.max() + 1) + 1
    name = {n: n.replace(" ", "_") for n in K}
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "has_join_and_copy"] + [f"rank_{x}" for x in name.values()] + [f"copy_above_join_{x}" for x in name.values()])
        for i in rg.permutation(len(g)):
            w.writerow([code[g[i]], int(both[i])] + [K[n][i] for n in K] + [int(above[n][i]) if both[i] else "" for n in K])


def report(S, D, inside=None, path=None):
    g = np.unique(D["wide"], return_inverse=True)[1]
    rows = D["rows"]
    W = E.boot(g)
    m = np.ones(len(g), bool) if inside is None else inside
    out = dict(queries=int(m.sum()), groups=len(set(g[m])))
    K = {
        n: np.array(
            [int((s > s[r["y"]].max()).sum()) + 1 if r["y"].any() and np.isfinite(s[r["y"]].max()) else 10**5 for s, r in zip(v, rows)]
        )
        for n, v in S.items()
    }
    both = np.array([(r["y"] & r["in0"]).any() and r["dup"].any() for r in rows]) & m
    out["queries with a join and a copy"] = int(both.sum())
    above = {n: np.array([s[q["dup"]].max() > s[q["y"]].max() if b else 0.0 for s, q, b in zip(S[n], rows, both)], float) for n in K}
    if path:
        table(K, above, g, both, path)
    for n, r in K.items():
        o = {f"top-{k}": ci((r <= k) * 1.0, g, m, W) for k in (1, 10, 50)}
        o["top-10 gain over baseline"] = ci((r <= 10) * 1.0 - (K["baseline"] <= 10), g, m, W)
        o["top-10 gain over reciprocal"] = ci((r <= 10) * 1.0 - (K["reciprocal"] <= 10), g, m, W)
        if both.any():
            o["copy ranked above join"] = ci(above[n], g, both, W)
        out[n] = o
    print(out["queries"], "queries,", out["groups"], "tablet groups,", out["queries with a join and a copy"], "with both a join and a copy")
    for n in SETS:
        print(f"{n:17}", " | ".join(f"{k} {v[0]:.3f} [{v[1]:.3f}; {v[2]:.3f}]" for k, v in out[n].items()))
    return out


if __name__ == "__main__":
    t = time.time()
    mode = sys.argv[1]
    half = "test" if mode == "heldout" else "dev"
    D = pickle.load(open(WORK / f"feat-{half}.pkl", "rb"))
    if mode == "train":
        pickle.dump(train(D["rows"]), open(WORK / "model.pkl", "wb"))
    elif mode == "half":
        g = np.unique(D["wide"], return_inverse=True)[1]
        u = np.random.default_rng(7).permutation(g.max() + 1)
        tr = np.isin(g, u[::2])
        json.dump(
            report(predict(train([r for r, k in zip(D["rows"], tr) if k]), D["rows"]), D, ~tr), open(RESULTS / "half.json", "w"), indent=1
        )
    elif mode == "heldout":
        S = predict(pickle.load(open(WORK / "model.pkl", "rb")), D["rows"])
        json.dump(report(S, D, path=RESULTS / "T7.csv"), open(RESULTS / "heldout.json", "w"), indent=1)
    else:
        sys.exit(__doc__)
    print(round(time.time() - t), "s")
