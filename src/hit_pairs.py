"""Is it a join, or another part or copy of the same composition? Features of a pair, and models trained on exactly this question.

  hit_pairs.py feats        tuning part only -> work/hittite/pairs-dev.pkl (after hit_strong.py feats dev and babylonian)
  hit_pairs.py compare      eight variants and controls, 5 folds, a composition is never split -> work/results/K6.csv

A fragment is asked about each of its joins against all fragments of other tablets with the same CTH number. Measure: share of right orderings,
ties count one half, so 0.5 is a coin toss."""

import collections, csv, json, multiprocessing, pickle, sys, time
import numpy as np, scipy.sparse as sp
from hit_read import OUTER, WORK
from common import JOBS
from hit_pieces import runs, triples
from hit_simple import Tfidf, ci
from hit_tasks import DRAWER

GROUPS = {
    "text": ["cos13", "cos1", "words", "contain", "rare", "rare_idf", "longest", "block_T", "block_n", "min_n"],
    "place": ["near_sum", "near_max", "near_n", "side_sum", "side_max", "side_n", "over_sum", "over_max", "over_n", "span_over", "span_gap"],
    "layout": ["full_len", "max_len", "rule_rate", "par_len", "left", "right", "left_right"],
    "habit": ["h_homophone", "h_plural", "h_start", "h_form", "h_logogram", "h_ruling"],
    "size": ["n_cand"],
}
NAMES = [x for g in GROUPS.values() for x in g]


def layout(ls):
    """Physical habits of one fragment. Fully lost lines are dropped first: they mark a line shared with another fragment."""
    L = [x for x in ls if any(r != "..." for r, *_ in x["toks"])]
    n = lambda x: sum(max(1, len(s)) for r, s, z, *_ in x["toks"] if r != "..." and z < 2)
    whole = [n(x) for x in L if len(x["toks"]) > 1 and not any(r == "..." for r, *_ in x["toks"])]
    k = np.array([x["rule"] > 0 for x in L], float)
    gaps = np.diff(np.where(k)[0])
    return [
        np.log(np.median(whole)) if len(whole) >= 2 else np.nan,
        np.log(max([n(x) for x in L] or [1]) + 1),
        k.mean() if len(L) >= 5 else np.nan,
        np.log(np.median(gaps)) if len(gaps) else np.nan,
        np.mean([not x["lb"] for x in L]) if L else np.nan,
        np.mean([not x["rb"] for x in L]) if L else np.nan,
    ]


def longest(a, b):
    """Length of the longest chain of signs present in both."""
    best = 0
    A = [s for _, s in a]
    sub = {}
    for n in range(3, 40):
        sub = {s[k : k + n] for s in A for k in range(len(s) - n + 1)}
        if not any(s[k : k + n] in sub for _, s in b for k in range(len(s) - n + 1)):
            break
        best = n
    return best


def spans(Z, q):
    """{third manuscript side: (first, last line)} touched by fragment q, and the same per fragment is read from the edge table."""
    a = Z.byown[Z.own0[q] : Z.own0[q + 1]]
    c = Z.E["c"][a]
    o = {}
    for u, r in zip(Z.C.uid[c], Z.C.row[c]):
        x = o.setdefault(int(u), [r, r])
        x[0], x[1] = min(x[0], r), max(x[1], r)
    return o


