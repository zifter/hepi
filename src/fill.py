"""G1: one answer with a stated chance for every hidden place, from copies and the language model.

Usage: fill.py tune    learns on the tuning tablets, in five parts by tablet        -> work/fill-model.pkl
       fill.py check   one run on the other half                                     -> work/results/G1.csv, G1-sure.csv, G1-answers.csv, G1-bins.csv"""

import collections, csv, pickle, sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as Trees
from sklearn.isotonic import IsotonicRegression
from common import RESULTS, WORK
import gaps as G

SURE = 0.9
TWIN = (0.95, 30)  # share of common triples, triples: the same text recorded twice counts as the same tablet
STRICT = (0.8, 8)


def options(q, copies=True, twin=TWIN):
    """Possible answers and their features. Every tablet votes once, with its best line."""
    k, T, D = q["k"], {}, {}
    V = [v for v in q["copy"] if not (v[6] >= twin[0] and v[7] >= twin[1])] if copies else []
    for v in sorted(V, key=lambda v: -(v[1] + v[2])):
        T.setdefault(v[5], v)
    V = list(T.values())
    for v in V:
        D.setdefault(v[0], []).append(v)
    total, best = sum((v[1] + v[2]) ** 2 for v in V) + 1e-6, V[0][1] + V[0][2] if V else 0
    lm = dict(q["lm"])
    mx = max(lm.values())
    Z = sum(np.exp(p - mx) for p in lm.values())
    keys = list(D)[:12]
    keys += [s for s in list(lm)[:6] if s not in keys]
    X = []
    for s in keys:
        d, p = D.get(s, []), lm.get(s)
        w = [v[1] + v[2] for v in d]
        top = lambda f: max(map(f, d), default=0)
        votes = [len(d), w[0] if w else 0, sum(x * x for x in w) / total, best - (w[0] if w else 0)]
        exact = [top(lambda v: v[n]) for n in (1, 2, 3, 4)] + [top(lambda v: v[3] + v[4])]
        model = [np.exp(p - mx) / Z if p is not None else 0, mx - p if p is not None else 9, mx / (k + 3), p is not None]
        X.append([k, q["side"] != 0, q["ctx"], q["ctxn"], len(V), best, *votes, *exact, *model])
    return keys, np.array(X, float)


def learn(Q, copies):
    C = [options(q, copies) for q in Q]
    y = np.concatenate([[s == q["true"] for s in k] for (k, _), q in zip(C, Q)])
    t = Trees(max_iter=150, learning_rate=0.06, max_leaf_nodes=15, min_samples_leaf=40, l2_regularization=1.0, random_state=0)
    return t.fit(np.concatenate([x for _, x in C]), y)


def answer(m, Q, copies, **kw):
    """[(answer, raw score)]"""
    C = [options(q, copies, **kw) for q in Q]
    p, out, a = m.predict_proba(np.concatenate([x for _, x in C]))[:, 1], [], 0
    for k, _ in C:
        z = p[a : a + len(k)]
        a += len(k)
        i = int(np.argsort(-z, kind="stable")[0])
        out.append((k[i], float(z[i])))
    return out


def tune(Q):
    t, M = np.array([q["tab"] for q in Q]), {}
    part = np.random.default_rng(1).integers(0, 5, t.max() + 1)[t]
    for copies in (True, False):
        o = [None] * len(Q)
        for z in range(5):
            i = np.where(part == z)[0]
            m = learn([q for q, a in zip(Q, part) if a != z], copies)
            for a, b in zip(i, answer(m, [Q[j] for j in i], copies)):
                o[a] = b
        y = np.array([x[0] == q["true"] for x, q in zip(o, Q)])
        stated = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit([x[1] for x in o], y)
        M[copies] = learn(Q, copies), stated
        print("with copies" if copies else "without", len(Q), "gaps, right", round(y.mean(), 3))
    pickle.dump(M, open(WORK / "fill-model.pkl", "wb"))


def kind(B, q):
    g = B.genre.get(B.R[B.own[q["l"]]]["id"], "")
    for word, name in (("Lexicography", "lexical"), ("ARCHIVAL", "archival"), ("MONUMENTAL", "royal"), ("CANONICAL", "canonical")):
        if word in g:
            return name
    return "not given"


def check(Q, B):
    M = pickle.load(open(WORK / "fill-model.pkl", "rb"))

    def run(copies, **kw):
        r = answer(M[copies][0], Q, copies, **kw)
        return [s for s, _ in r], M[copies][1].predict([p for _, p in r])

    (both, p), (_, p0), (strict, _) = run(True), run(False), run(True, twin=STRICT)
    right = lambda A: np.array([int(a == q["true"]) for a, q in zip(A, Q)])
    real = lambda q: [v for v in q["copy"] if not (v[6] >= TWIN[0] and v[7] >= TWIN[1])]
    closest = [max(real(q), key=lambda v: v[1] + v[2], default=(None,))[0] for q in Q]
    y, again, tab = right(both), right(strict), np.array([q["tab"] for q in Q])
    rg = np.random.default_rng(3)
    code = np.unique(tab, return_inverse=True)[1]
    code, order = (rg.permutation(code.max() + 1) + 1)[code], rg.permutation(len(Q))

    def write(name, head, rows):
        with open(RESULTS / f"G1{name}.csv", "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([head.split(), *rows])

    cols = y, right([q["lm"][0][0] for q in Q]), right(closest), right([q["freq"] for q in Q])
    write("", "group program no_copies closest_copy common_sign", [(code[i], *(c[i] for c in cols)) for i in order])
    write("-sure", "group sure sure_no_copies right_strict", [(code[i], int(p[i] >= SURE), int(p0[i] >= SURE), again[i]) for i in order])
    rows = []
    for i in order[p[order] >= SURE]:
        q = Q[i]
        n = len({v[5] for v in real(q) if v[0] == both[i]})
        support = "none" if n == 0 else "1" if n == 1 else "2-4" if n < 5 else "5 or more"
        rows.append((code[i], y[i], kind(B, q), q["k"], "edge" if q["side"] else "middle", n, support))
    write("-answers", "group right genre signs place tablets_with_this_answer support", rows)
    ten = np.minimum((p * 10).astype(int), 9)
    bins = [(p[ten == z].mean(), y[ten == z].mean(), (ten == z).sum()) for z in range(10) if (ten == z).any()]
    write("-bins", "stated right gaps", [(round(a, 4), round(b, 4), n) for a, b, n in bins])
    print(len(Q), "gaps,", len(set(tab)), "tablets; right", y.mean().round(3), "sure", (p >= SURE).mean().round(3), "of them right", y[p >= SURE].mean().round(3))
    print("average gap between the stated chance and the share right", round(sum(abs(a - b) * n for a, b, n in bins) / len(Q), 4))


if __name__ == "__main__":
    if sys.argv[1:] not in (["tune"], ["check"]):
        sys.exit(__doc__)
    Q = pickle.load(open(WORK / f"gaps-{sys.argv[1]}.pkl", "rb"))
    tune(Q) if sys.argv[1] == "tune" else check(Q, G.Base())
