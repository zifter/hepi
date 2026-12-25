"""I1: from which text is a small piece, and from which line?

Usage: identify.py tune    learns when to say "I know this text", on the tuning tablets   -> work/identify-model.pkl
       identify.py check   one run on the other half                                        -> work/results/I1.csv
After manuscripts.py. The name of a text is never searched: a query gives only its surviving signs, and the collection is the named lines of OTHER tablets,
without near-identical records. A piece is five lines in a row and up to five signs of each."""

import collections, csv, pickle, sys, time
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as Trees
from sklearn.isotonic import IsotonicRegression
from common import RESULTS, WORK
from gaps import Base, sha

SURE = 0.9
WEIGHT = {1: 0.15, 2: 1.0, 3: 1.5}  # by the length of a chain of signs


def chains(S):
    return {tuple(S[i : i + n]) for n in (1, 2, 3) for i in range(len(S) - n + 1) if min(S[i : i + n]) >= 0}


class Texts:
    """Named lines of one collection (0 eBL, 1 CDLI)."""

    def __init__(s, B, src):
        lines, where, s.on, s.signs = [], collections.defaultdict(list), collections.defaultdict(set), {}
        s.line_on = collections.defaultdict(set)
        for r in B.R:
            if r["src"] != src or not any(r["lab"]):
                continue
            all_ = s.signs.setdefault(r["tab"], set())
            for l, names in zip(r["L"], r["lab"]):
                if names:
                    g = chains(l[0].tolist())
                    all_ |= g
                    for x in g:
                        where[x].append(len(lines))
                    for w, n in names:
                        s.on[w].add(r["tab"])
                        s.line_on[w, n].add(r["tab"])
                    lines.append((r["tab"], names))
        s.n = len(s.signs)
        df = collections.Counter(g for v in s.signs.values() for g in v)
        s.idf = {g: np.log((1 + s.n) / (1 + c)) for g, c in df.items()}
        s.names = sorted(s.on)
        s.num = {w: k for k, w in enumerate(s.names)}
        s.tab = np.array([t for t, _ in lines])
        s.at = np.r_[0, np.cumsum([len(b) for _, b in lines])]
        s.w, s.no = np.array([s.num[w] for _, b in lines for w, _ in b]), np.array([n for _, b in lines for _, n in b])
        s.where = {g: np.array(v) for g, v in where.items()}

    def rare(s, g):
        return s.idf.get(g, np.log(1 + s.n))

    def ask(s, rows, tab, without=()):
        """([(score, text, shift)], line for every row, features). Lines must follow in order: row number and line number differ by one shift, give or take 1."""
        gq, full, A = set().union(*map(chains, rows)), 0, []
        nk, nr = sum(x >= 0 for r in rows for x in r), sum(any(x >= 0 for x in r) for r in rows)
        ban = {tab} | ({t for t, g in s.signs.items() if len(gq & g) >= 0.95 * len(gq)} if len(gq) >= 60 else set())
        nothing = [], {}, [0.0, 0.0, 0.0, 0.0, np.log1p(nk), np.log1p(nr), 0.0, 0.0]
        for r, S in enumerate(rows):
            I, V = [], []
            for g in chains(S):
                v = s.rare(g) * WEIGHT[len(g)]
                full += v
                h = s.where.get(g)
                if h is not None and (len(g) > 1 or len(h) < 400):
                    I.append(h)
                    V.append(np.full(len(h), v))
            if I:
                u, inv = np.unique(np.concatenate(I), return_inverse=True)
                v = np.bincount(inv, np.concatenate(V))
                k = ~np.isin(s.tab[u], list(ban))
                A.append((np.full(k.sum(), r), u[k], v[k]))
        if not sum(len(x[0]) for x in A):
            return nothing
        r, l, v = (np.concatenate(x) for x in zip(*A))
        m = s.at[l + 1] - s.at[l]  # a line may have several names
        j = np.repeat(s.at[l] - np.r_[0, np.cumsum(m)[:-1]], m) + np.arange(m.sum())
        r, v = np.repeat(r, m), np.repeat(v, m)
        w, o = s.w[j], s.no[j] - r
        k = ~np.isin(w, [s.num[x] for x in without if x in s.num])
        r, v, w, o = r[k], v[k], w[k], o[k]
        if not len(r):
            return nothing
        R, V, W, D = (np.concatenate(x) for x in zip(*[(r, v * f, w, o + e) for e, f in ((0, 1.0), (-1, 0.7), (1, 0.7))]))
        D = D + 10000
        z = np.lexsort((-V, R, D, W))
        R, V, W, D = R[z], V[z], W[z], D[z]
        f = np.r_[True, (R[1:] != R[:-1]) | (D[1:] != D[:-1]) | (W[1:] != W[:-1])]  # one row counts once
        u, i = np.unique(W[f] * 100000 + D[f], return_inverse=True)
        T, C = np.bincount(i, V[f]), np.bincount(i)
        z = np.lexsort((-T, u // 100000))
        g = u[z] // 100000
        f = z[np.r_[True, g[1:] != g[:-1]]]
        f = f[np.argsort(-T[f], kind="stable")]
        out = [(float(T[x]), s.names[u[x] // 100000], int(u[x] % 100000 - 10000)) for x in f[:50]]
        a, b, o0, pos = out[0][0], out[1][0] if len(out) > 1 else 0, out[0][2], {}
        k = w == s.num[out[0][1]]
        rr, vv, oo = r[k], v[k], o[k]
        for q in range(len(rows)):
            y = (rr == q) & (abs(oo - o0) <= 3)
            pos[q] = int(oo[y][np.argmax(vv[y] * 0.8 ** abs(oo[y] - o0))] + q) if y.any() else o0 + q
        c = C[f[0]]
        return out, pos, [np.log1p(a), np.log1p(a - b), a / (full + 1e-9), (a - b) / (a + 1), np.log1p(nk), np.log1p(nr), np.log1p(c), c / nr]

    def ebl_measure(s, rows, tab):
        """The measure of Simonjetz and others 2024: share of common chains of 1 to 3 signs, weighted by rarity and length squared; the order of lines is not used."""
        v = {x: s.rare(x) * len(x) ** 2 for x in set().union(*map(chains, rows))}
        best = min((-sum(v[x] for x in v.keys() & set().union(*(s.signs[t] for t in T if t != tab))), w) for w, T in s.on.items())
        return best[1]


def pieces(B, src, split, whole, seed=5):
    out = []
    for i, r in enumerate(B.R):
        if r["src"] != src or not any(r["lab"]) or B.half[r["tab"]] != split:
            continue
        S, names = [l[0].tolist() for l in r["L"]], r["lab"]
        if not whole:
            g = np.random.default_rng([seed, sha(r["id"]) >> 224])
            C = [a for a in range(max(1, len(S) - 4)) if any(names[a : a + 5])]
            for _ in range(20):
                a = C[g.integers(len(C))]
                c = int(g.integers(0, max(1, max(len(x) for x in S[a : a + 5]) - 4)))
                T = [x[c : c + 5] for x in S[a : a + 5]]
                if sum(y >= 0 for x in T for y in x) >= 8:
                    S, names = T, names[a : a + 5]
                    break
            else:
                continue
        if sum(y >= 0 for x in S for y in x) >= 5:
            out.append(dict(i=i, tab=r["tab"], rows=S, names=names, works={w for x in names for w, _ in x}, grp=(r["grp"] or ("eBL",))[0]))
    return out


def solve(X, Q, rivals):
    for q in Q:
        q["out"], pos, q["f"] = X.ask(q["rows"], q["tab"])
        q["known"] = any(X.on[w] - {q["tab"]} for w in q["works"])  # the text is on another tablet
        q["covered"] = any(X.line_on[x] - {q["tab"]} for b in q["names"] for x in b)  # so is one of these lines
        q["removed"] = X.ask(q["rows"], q["tab"], q["works"])[2]
        q["right"] = bool(q["out"]) and q["out"][0][1] in q["works"]
        if rivals:
            q["ebl"] = X.ebl_measure(q["rows"], q["tab"]) in q["works"]
            signs = [x for r in q["rows"] for x in r if x >= 0]
            np.random.default_rng(q["i"]).shuffle(signs)
            it = iter(signs)
            o = X.ask([[next(it) if x >= 0 else x for x in r] for r in q["rows"]], q["tab"])[0]
            q["shuffled"] = bool(o) and o[0][1] in q["works"]
            e = [abs(pos[r] - n) for r, x in enumerate(q["names"]) for w, n in x if q["right"] and w == q["out"][0][1]]
            q["error"] = float(np.median(e)) if e and q["known"] else None
    return Q


def tune(B, X):
    """Learns from whole tablets and small pieces; the same queries with their text removed are examples of "unknown". Royal inscriptions are left out."""
    Q = [q for src in (0, 1) for whole in (True, False) for q in solve(X[src], pieces(B, src, "tune", whole), False) if not q["grp"].startswith("Royal")]
    F, y = np.array([q["f"] for q in Q] + [q["removed"] for q in Q]), np.array([q["right"] for q in Q] + [False] * len(Q))
    t = np.array([q["tab"] for q in Q] * 2)
    part = np.random.default_rng(1).integers(0, 5, t.max() + 1)[t]
    h = dict(max_iter=120, learning_rate=0.05, max_leaf_nodes=7, min_samples_leaf=25, l2_regularization=1.0, monotonic_cst=[1, 1, 1, 1, 0, 0, 1, 1], random_state=0)
    o = np.zeros(len(y))
    for z in range(5):
        o[part == z] = Trees(**h).fit(F[part != z], y[part != z]).predict_proba(F[part == z])[:, 1]
    M = Trees(**h).fit(F, y), IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(o, y)
    pickle.dump(M, open(WORK / "identify-model.pkl", "wb"))
    print(len(Q), "queries to learn from")


def check(B, X):
    m, stated = pickle.load(open(WORK / "identify-model.pkl", "rb"))
    rows, sure = [], lambda f: int(stated.predict(m.predict_proba([f])[:, 1])[0] >= SURE)
    for src in (0, 1):
        for q in solve(X[src], pieces(B, src, "check", False), True):
            c = "eBL" if src == 0 else next((n for k, n in (("Literary", "CDLI literary"), ("Lexical", "CDLI lexical")) if q["grp"].startswith(k)), "CDLI royal")
            a, e, r = sure(q["f"]), q["error"], int(q["right"])
            place = ("", "") if e is None else (f"{e:g}", int(e <= 2))
            yes = [int(q[k]) for k in ("covered", "known", "right", "ebl", "shuffled")]
            rows.append([q["tab"], c, *yes, *place, a, r if a else "", sure(q["removed"])])
    rg = np.random.default_rng(3)
    u = np.unique([r[0] for r in rows])
    code = dict(zip(u, rg.permutation(len(u)) + 1))
    head = "group collection line_on_another_tablet text_known program ebl_measure shuffled_signs line_error line_within_2 says_known right_when_known false_when_text_removed"
    with open(RESULTS / "I1.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head.split())
        w.writerows([code[rows[i][0]], *rows[i][1:]] for i in rg.permutation(len(rows)))
    for c in ("CDLI literary", "eBL"):
        z = [r for r in rows if r[1] == c and r[2]]
        print(c, len(z), "pieces with a line on another tablet; right", np.mean([r[4] for r in z]).round(3), "eBL measure", np.mean([r[5] for r in z]).round(3))


if __name__ == "__main__":
    if sys.argv[1:] not in (["tune"], ["check"]):
        sys.exit(__doc__)
    t0 = time.time()
    B = Base()
    (tune if sys.argv[1] == "tune" else check)(B, [Texts(B, 0), Texts(B, 1)])
    print(round(time.time() - t0), "s")
