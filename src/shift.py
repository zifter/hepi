"""T6: how often is the line shift between two pieces of a real join found, through the composition and by the older direct comparison?

Usage: shift.py train   cuts tablets by computer and learns to choose the shift      -> work/shift.pkl (after blocks.py)
       shift.py test    real joins of the tuning half                                -> work/results/T6.csv (after labels.py)

The answer is taken from the full text with the signs that editors restored: at least three lines on one shift, and the second best shift clearly worse.
The methods see surviving signs only."""

import collections, csv, json, pickle, sys, time
import numpy as np, scipy.sparse as sp
from sklearn.ensemble import HistGradientBoostingClassifier as H
from blocks import align_blocks
from common import RESULTS, WORK
from lines import Corpus, sw
from place import NAMES, Placer, candidates

FORM = ("overlap", "lines_x", "lines_y", "abs_shift")  # the shape of the computer's cuts, not the text: hidden from the model
USE = [k for k, n in enumerate(NAMES) if n not in FORM]
DIRECT = 20.0  # surviving text that matches this well decides the shift by itself: one long line or two in a row


# ---------- cuts with a known answer ----------
def sizes(C):
    """Sizes of both pieces of the real joins of the tuning half."""
    out = []
    for q in json.load(open(WORK / "pairs.json"))["pairs"]:
        if q["split"] == "dev" and q["kind"] == "join":
            z = []
            for i in (q["a"], q["b"]):
                r = np.arange(C.start[C.ix[i]], C.start[C.ix[i] + 1])
                r = r[C.uid[r] == np.bincount(C.uid[r] - C.uid[r].min()).argmax() + C.uid[r].min()]
                z.append((len(r), max(2, int(round(C.nk[r].mean())))))
            out.append(tuple(z))
    return out


