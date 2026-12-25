"""Plain search by shared sign chains, and the leak checks that need no trained model.

  hit_simple.py dev|test   ->  table; ranks go to work/hittite/results/simple-<part>.json
Rank = place of the best right answer among ALL fragments of the pool; other pieces of the same tablet that are not answers are skipped.
Every mean is taken inside a tablet first; intervals resample tablets."""

import collections, json, pickle, sys
import numpy as np, scipy.sparse as sp
from hit_read import WORK
from hit_pieces import runs
from hit_tasks import DRAWER


def ci(v, tab, n=2000):
    d = collections.defaultdict(list)
    for x, t in zip(v, tab):
        d[t].append(float(x))
    m = np.array([np.mean(x) for x in d.values()])
    b = m[np.random.default_rng(0).integers(0, len(m), (n, len(m)))].mean(1)
    return f"{m.mean():.3f} [{np.quantile(b, .025):.3f}; {np.quantile(b, .975):.3f}] n={len(m)}"


class Tfidf:
    """Cosine of log-counted, rarity-weighted chains of n signs. R = {fragment: [(line, signs)]}"""

    def __init__(s, R, ns=(3,)):
        s.ids = sorted(R)
        s.ix = {i: k for k, i in enumerate(s.ids)}
        s.ns, s.voc = ns, {}
        X = s.count([R[i] for i in s.ids], True)
        df = np.bincount(X.indices, minlength=X.shape[1])
        s.w = sp.diags(np.log(len(s.ids) / np.maximum(df, 1)).astype("f4"))
        s.X = s.unit(X @ s.w)
        s.XT = s.X.T.tocsr()

    def count(s, rows, grow=False):
        r, c, v = [], [], []
        for k, x in enumerate(rows):
            for g, n in collections.Counter(z[a : a + m] for _, z in x for m in s.ns for a in range(len(z) - m + 1)).items():
                j = s.voc.setdefault(g, len(s.voc)) if grow else s.voc.get(g)
                if j is not None:
                    r.append(k), c.append(j), v.append(1 + np.log(n))
        return sp.csr_matrix((np.array(v, "f4"), (r, c)), (len(rows), len(s.voc)))

    unit = staticmethod(lambda X: sp.diags(1 / (np.sqrt(np.asarray(X.multiply(X).sum(1)).ravel()) + 1e-9)) @ X)

    def ask(s, x):
        return np.asarray((s.unit(s.count([x]) @ s.w) @ s.XT).todense()).ravel()


def place(m, v, q, answers, ignore=()):
    """Ties count against us: equal scores are placed at the end of the tie."""
    v = v.copy()
    v[[m.ix[i] for i in (q, *ignore) if i in m.ix]] = -1
    a = [m.ix[i] for i in answers]
    v[a] += 1e-7
    b = v[a].max()
    v[a] = -1
    return int((v >= b - 1e-7).sum()) + 1


def copies(I, R, X):
    """{query: fragments of OTHER tablets with the same CTH number that keep the same passage}, and the same for 'no shared chain at all'."""
    cth, T = collections.defaultdict(list), {}
    for i in R:
        o = I[i.rstrip("ul")]
        if o["cth"] not in DRAWER:
            cth[o["cth"]].append(i)
    df = collections.Counter()
    for i, x in R.items():
        T[i] = {(z[a : a + 3]): l for l, z in x for a in range(len(z) - 2)}
        df.update(T[i].keys())
    C, H = {}, {}
    for x in X:
        q = x["q"]
        t = I[q.rstrip("ul")]["tablet"]
        C[q], H[q] = [], []
        for b in cth.get(x["cth"], ()):
            if b == q or I[b.rstrip("ul")]["tablet"] == t:
                continue
            g = [k for k in T[q].keys() & T[b].keys()]
            rare = [k for k in g if df[k] <= 20]
            if len(rare) >= 4 and len({T[q][k] for k in rare}) >= 2 and len({T[b][k] for k in rare}) >= 2:
                C[q].append(b)
            elif not g:
                H[q].append(b)
    return C, H


