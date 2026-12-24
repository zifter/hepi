"""The strong simple rival for T1: logistic regression trained on dev, on top of the baseline top 50."""

import json, math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from common import JOBS, RESULTS, WORK
import baseline as B

TOP = 50
V = json.load(open(RESULTS / "baseline.json"))["test"]["join"]["variant"]
VS = [V, "n1-3/overlap", "n1-3/sum/L"]


def cands(job):
    split, q, t = job
    rk = {v: [d for d in B.rank(q, v) if d in t or d not in B.known[q]] for v in VS}
    pos = {v: {d: k for k, d in enumerate(r, 1)} for v, r in rk.items()}
    return dict(split=split, q=q, truth=sorted(t), cands=rk[V][:TOP], ranks=[[pos[v].get(d, 10**4) for v in VS] for d in rk[V][:TOP]])


def feats(r):
    a = B.F[r["q"]]
    out = []
    num = lambda f: int(f["museumNumber"]["number"]) if f["museumNumber"]["number"].isdigit() else 0
    for d, rs in zip(r["cands"], r["ranks"]):
        b = B.F[d]
        wa, wb = a["width"].get("value") or 0, b["width"].get("value") or 0
        ga, gb = B.GR[r["q"]], B.GR[d]
        tri = lambda s: {g for g in s if len(g) == 3}
        c = len(tri(ga) & tri(gb)) / (min(len(tri(ga)), len(tri(gb))) + 5)
        same = a["museumNumber"]["prefix"] == b["museumNumber"]["prefix"]
        out.append(
            [math.log(x) for x in rs]
            + [
                c,
                c * c,
                a["script"]["period"] == b["script"]["period"],
                a["collection"] == b["collection"],
                same,
                same and abs(num(a) - num(b)) < 100,
                abs(math.log((wa + 1) / (wb + 1))),
                math.log(len(gb) + 1),
            ]
        )
    return np.array(out, float)


def fit(X, y, l2=1.0):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = np.c_[(X - mu) / sd, np.ones(len(X))]
    w = np.zeros(Z.shape[1])
    for _ in range(50):  # Newton with L2
        p = 1 / (1 + np.exp(-Z @ w))
        R = np.diag([l2] * (len(w) - 1) + [1e-6])
        w -= np.linalg.solve((Z.T * (p * (1 - p))) @ Z + R, Z.T @ (p - y) + R @ w)
    return lambda X: np.c_[(X - mu) / sd, np.ones(len(X))] @ w


if __name__ == "__main__":
    jobs = [(s, q, t) for s in ("dev", "test") for q, t in sorted(B.queries(s, "join").items())]
    with ProcessPoolExecutor(JOBS) as ex:
        rows = list(ex.map(cands, jobs, chunksize=8))
    y = lambda r: np.array([d in r["truth"] for d in r["cands"]], float)
    dev = [r for r in rows if r["split"] == "dev" and y(r).any()]
    m = fit(np.vstack([feats(r) for r in dev]), np.concatenate([y(r) for r in dev]))
    for r in rows:
        r["simple"] = [r["cands"][k] for k in np.argsort(-m(feats(r)), kind="stable")]
    json.dump(rows, open(WORK / "cands.json", "w"))
    te = [r for r in rows if r["split"] == "test"]
    ok = [r for r in te if y(r).any()]
    for name in ("cands", "simple"):
        R = [min((r[name].index(t) + 1 for t in r["truth"] if t in r[name]), default=999) for r in ok]
        print(name, "test, true partner in top 50, n=", len(R), {k: round(np.mean([x <= k for x in R]), 3) for k in (1, 3, 10)})