def features(Q, cand, P, F):
    """Q: query ids; cand: {query: candidate ids}. Returns {query: matrix with columns NAMES}."""
    from feats import placer, third
    from meta import Meta

    Z = placer()
    ids = Z.C.ids
    ix = {i: k for k, i in enumerate(ids)}
    B, _ = pickle.load(open(WORK / "blocks.pkl", "rb"))
    M = Meta(F, {i: [x for x in ls if any(r != "..." for r, *_ in x["toks"])] for i, ls in P.items()})  # without the empty lines, see layout()
    R = {i: runs(P[i]) for i in ids}
    m13, m1 = Tfidf(R, (1, 2, 3)), Tfidf(R, (1,))
    W = {i: [(0, tuple("".join(s) for s in v)) for v in words(P[i])] for i in ids}
    mw = Tfidf(W, (1, 2))
    T = {i: triples(P[i]) for i in ids}
    df = collections.Counter(t for v in T.values() for t in v)
    lay = np.array([layout(P[i]) for i in ids])
    size = np.array([sum(len(s) for _, s in R[i]) for i in ids], float)
    # aligned stretches between two fragments: best block, both directions
    n = len(ids)
    a, c = B["ua"] // 100, B["uc"] // 100
    key = np.minimum(a, c) * n + np.maximum(a, c)
    order = np.lexsort((-B["T"], key))
    first = np.r_[True, key[order][1:] != key[order][:-1]]
    bk, bT, bn = key[order][first], B["T"][order][first], B["n"][order][first]
    Sp = {}
    out = {}
    for q in Q:
        k = ix[q]
        C = np.array([ix[c] for c in cand[q]])
        th = third(Z, k, n)[C]
        pk = np.minimum(k, C) * n + np.maximum(k, C)
        j = np.minimum(np.searchsorted(bk, pk), len(bk) - 1)
        hit = bk[j] == pk
        sq = Sp.setdefault(k, None) or spans(Z, k)
        Sp[k] = sq
        X = np.zeros((len(C), len(NAMES)))
        cs = np.c_[m13.ask(R[q])[C], m1.ask(R[q])[C], mw.ask(W[q])[C]]
        hb = M.features(q, C)[:, 10:16]
        for z, c in enumerate(C):
            i = ids[c]
            g = T[q] & T[i]
            rare = [t for t in g if df[t] <= 20]
            if Sp.get(int(c)) is None:
                Sp[int(c)] = spans(Z, int(c))
            sc = Sp[int(c)]
            ov = [min(sq[u][1], sc[u][1]) - max(sq[u][0], sc[u][0]) + 1 for u in sq.keys() & sc.keys()]
            la, lb = lay[k], lay[c]
            X[z] = [
                *cs[z], len(g) / max(1, min(len(T[q]), len(T[i]))), np.log1p(len(rare)), sum(np.log(n / df[t]) for t in rare), longest(R[q], R[i]) if g else 0,
                bT[j[z]] if hit[z] else 0, bn[j[z]] if hit[z] else 0, np.log1p(min(size[k], size[c])),
                *th[z], max([x for x in ov if x > 0], default=0), min([1 - x for x in ov if x <= 0], default=99),
                abs(la[0] - lb[0]), abs(la[1] - lb[1]), abs(la[2] - lb[2]), abs(la[3] - lb[3]), abs(la[4] - lb[4]), abs(la[5] - lb[5]),
                max(la[4] * lb[5], la[5] * lb[4]),
                *hb[z], np.log1p(size[c]),
            ]
        out[q] = X
    return out


def words(ls):
    for x in ls:
        cur, w0, line = [], None, []
        for r, s, z, w, *_ in x["toks"]:
            if r == "..." or z >= 2 or not s or "X" in s:
                cur, w0 = [], None
                continue
            if w != w0:
                if cur:
                    line.append(cur)
                cur, w0 = [], w
            cur = cur + list(s)
        if cur:
            line.append(cur)
        if line:
            yield line


def candidates(part):
    """Answers and all fragments of other tablets with the same CTH number."""
    I = json.load(open(WORK / "tablets.json"))
    o = lambda i: I[i.rstrip("ul")]
    P = pickle.load(open(WORK / "parse.pkl", "rb"))
    by = collections.defaultdict(list)
    for i in P:
        if o(i)["cth"] not in DRAWER:
            by[o(i)["cth"]].append(i)
    X, cand = [], {}
    for x in json.load(open(WORK / "tasks.json")):
        if x["part"] != part:
            continue
        neg = [i for i in by.get(x["cth"], ()) if o(i)["tablet"] != o(x["q"])["tablet"]]
        if neg:
            X.append(x)
            cand[x["q"]] = [*x["answers"], *neg]
    return I, P, X, cand


