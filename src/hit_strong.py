"""The search of the joins track (feats.py, evalr.py) on Hittite fragments. Everything goes to work/hittite.

  hit_strong.py feats dev|test    line matches and features -> feat-<part>.pkl (edges.py, blocks.py, feats.py, unchanged)
  hit_strong.py babylonian        learns from the Babylonian joins of the tuning half (work/feat-dev.pkl) -> model-akk.pkl
  hit_strong.py train             learns from the Hittite joins of the tuning part -> model-hit.pkl
  hit_strong.py score dev|test    both models -> results/strong-<part>.json
Models use only signs that survive: no catalogue fields, no restorations."""

import json, os, pickle, subprocess, sys, time
from pathlib import Path
import numpy as np
from hit_read import OUTER, WORK
import evalr as E

BASE = [*range(18), 24, 25, 26, 27]  # ranks and scores of six searches, sizes; columns 18-23 are catalogue fields
SETS = {"base": ["base"], "strong": ["base", "rec", "copy", "over", "third", "nbk", "hab"]}
clean = lambda x: np.where(np.isfinite(x), x, np.nan).astype(float)
col = lambda r, b: r["F"][b][:, BASE] if b == "base" else r["F"][b]


def med(rows, blocks):
    o = {}
    for b in blocks:
        A = np.vstack([clean(col(r, b)) for r in rows])
        m = np.isnan(A).mean(0)
        o[b] = np.nan_to_num(np.nanmedian(A, 0)), np.where((m > 0.005) & (m < 0.995))[0]
    return o


def design(rows, blocks, md):
    out = []
    for r in rows:
        z = []
        for b in blocks:
            x = clean(col(r, b))
            m, ix = md[b]
            z += [np.where(np.isnan(x), m, x), (~np.isnan(x[:, ix])).astype(float)]
        out.append(np.hstack(z))
    return out


def pool(r, blocks):
    return r["in0"] if blocks == ["base"] else r["in0"] | (r["F"]["third"][:, 0] <= np.log(300.5)) & (r["F"]["third"][:, 1] > 0)


def train(rows):
    o = {}
    for n, b in SETS.items():
        md = med(rows, b)
        X = design(rows, b, md)
        S = [(x[pool(r, b)], r["y"][pool(r, b)]) for x, r in zip(X, rows)]
        o[n] = b, md, E.fit([(x, y) for x, y in S if y.any()])
    return o


def predict(M, rows):
    o = {}
    for n, (b, md, m) in M.items():
        o[n] = []
        for x, r in zip(design(rows, b, md), rows):
            k = pool(r, b)
            s = np.full(len(k), -np.inf)
            s[k] = E.score(m, x[k])
            o[n].append(s)
    return o


def rank(s, y):
    """Place among the candidates; a partner that is not a candidate counts as not found."""
    return int((s > s[y].max()).sum()) + 1 if y.any() and np.isfinite(s[y].max()) else 10**5


def load(part):
    D = pickle.load(open(WORK / f"feat-{part}.pkl", "rb"))
    T = {x["q"]: x for x in json.load(open(WORK / "tasks.json"))}
    return D, [T[q] for q in D["Q"]]


def matches():
    """edges.py and blocks.py in the folder of the Hittite tablets."""
    for a in ("edges.py 2 0", "edges.py 2 1", "blocks.py 2"):
        n, *rest = a.split()
        subprocess.run([sys.executable, str(Path(__file__).with_name(n)), *rest], check=True, env={**os.environ, "JOINS_WORK": str(WORK), "JOINS_DATA": str(WORK)})


def babylonian():
    D = pickle.load(open(OUTER / "feat-dev.pkl", "rb"))
    print("Babylonian queries to learn from", len(D["rows"]))
    return [dict(c=r["c"], y=r["y"], in0=r["in0"], F={b: v for b, v in r["F"].items() if b in SETS["strong"]}) for r in D["rows"]]


def main():
    t = time.time()
    cmd = sys.argv[1]
    if cmd == "feats":
        if not (WORK / "blocks.pkl").exists():
            matches()
        import feats

        D = feats.build(sys.argv[2])
        for r in D["rows"]:
            r["F"] = {b: v.astype("f4") for b, v in r["F"].items() if b in SETS["strong"]}
        pickle.dump(D, open(WORK / f"feat-{sys.argv[2]}.pkl", "wb"), 4)
    elif cmd == "babylonian":
        pickle.dump(train(babylonian()), open(WORK / "model-akk.pkl", "wb"))
    elif cmd == "train":
        D, X = load("dev")
        pickle.dump(train([r for r, x in zip(D["rows"], X) if x["kind"] == "join"]), open(WORK / "model-hit.pkl", "wb"))
    elif cmd == "score":
        D, X = load(sys.argv[2])
        out = {}
        for m in ("akk", "hit"):
            for n, S in predict(pickle.load(open(WORK / f"model-{m}.pkl", "rb")), D["rows"]).items():
                out[f"{m} {n}"] = {q: dict(rank=rank(s, r["y"]), top=[[D["ids"][r["c"][j]], round(float(s[j]), 3)] for j in np.argsort(-s)[:50] if np.isfinite(s[j])]) for q, s, r in zip(D["Q"], S, D["rows"])}
        json.dump(out, open(WORK / "results" / f"strong-{sys.argv[2]}.json", "w"))
    print(round(time.time() - t), "s")


if __name__ == "__main__":
    main()
