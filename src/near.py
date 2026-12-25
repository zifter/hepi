"""How well does a nearly equal text show that one tablet was recorded twice? The threshold NEAR of tools/addition.py comes from here.

Usage: near.py, after manuscripts.py. Reads only the open snapshot and CDLI, no answers of any test.
Two texts are compared by their rows of three surviving signs: twice the common ones, divided by the sum of both.
  missed   one tablet recorded twice, but taken for two: eBL pieces with a CDLI number of their own, against the CDLI text of that number
  lost     a tablet taken for a double although it is none: the share of records that would be thrown out because of a record of ANOTHER tablet
The threshold is the highest one, in steps of 0.05, that finds at least nine of ten doubles."""

import collections, pickle, sys
import numpy as np, scipy.sparse as sp
from common import ROOT, WORK, load

sys.path.insert(0, str(ROOT / "tools"))
from addition import LEAST, triples


def compare(sets, tab, pairs=()):
    """(best likeness to a record of another tablet, for each record; likeness of the given pairs)"""
    voc = {}
    r, c = zip(*[(k, voc.setdefault(t, len(voc))) for k, s in enumerate(sets) for t in s])
    M = sp.csr_matrix((np.ones(len(r), "f4"), (r, c)), (len(sets), len(voc)))
    n, best, T = np.array([len(s) for s in sets]), np.zeros(len(sets)), M.T.tocsr()
    for a in range(0, len(sets), 400):
        X = (M[a : a + 400] @ T).tocoo()
        i, j = X.row + a, X.col
        x = 2 * X.data / (n[i] + n[j])
        k = (x >= 0.3) & (tab[i] != tab[j]) & (np.minimum(n[i], n[j]) >= LEAST)
        np.maximum.at(best, i[k], x[k])
    return best[n >= LEAST], np.array([2 * len(sets[a] & sets[b]) / (n[a] + n[b]) for a, b in pairs if min(n[a], n[b]) >= LEAST])


def main():
    F, R = load(), pickle.load(open(WORK / "manuscripts.pkl", "rb"))["R"]
    at = {r["id"]: k for k, r in enumerate(R)}
    number = lambda f: f["externalNumbers"].get("cdliNumber")
    one = collections.Counter(map(number, F.values()))  # a number shared by several pieces stands for more text than one of them has
    pairs = [(at[i], at[number(f)]) for i, f in F.items() if one[number(f)] == 1 and i in at and number(f) in at]
    lost, same = compare([triples(l[0].tolist() for l in r["L"]) for r in R], np.array([r["tab"] for r in R]), pairs)
    E = [r for r in R if r["src"] == 0]
    field, _ = compare([triples(l.split() for l in F[r["id"]]["signs"].split("\n")) for r in E], np.array([r["tab"] for r in E]))
    print(f"doubles {len(same)}; records that can be compared: {len(lost)} of {len(R)} in both collections, {len(field)} of {len(E)} by the field 'signs' of eBL")
    print("threshold  missed   lost, both collections   lost, field 'signs'")
    steps = [x / 100 for x in range(30, 100, 5)]
    for t in steps:
        print(f"{t:9.2f}{np.mean(same < t):8.3f}{np.mean(lost >= t):25.3f}{np.mean(field >= t):22.3f}")
    print("chosen:", max(t for t in steps if np.mean(same < t) <= 0.1))


if __name__ == "__main__":
    main()