VARIANTS = {
    "v2": ["text"],
    "v3": ["text", "place"],
    "v4": ["text", "layout"],
    "v5": ["text", "habit"],
    "v6": ["text", "place", "layout", "habit", "size"],
    "v7": ["text", "place", "layout", "habit"],
    "v8": ["text", "place", "layout", "habit", "size", "b"],
}


def matrix(D, q, groups):
    c = [NAMES.index(x) for g in groups if g != "b" for x in GROUPS[g]]
    X = D["F"][q][:, c].astype(float)
    if "b" in groups:
        b = D["b"][q]
        X = np.c_[X, np.where(np.isfinite(b), b, -5.0), np.isfinite(b)]
    # the same numbers relative to the other candidates of this query
    m = np.nanmean(np.where(np.isfinite(X), X, np.nan), 0) if len(X) else 0
    s = np.nanstd(X, 0) + 1e-6
    return np.hstack([X, (X - m) / s])


def fit(D, X, groups, perm=None):
    import evalr as E

    A = []
    for x in X:
        y = np.arange(len(D["cand"][x["q"]])) < len(x["answers"])
        if perm is not None:
            y = perm.permutation(y)
        A.append((matrix(D, x["q"], groups), y))
    Z = np.vstack([a for a, _ in A])
    md = np.nan_to_num(np.nanmedian(Z, 0))
    fill = lambda a: np.hstack([np.where(np.isfinite(a), a, md), ~np.isfinite(a)])
    return groups, md, E.fit([(fill(a), y) for a, y in A])


def scores(D, Q, M):
    """{query: scores of its candidates}; one prediction call for all queries, then the scale is set inside each query as in evalr.score."""
    groups, md, (lr, trees) = M
    A = [matrix(D, q, groups) for q in Q]
    A = [np.hstack([np.where(np.isfinite(a), a, md), ~np.isfinite(a)]) for a in A]
    Z = np.vstack(A)
    cut = np.cumsum([len(a) for a in A])[:-1]
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9)
    u, w = lr.decision_function(Z), sum(t.decision_function(Z) for t in trees)
    return {q: z(x) + z(y) for q, x, y in zip(Q, np.split(u, cut), np.split(w, cut))}


def hand(D, q):
    """V1, no training: likeness minus a penalty for a shared stretch of text."""
    F = D["F"][q]
    g = lambda n: F[:, NAMES.index(n)]
    return 10 * g("cos1") + 5 * g("cos13") - 1.0 * g("rare") - 0.1 * g("over_sum") + 0.1 * g("side_sum")


def add_b(D, part, which="akk"):
    """The score of the frozen search model; -inf if the fragment was not among its candidates."""
    import hit_strong as S

    F, _ = S.load(part)
    p = S.predict({"strong": pickle.load(open(WORK / f"model-{which}.pkl", "rb"))["strong"]}, F["rows"])["strong"]
    D["b"] = {}
    for q, r, s in zip(F["Q"], F["rows"], p):
        if q in D["cand"]:
            z = dict(zip([F["ids"][c] for c in r["c"]], s))
            D["b"][q] = np.array([z.get(i, -np.inf) for i in D["cand"][q]])


