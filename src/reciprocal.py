"""T5 on the tuning half: does it help if two pieces rank each other highly? Cross-validated by tablet group, three ways to split -> work/results/T5.csv.

Usage: reciprocal.py, after feats.py dev. The held-out half of T5 comes out of final.py heldout."""

import pickle
import numpy as np
import final as M
from combine import crossval, write
from common import WORK
from retrieve import queries

if __name__ == "__main__":
    D = pickle.load(open(WORK / "feat-dev.pkl", "rb"))
    g = np.unique(D["wide"], return_inverse=True)[1]
    first = queries("dev")  # the 237 queries of the first tests
    cols = {"query_was_used_before": np.array([q in first for q in D["Q"]])}
    for name, blocks in (("baseline", ["base"]), ("reciprocal", ["base", "rec"])):
        X = M.design(D["rows"], blocks, M.med(D["rows"], blocks))
        rows = [(x[r["in0"]], r["y"][r["in0"]]) for x, r in zip(X, D["rows"])]
        for s in range(3):
            cols[f"{name}_{s + 1}"] = crossval(rows, g, s)
    write("T5", g, cols)