def cuts(P, C, size, n, seed=1):
    """Two parts of one side of a tablet: side by side, one below the other, or corner to corner. Held-out tablets are not used."""
    rg = np.random.default_rng(seed)
    held = {x for p in json.load(open(WORK / "pairs.json"))["pairs"] if p["split"] == "test" for x in (p["a"], p["b"])}
    ok = [i for i in C.ids if i not in held and C.nk[C.start[C.ix[i]] : C.start[C.ix[i] + 1]].sum() >= 80]
    out, info = {}, []
    for i in [ok[z] for z in rg.permutation(len(ok))]:
        if len(info) >= n:
            break
        by = collections.defaultdict(list)
        for x in P[i]:
            if "toks" in x:
                by[x["surf"], x["col"]].append(x)
        L = max(by.values(), key=len)
        N, W = len(L), int(np.percentile([len(x["toks"]) for x in L], 80))
        if N < 8 or W < 6:
            continue
        (ha, wa), (hb, wb) = size[rg.integers(len(size))]
        ha, hb = min(ha, N - 1), min(hb, N - 1)
        how = rg.choice(["beside", "below", "corner"])
        wa, wb = min(wa, W - 2), min(wb, W - 2)
        if how == "beside":
            ha, hb = max(ha, 3), max(hb, 3)
            ra = rg.integers(0, N - ha + 1)
            lo, hi = max(0, ra - hb + 2), min(N - hb, ra + ha - 2)
            if hi < lo or wa + wb > W:
                wa, wb = [max(2, int(v * W / (wa + wb))) for v in (wa, wb)]
            if hi < lo:
                continue
            rb = rg.integers(lo, hi + 1)
            free = max(0, W - wa - wb)
            c = rg.integers(0, free + 1)
            g = rg.integers(0, free - c + 1)
            A, B = (c, c + wa), (c + wa + g, c + wa + g + wb)
        else:
            if ha + hb > N:
                ha, hb = max(2, N * ha // (ha + hb) - 1), max(2, N * hb // (ha + hb) - 1)
            free = N - ha - hb
            g = rg.integers(0, min(free, 12) + 1)
            ra = rg.integers(0, free - g + 1)
            rb = ra + ha + g
            ca, cb = rg.integers(0, W - wa + 1), rg.integers(0, W - wb + 1)
            if how == "corner":
                ca, cb = 0, W - wb
            A, B = (ca, ca + wa), (cb, cb + wb)
        if rg.random() < 0.5:
            ra, rb, ha, hb, A, B = rb, ra, hb, ha, B, A

        def cut(r, h, w):
            o, e = [], rg.integers(-1, 2, (h, 2))  # a ragged edge
            for z in range(h):
                x = L[r + z]
                a, b = w[0] + e[z, 0] * (w[0] > 0), w[1] + e[z, 1] * (w[1] < W)
                t = [(q[0], q[1], q[2] if a <= p < b or q[2] == 9 else 2, *q[3:]) for p, q in enumerate(x["toks"])]
                o.append(dict(x, toks=t, surf="", col=0, prime=True, lb=bool(t) and t[0][2] >= 2, rb=bool(t) and t[-1][2] >= 2))
            return o

        k = f"s{len(info):04d}"
        out[k + "a"], out[k + "b"] = cut(ra, ha, A), cut(rb, hb, B)
        info.append((i, k + "a", k + "b", int(rb - ra)))
    return out, info


def train(Z, n=4000):
    parts, info = cuts(Z.P, Z.C, sizes(Z.C), n)
    D, X, y = Z.new(parts), [], []
    for source, a, b, d in info:
        ban = Z.ban(source)
        t = candidates(Z, D[a], Z.far(D[a], ban), D[b], ban)
        if t:
            X.append(t[1][:, USE])
            y.append(t[0][:, 2] == d)
    X, y = np.concatenate(X), np.concatenate(y)
    h = dict(max_iter=200, learning_rate=0.05, max_leaf_nodes=12, min_samples_leaf=40, l2_regularization=5)
    pickle.dump([H(random_state=s, **h).fit(X, y) for s in range(2)], open(WORK / "shift.pkl", "wb"))
    print(len(info), "cuts,", len(y), "possible shifts")


# ---------- the two methods and the answer ----------
def direct(Z, x, y):
    """Surviving lines of the two pieces against each other: (score, best shift)."""
    X, Y = x["Q"], y["Q"]
    p, q = (np.arange(Q.start[z["k"]], Q.start[z["k"] + 1]) for Q, z in ((X, x), (Y, y)))
    p, q = p[X.nk[p] > 1], q[Y.nk[q] > 1]
    if not len(p) or not len(q):
        return 0.0, None
    a, b = (v.ravel() for v in np.meshgrid(p, q, indexing="ij"))
    sc, o = sw(X, a, Y, b, Z.I.idf)
    k = (sc >= 9) & (o[:, 4] >= 2)
    if not k.any():
        return 0.0, None
    B, _ = align_blocks(X.uid[a[k]], X.row[a[k]], Y.uid[b[k]], Y.row[b[k]], sc[k].astype(float), 0.0)
    n = int(B["T"].argmax())
    return float(B["T"][n]), (int(B["ua"][n] % 100), int(B["uc"][n] % 100), int(B["d"][n]))


def through_text(Z, models, x, y, ban):
    T, k = direct(Z, x, y)
    if T >= DIRECT:
        return k
    t = candidates(Z, x, Z.far(x, ban), y, ban)
    if t is None:
        return None
    return tuple(int(v) for v in t[0][np.mean([m.predict_proba(t[1][:, USE])[:, 1] for m in models], 0).argmax()])


class Older:
    """The first method: lines share surviving words, directly or through the words that stand beside them in other tablets."""

    def __init__(s, P, near=40):
        s.near, s.ids = near, sorted(P)
        s.ix, own, blk, voc, R = {i: k for k, i in enumerate(s.ids)}, [], [], {}, ([], [])
        s.start = [0]
        for k, i in enumerate(s.ids):
            b, prev = -1, None
            for x in P[i]:
                if "toks" not in x:
                    continue
                key = x["surf"], x["col"]
                b += key != prev
                prev, words, last = key, set(), None
                for r, sg, st, *_ in x["toks"]:
                    if r == "...":
                        last = None
                        continue
                    for g in sg or ():
                        if st >= 2 or g == "X":
                            last = None
                            continue
                        words |= {g, last + " " + g} if last else {g}
                        last = g
                R[0].extend([len(own)] * len(words))
                R[1].extend(voc.setdefault(g, len(voc)) for g in words)
                own.append(k)
                blk.append(b)
            s.start.append(len(own))
        s.own, s.blk, n = np.array(own), np.array(blk), len(own)
        M = sp.csr_matrix((np.ones(len(R[0]), "f4"), R), (n, len(voc)))
        df = np.asarray(M.sum(0)).ravel()
        idf = np.log(n / np.maximum(df, 1)).astype("f4")
        idf[df < 2] = 0
        idf[df > 0.03 * n] *= 0.5
        s.K = (M @ sp.diags(idf)).tocsr()
        s.KT = s.K.T.tocsr()
        s.norm = 1 / (np.sqrt(np.asarray(s.K.multiply(s.K).sum(1)).ravel()) + 3.0)

    def __call__(s, a, b):
        c = s.ix[b]
        I, J = (np.arange(s.start[k], s.start[k + 1]) for k in (s.ix[a], c))
        w = np.asarray((s.K[I] @ s.KT).todense()) * s.norm[I][:, None] * s.norm[None]
        same = w[:, J].copy()
        w[:, I] = 0
        nb = np.argpartition(-w, s.near, 1)[:, : s.near]
        v = np.take_along_axis(w, nb, 1)
        v = np.where(v > 0.22, v, 0) ** 2
        all_ = v.sum(1) > 0
        r = np.repeat(np.arange(len(I)), s.near)
        k = v.ravel() > 0
        E = (sp.csr_matrix((v.ravel()[k], (r[k], nb.ravel()[k])), (len(I), len(s.own))) @ s.K).tocsr()  # the line written on
        ne = 1 / (np.sqrt(np.asarray(E.multiply(E).sum(1)).ravel()) + 1.5 * all_ + 1e6 * ~all_)
        on = np.asarray((E @ s.K[J].T).todense())
        r, l = np.where((s.own[nb] == c) & (v > 0))  # what the partner itself wrote does not count
        if len(r):
            np.subtract.at(on, r, np.asarray((s.K[nb[r, l]] @ s.K[J].T).todense()) * v[r, l][:, None])
        on = np.maximum(on, 0) * ne[:, None] * s.norm[J][None]
        m = np.where(same > 0.15, same, 0) + np.where(on > 0.12, on, 0)
        best, out = 0, None
        for u in np.unique(s.blk[I]):
            for z in np.unique(s.blk[J]):
                x = m[np.ix_(s.blk[I] == u, s.blk[J] == z)]
                if x.any():
                    d = np.subtract.outer(np.arange(x.shape[0]), np.arange(x.shape[1])) + x.shape[1] - 1
                    t = np.bincount(d.ravel(), x.ravel())
                    if t.max() > best:
                        best, out = t.max(), (int(u), int(z), int(t.argmax()) - x.shape[1] + 1)
        return out


def answer(Z, a, b):
    """The shift by the full text, restored signs included, or None if it is not clear."""
    full = lambda ls: [dict(x, toks=[(t[0], t[1], 0 if t[2] in (2, 3) and t[0] != "..." else t[2], *t[3:]) for t in x["toks"]]) if "toks" in x else x for x in ls]
    A, B = (Corpus({i: full(Z.P[i])}, Z.C.voc) for i in (a, b))
    p, q = (v.ravel() for v in np.meshgrid(np.arange(A.n), np.arange(B.n), indexing="ij"))
    if not len(p):
        return None
    idf = [np.r_[f, np.full(max(0, len(v) - len(f)), 8, "f4")].astype("f4") for f, v in zip(Z.I.idf, Z.C.voc)]
    sc, o = sw(A, p, B, q, idf)
    k = (sc >= 9) & (o[:, 4] >= 2)
    r, m = collections.Counter(), collections.Counter()
    for i, j, v in zip(p[k], q[k], sc[k] - 5):
        z = int(A.blk[i]), int(B.blk[j]), int(A.row[i] - B.row[j])
        r[z] += v
        m[z] += 1
    t = r.most_common(2)
    return t[0][0] if t and m[t[0][0]] >= 3 and (len(t) == 1 or t[1][1] / t[0][1] <= 0.7) else None


def test(Z):
    models, old, rows = pickle.load(open(WORK / "shift.pkl", "rb")), Older(Z.P), []
    # only pairs with enough text of their own, not a passage that many tablets share
    L = [o for o in json.load(open(WORK / "labels.json")) if o["split"] == "dev" and o["kind"] == "join" and not o["doubt"] and o["shared_text"] in ("own", "part")]
    D = Z.new({i: Z.P[i] for o in L for i in (o["a"], o["b"])}, True)
    for o in L:
        a, b = o["a"], o["b"]
        true = answer(Z, a, b)
        if true:
            rows.append((o["wide"], int(through_text(Z, models, D[a], D[b], Z.ban(a, b)) == true), int(old(a, b) == true)))
    rg = np.random.default_rng(3)
    u, code = np.unique([r[0] for r in rows], return_inverse=True)
    new = rg.permutation(len(u)) + 1
    with open(RESULTS / "T6.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "new_method_right", "older_method_right"])
        w.writerows((new[code[i]], *rows[i][1:]) for i in rg.permutation(len(rows)))
    print(len(L), "joins,", len(rows), "with a clear answer; right: through the text", sum(r[1] for r in rows), "older", sum(r[2] for r in rows))


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1:] not in (["train"], ["test"]):
        sys.exit(__doc__)
    (train if sys.argv[1] == "train" else test)(Placer())
    print(round(time.time() - t0), "s")
