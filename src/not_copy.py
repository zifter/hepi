"""K2: does shared surviving text tell a copy from a join? Tuning half only.

For every known pair: the share of neighbouring surviving signs that both pieces have, weighted by how rare they are. Copies repeat each other's text,
two pieces of one tablet mostly do not. Restored signs are not counted.

Usage: not_copy.py [ID ID]   -> work/results/K2.csv, one row per pair without fragment numbers (run prepare.py, parse.py, labels.py first).
With two fragment numbers it prints the pair's own value."""

import collections, csv, json, pickle, sys
import numpy as np
from common import RESULTS, WORK


def bigrams(lines):
    """Pairs of neighbouring signs that survive on the clay, and the count of surviving signs."""
    out, n = set(), 0
    for line in lines:
        prev = None
        for reading, signs, state, *rest in line.get("toks", []):
            if state >= 2 or reading == "...":  # restored or added by the editor, or a gap
                prev = None
                continue
            for s in signs or ():
                if s == "X":
                    prev = None
                    continue
                n += 1
                if prev:
                    out.add((prev, s))
                prev = s
    return out, n


def features(P):
    G = {i: bigrams(x) for i, x in P.items()}
    df = collections.Counter(b for s, _ in G.values() for b in s)
    weight = lambda S: sum(np.log(len(G) / df[b]) for b in S)

    def pair(a, b):
        (x, n), (y, m) = G[a], G[b]
        return weight(x & y) / (min(weight(x), weight(y)) + 20), np.log1p(min(n, m))

    return pair


def kind(p):
    """'copy, named by scholars', 'copy, inferred' (the two pieces share no text), 'join' or None."""
    if p["kind"] == "join":
        return "join" if p["shared_text"] in ("own", "part") else "join, no text of its own"
    src = " ".join(p["source"])
    return None if "text" in src else "copy, inferred" if "trans" in src else "copy, named by scholars"


if __name__ == "__main__":
    pair = features(pickle.load(open(WORK / "parse.pkl", "rb")))
    if len(sys.argv) == 3:
        sys.exit("shared surviving text {:.3f}, log size {:.2f}".format(*pair(*sys.argv[1:])))
    rows = [(p, kind(p)) for p in json.load(open(WORK / "labels.json")) if p["split"] == "dev" and not p["doubt"]]
    rows = [(p, k) for p, k in rows if k]
    rg = np.random.default_rng()
    u = sorted({p["wide"] for p, _ in rows})
    code = dict(zip(u, rg.permutation(len(u)) + 1))
    with open(RESULTS / "K2.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "kind", "shared_text", "log_size"])
        for i in rg.permutation(len(rows)):
            p, k = rows[i]
            s, n = pair(p["a"], p["b"])
            w.writerow([code[p["wide"]], k, f"{s:.4g}", f"{n:.4g}"])
    print(collections.Counter(k for _, k in rows))