def measure(D, X, S, I, P, say=print, name=""):
    """Share of right orderings: all rivals, R/N, and three stricter choices of rivals. Returns {rivals: {query: value}}."""
    o = lambda i: I[i.rstrip("ul")]
    vol = lambda i: " ".join(o(i)["name"].split(".")[0].split()[:2]) if "." in o(i)["name"] else ""
    jr = NAMES.index("rare")
    out = collections.defaultdict(dict)
    for x in X:
        q = x["q"]
        s, c, k = S[q], D["cand"][q], len(x["answers"])
        rare = np.expm1(D["F"][q][:, jr]).round()
        n = D["F"][q][:, NAMES.index("n_cand")]
        neg = np.arange(len(c)) >= k
        near = np.zeros(len(c), bool)
        for a in range(k):
            w = np.where(neg & (np.abs(n - n[a]) < 0.25))[0]
            near[w] = True
        sets = {"all": neg, "R repeats": neg & (rare >= 4), "N no repeat": neg & (rare < 4), "same size": near, "from joined tablets": neg & np.array([o(i)["mark"] > 0 for i in c]), "same volume": neg & np.array([vol(i) != "" and vol(i) == vol(q) for i in c])}
        for m, w in sets.items():
            if w.any():
                a = s[:k][:, None]
                if m == "same size":  # each answer only against rivals of its own size
                    v = [np.mean((s[j] > s[w2]) + 0.5 * (s[j] == s[w2])) for j in range(k) if (w2 := neg & (np.abs(n - n[j]) < 0.25)).any()]
                    out[m][q] = np.mean(v)
                else:
                    out[m][q] = np.mean((a > s[w]) + 0.5 * (a == s[w]))
    T = {x["q"]: x["tablet"] for x in X}
    if name:
        say(f"{name:26}", " | ".join(m + " " + ci(list(v.values()), [T[q] for q in v]) for m, v in out.items()))
    return out


def fold_scores(job):
    n, g = job
    D, J, f = SHARED
    o = {}
    for k in range(5):
        m = fit(D, [x for x in J if f[x["q"]] != k], g, np.random.default_rng(k) if "shuffled" in n else None)
        o.update(scores(D, [x["q"] for x in D["X"] if f[x["q"]] == k], m))
    return n, o


def compare():
    I, P, _, _ = candidates("dev")
    D = pickle.load(open(WORK / "pairs-dev.pkl", "rb"))
    add_b(D, "dev")
    J = [x for x in D["X"] if x["kind"] == "join"]
    c = np.unique([x["cth"] for x in D["X"]], return_inverse=True)[1]
    f = dict(zip([x["q"] for x in D["X"]], (np.random.default_rng(5).permutation(c.max() + 1) % 5)[c]))
    print("queries", len(J), "tablets", len({x["tablet"] for x in J}), "compositions", len({x["cth"] for x in J}))
    col = lambda n: {q: v[:, NAMES.index(n)] for q, v in D["F"].items()}
    M = {"simple": col("cos13"), "b": D["b"], "size": col("n_cand"), "v1": {q: hand(D, q) for q in D["F"]}}
    global SHARED
    SHARED = D, J, f
    with multiprocessing.get_context("fork").Pool(JOBS) as p:
        M.update(p.imap(fold_scores, {**VARIANTS, "shuffled": VARIANTS["v6"]}.items()))
    A = {n: measure(D, J, s, I, P, name=n) for n, s in M.items()}
    # columns: the answer against all rivals; for the search b and the best variant also against each kind of rival
    cols = {n: A[n]["all"] for n in M}
    for n in ("b", "v8"):
        for m, k in (("R repeats", "same_text"), ("N no repeat", "other_text"), ("same size", "same_size"), ("from joined tablets", "from_joined")):
            cols[f"{n}_{k}"] = A[n][m]
    num = {t: k + 1 for k, t in enumerate(np.random.default_rng(1).permutation(sorted({x["tablet"] for x in J})))}
    with open(OUTER / "results" / "K6.csv", "w", newline="") as g:
        w = csv.writer(g)
        w.writerow(["group", *cols])
        w.writerows(sorted([[num[x["tablet"]], *(round(float(v[x["q"]]), 4) if x["q"] in v else "" for v in cols.values())] for x in J], key=lambda r: (r[0], r[1])))


if __name__ == "__main__":
    t = time.time()
    if sys.argv[1] == "feats":
        I, P, X, cand = candidates("dev")
        F = {f["_id"]: f for f in json.load(open(WORK / "fragments.json"))}
        print("queries", len(X), "pairs", sum(map(len, cand.values())), flush=True)
        G = features([x["q"] for x in X], cand, P, F)
        pickle.dump(dict(X=X, cand=cand, F=G), open(WORK / "pairs-dev.pkl", "wb"), 4)
    else:
        compare()
    print(round(time.time() - t), "s")
