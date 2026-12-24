"""Search by shared sign sequences (TF-IDF, Sparck Jones 1972). Variants are compared on dev; the best one is scored on test."""

import collections, json, math
from common import JOBS, RESULTS, WORK, load, ngrams

P = json.load(open(WORK / "pairs.json"))
known = collections.defaultdict(set)
for a, b in P["all_known"]:
    known[a].add(b)
    known[b].add(a)
F = load()
VARIANTS = {
    f"n{min(ns)}-{max(ns)}/{norm}{'/L' if L else ''}": (ns, norm, L)
    for ns in ((1, 2, 3), (2, 3), (2, 3, 4))
    for norm in ("overlap", "cosine", "sum")
    for L in (0, 1)
}
GR = {i: ngrams(f, (1, 2, 3, 4)) for i, f in F.items()}
df = collections.Counter(g for s in GR.values() for g in s)
N = len(GR)
inv = collections.defaultdict(list)
for i, s in GR.items():
    for g in s:
        if 1 < df[g]:
            inv[g].append(i)


def weight(g, L):
    return math.log(N / df[g]) * (len(g) if L else 1)


norms = {}


def rank(q, variant):
    ns, norm, L = VARIANTS[variant]
    key = (ns, norm, L)
    if key not in norms:
        p = 2 if norm == "cosine" else 1
        norms[key] = {i: sum(weight(g, L) ** p for g in s if len(g) in ns) for i, s in GR.items()}
    T = norms[key]
    sc = collections.Counter()
    for g in GR[q]:
        if len(g) in ns and df[g] > 1:
            w = weight(g, L) ** (2 if norm == "cosine" else 1)
            for d in inv[g]:
                sc[d] += w
    del sc[q]
    if norm == "overlap":  # otherwise tiny fragments get a false 1.0
        for d in sc:
            sc[d] /= min(T[q], T[d]) + 30
    elif norm == "cosine":
        for d in sc:
            sc[d] /= math.sqrt(T[q] * T[d])
    return [d for d, _ in sorted(sc.items(), key=lambda x: (-x[1], x[0]))]


def queries(split, kind):
    """Query = a fragment with a usable pair. Its other known neighbours are removed from the results."""
    q = collections.defaultdict(set)
    for p in P["pairs"]:
        if p["split"] == split and p["kind"] == kind:
            q[p["a"]].add(p["b"])
            q[p["b"]].add(p["a"])
    return q


def best_rank(q, truth, variant):
    r = [d for d in rank(q, variant) if d in truth or d not in known[q]]
    return next((k for k, d in enumerate(r, 1) if d in truth), 10**6)


KS = (1, 10, 50, 300)


def recall(rs):
    return {k: round(sum(r <= k for r in rs) / len(rs), 3) for k in KS}


if __name__ == "__main__":
    import random
    from concurrent.futures import ProcessPoolExecutor

    out = {"dev": {}, "test": {}}
    jobs = {}
    with ProcessPoolExecutor(JOBS) as ex:
        for kind in ("join", "dupl"):
            qs = sorted(queries("dev", kind).items())
            random.Random(1).shuffle(qs)
            qs = qs[:80]
            for v in VARIANTS:
                jobs[kind, v] = [ex.submit(best_rank, q, t, v) for q, t in qs]
        for (kind, v), fs in jobs.items():
            out["dev"].setdefault(kind, {})[v] = recall([f.result() for f in fs])
        for kind in ("join", "dupl"):
            best = max(out["dev"][kind], key=lambda v: (out["dev"][kind][v][10] + out["dev"][kind][v][50], v))
            qs = sorted(queries("test", kind).items())
            rs = [f.result() for f in [ex.submit(best_rank, q, t, best) for q, t in qs]]
            out["test"][kind] = dict(variant=best, n=len(qs), recall=recall(rs), ranks={q: r for (q, _), r in zip(qs, rs)})
    json.dump(out, open(RESULTS / "baseline.json", "w"), indent=1, ensure_ascii=False)
    for kind in ("join", "dupl"):
        for v, r in sorted(out["dev"][kind].items(), key=lambda x: -x[1][10])[:4]:
            print("dev", kind, v, r)
        t = out["test"][kind]
        print("TEST", kind, t["variant"], "n=", t["n"], t["recall"])