def main(part):
    I = json.load(open(WORK / "tablets.json"))
    P = pickle.load(open(WORK / "parse.pkl", "rb"))
    X = [x for x in json.load(open(WORK / "tasks.json")) if x["part"] == part]
    R = {i: runs(ls) for i, ls in P.items()}
    J = [x for x in X if x["kind"] == "join"]
    K = [x for x in X if x["kind"] == "cut"]
    tab = lambda S: [x["tablet"] for x in S]
    save = {}

    def show(nm, S, r, ks=(1, 10, 50)):
        save[nm] = dict(zip([x["q"] for x in S], r))
        print(f"{nm:58}", " | ".join(f"top-{k} " + ci(np.array(r) <= k, tab(S)) for k in ks), flush=True)

    m = Tfidf(R)
    V = {x["q"]: m.ask(R[x["q"]]) for x in X}
    rk = lambda m, V, S: [place(m, V[x["q"]], x["q"], x["answers"], x["ignore"]) for x in S]
    rj, rc = rk(m, V, J), rk(m, V, K)
    show("(a) shared triples, joins", J, rj)
    show("    shared triples, artificial cuts", K, rc)
    for ty in ("+", "(+)"):
        S = [(x, r) for x, r in zip(J, rj) if set(x["answers"].values()) == {ty}]
        show(f"    joins {ty} only", [x for x, _ in S], [r for _, r in S], (1, 10))
    for lo, hi in ((0, 20), (20, 40), (40, 100), (100, 10**6)):
        S = [(x, r) for x, r in zip(J, rj) if lo <= x["n"] < hi]
        show(f"    query of {lo}-{hi} signs", [x for x, _ in S], [r for _, r in S], (10,))
    m3 = Tfidf(R, (1, 2, 3))
    V3 = {x["q"]: m3.ask(R[x["q"]]) for x in X}
    show("    chains of 1-3 signs (the eBL baseline), joins", J, rk(m3, V3, J))
    show("    chains of 1-3 signs, artificial cuts", K, rk(m3, V3, K))
    # controls
    g = np.random.default_rng(1).permutation(len(J))
    S = [(J[i], J[j]) for i, j in enumerate(g) if J[i]["tablet"] != J[j]["tablet"]]
    show("control: partner of another tablet", [a for a, _ in S], [place(m, V[a["q"]], a["q"], b["answers"], a["ignore"]) for a, b in S], (10,))
    L = np.array([sum(len(z) for _, z in R[i]) for i in m.ids], float)
    show("control: the longest fragments first", J, [place(m, L, x["q"], x["answers"], x["ignore"]) for x in J], (10,))
    rg = np.random.default_rng(2)

    def mix(x):
        f = [s for _, z in x for s in z]
        f = [f[k] for k in rg.permutation(len(f))]
        o, k = [], 0
        for l, z in x:
            o.append((l, tuple(f[k : k + len(z)])))
            k += len(z)
        return o

    show("control: signs of the query shuffled, triples", J, [place(m, m.ask(mix(R[x["q"]])), x["q"], x["answers"], x["ignore"]) for x in J], (10,))
    show("control: signs of the query shuffled, chains 1-3", J, [place(m3, m3.ask(mix(R[x["q"]])), x["q"], x["answers"], x["ignore"]) for x in J], (10,))
    # leaks
    Rs = {i: runs(ls, True) for i, ls in P.items()}
    ms = Tfidf(Rs)
    show("leak check: intact signs only", J, rk(ms, {x["q"]: ms.ask(Rs[x["q"]]) for x in J}, J), (10,))
    show("leak check: intact signs only, artificial cuts", K, rk(ms, {x["q"]: ms.ask(Rs[x["q"]]) for x in K}, K), (10,))
    Re = {i: edge(P[i], R[i]) for i in P}
    me = Tfidf(Re)
    show("leak check: without lines next to a shared line", J, rk(me, {x["q"]: me.ask(Re[x["q"]]) for x in J}, J), (10,))
    for k, z in ((True, "merged from separate editions"), (False, "edited as one text")):
        S = [(x, r) for x, r in zip(J, rj) if x["merged"] == k]
        if S:
            show("leak check: " + z, [x for x, _ in S], [r for _, r in S], (10,))
    C, H = copies(I, R, X)
    pr = np.array([I[i.rstrip("ul")]["project"] for i in m.ids])
    same, other, up, tb = [], [], [], []
    for x in J:
        c = [m.ix[b] for b in C[x["q"]]]
        a = [m.ix[b] for b in x["answers"]]
        v = V[x["q"]]
        if c:
            up.append(v[c].max() > v[a].max())
            tb.append(x["tablet"])
        s, o = [k for k in c if pr[k] == x["project"]], [k for k in c if pr[k] != x["project"]]
        if s and o:
            same.append(np.mean([v[k] for k in s]))
            other.append(np.mean([v[k] for k in o]))
    print("queries with a known copy", len(up), "| copy above the join", ci(up, tb) if up else "")
    print("copies edited in the same project / in another one: mean score", round(float(np.mean(same)), 3) if same else "", round(float(np.mean(other)), 3) if other else "", "n", len(same))
    json.dump(save, open(WORK / "results" / f"simple-{part}.json", "w"))


def edge(ls, R):
    bad = {k + d for k, x in enumerate(ls) if x["shared"] for d in (-1, 0, 1)}
    return [(l, z) for l, z in R if l not in bad]


if __name__ == "__main__":
    main(sys.argv[1])
