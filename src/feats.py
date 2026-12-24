"""T7 features: the same composition, but a DIFFERENT part of it survives. Same code for dev and test; labels never enter a feature.

A restored sequence (1-3 signs, at least one of them in [ ]) counts for a pair (q, c) only if it survives in at least two fragments OTHER than q and c.
With df = number of fragments where the sequence survives:
  survives in both: a plain match (KK, evidence for a copy); restored in one, survives in the other: needs df >= 3 (KR); restored in both: df >= 2 (RR).
Sequences that go through a third fragment (neighbours, query expansion) need df >= 4: two witnesses then remain without the query and the candidate.

Usage: feats.py <dev|test>  ->  work/feat-<half>.pkl"""

import collections, json, pickle, sys, time
import numpy as np, scipy.sparse as sp
from common import WORK
import retrieve as R, signals as B, strict
from grams import bigrams
from lines import Corpus
from meta import Meta

TOP = 300


def labels(split):
    """Answers for one half. In test, pairs that touch work/test-exclude.json are not answers (the fragment leaves the candidate list)."""
    A = json.load(open(WORK / "labels.json"))
    ex = set(json.load(open(WORK / "test-exclude.json"))) if split == "test" else set()
    t, bad, dup, wide = (collections.defaultdict(d) for d in (set, set, set, str))
    for p in A:
        if p["split"] != split:
            continue
        for a, b in ((p["a"], p["b"]), (p["b"], p["a"])):
            if p["kind"] == "join":
                if not p["doubt"] and p["shared_text"] in ("own", "part") and not {a, b} & ex:
                    t[a].add(b)
                    wide[a] = p["wide"]
                else:
                    bad[a].add(b)
            elif not p["doubt"]:
                dup[a].add(b)
    return dict(sorted(t.items())), bad, dup, wide


def terms(P, ids, kept_lines, grams):
    """Counts of surviving (K) and restored-only (R) sign sequences per fragment; vocabulary = sequences that survive in at least two fragments."""
    KG = [collections.Counter(grams(kept_lines(P, i), (1, 2, 3))) for i in ids]
    df = collections.Counter(t for x in KG for t in x)
    voc = {t: k for k, t in enumerate(t for t, n in df.items() if n > 1)}
    out = []
    RG = []
    for i in ids:
        ex = collections.Counter()
        for x in P[i]:
            ch, st = [], []
            for r, s, z, *_ in [*x.get("toks", ()), ("...", (), 0)]:
                if r == "..." or z == 3:
                    for n in (1, 2, 3):
                        for a in range(len(ch) - n + 1):
                            if any(st[a : a + n]) and "X" not in ch[a : a + n]:
                                ex[" ".join(ch[a : a + n])] += 1
                    ch, st = [], []
                    continue
                ch += list(s or ())
                st += [z == 2] * len(s or ())
        RG.append(ex)
    d = np.array([df[t] for t in voc])
    w = np.log(len(ids) / d)
    for G, skip in ((KG, None), (RG, KG)):
        r, c, v = [], [], []
        for k, x in enumerate(G):
            for t, n in x.items():
                j = voc.get(t)
                if j is not None and not (skip and t in skip[k]):
                    r.append(k)
                    c.append(j)
                    v.append((1 + np.log(n)) * w[j])
        out.append(sp.csr_matrix((np.array(v, "f4"), (r, c)), (len(ids), len(voc))))
    return *out, d


mask = lambda M, ok: (lambda X: (X.eliminate_zeros(), X)[1])((M @ sp.diags(ok.astype("f4"))).tocsr())
nrm = lambda M: np.sqrt(np.asarray(M.multiply(M).sum(1)).ravel()) + 1e-6
dense = lambda A, B: np.asarray((A @ B.T).todense(), "f4")


class Comp:
    def __init__(s, K, R, d):
        s.K, s.R, s.d = K, R, d
        s.R2, s.R3, s.R4 = (mask(R, d >= n) for n in (2, 3, 4))
        s.nF = nrm(K + s.R3)
        s.S4 = sp.diags(1 / nrm(K + s.R4)).astype("f4") @ (K + s.R4)
        s.B = K.copy()
        s.B.data[:] = 1

    def parts(s, q):
        return dense(s.K[q], s.K), dense(s.K[q], s.R3) + dense(s.R3[q], s.K), dense(s.R2[q], s.R2)


def third(Z, q, n, H=6, tau=3.0):
    """Neighbourhood through third manuscripts w: line q and line c lie on nearby lines of the same side of w. Surviving signs only; no shift is chosen.
    Columns per fragment: nearby (sum of roots, max, number of w), same line of w without overlap (same three), overlap on one line of w (same three)."""
    C = Z.C
    e = Z.E
    a = Z.byown[Z.own0[q] : Z.own0[q + 1]]
    a = a[C.own[e["c"][a]] != q]
    o = np.zeros((9, n), "f4")
    if not len(a):
        return o.T
    L, V = [], []
    w0 = e["c"][a]
    v = e["v"][a]
    s0, s1 = e["s"][a, 2], e["s"][a, 3]
    for d in range(-H, H + 1):
        l = w0 + d
        ok = (l >= 0) & (l < C.n)
        ok[ok] &= C.uid[l[ok]] == C.uid[w0[ok]]
        i = np.where(ok)[0]
        b0, b1 = Z.cat[l[i]], Z.cat[l[i] + 1]
        m = b1 - b0
        if not m.sum():
            continue
        i = np.repeat(i, m)
        j = Z.byc[np.repeat(b0 - np.r_[0, np.cumsum(m)[:-1]], m) + np.arange(m.sum())]
        x = C.own[e["a"][j]]
        k = x != q
        i, j, x = i[k], j[k], x[k]
        u = np.minimum(v[i], e["v"][j]) * np.exp(-abs(d) / tau)
        if d:
            t = np.zeros(len(i), int)
        else:
            ov = np.minimum(s1[i], e["s"][j, 3]) - np.maximum(s0[i], e["s"][j, 2])
            t = np.where(ov <= 1, 1, 2)
        L.append(np.stack([t, C.own[w0[i]], x]).astype("i8"))
        V.append(u)
    if not L:
        return o.T
    L, V = np.concatenate(L, 1), np.concatenate(V)
    key = (L[0] * n + L[1]) * n + L[2]
    s = np.lexsort((-V, key))
    key, V = key[s], V[s]
    f = np.r_[True, key[1:] != key[:-1]] if len(key) else np.zeros(0, bool)
    key, V = key[f], V[f]
    t, x = key // n // n, key % n
    for z in range(3):
        m = t == z
        o[3 * z] = np.bincount(x[m], np.sqrt(V[m]), n)
        np.maximum.at(o[3 * z + 1], x[m], V[m])
        o[3 * z + 2] = np.bincount(x[m], minlength=n)
    return o.T


class Placed:
    pass


def placer():
    """The corpus with its line matches, indexed by query fragment and by line of the third manuscript."""
    z = Placed()
    z.P = pickle.load(open(WORK / "parse.pkl", "rb"))
    z.C = C = Corpus(z.P)
    _, z.E = pickle.load(open(WORK / "blocks.pkl", "rb"))
    e = z.E
    z.byown = np.argsort(C.own[e["a"]], kind="stable")
    z.own0 = np.searchsorted(C.own[e["a"]][z.byown], np.arange(len(C.ids) + 1))
    z.byc = np.argsort(e["c"], kind="stable")
    z.cat = np.searchsorted(e["c"][z.byc], np.arange(C.n + 1))
    return z


META = [0, 2, 3, 4, 8, 9]
HAB = [10, 11, 12, 13, 14, 15]  # columns of Meta that do not use the description field


def build(split):
    """dict(Q, rows=[dict(c, F={block: matrix}, y, dup, in0)], wide, ids)"""
    t0 = time.time()
    Q, bad, dup, wide = labels(split)
    ids = R.IDS
    n = len(ids)
    IX = R.IX
    q = list(Q)
    qi = np.array([IX[x] for x in q])
    say = lambda *a: print(*a, round(time.time() - t0), "s", flush=True)
    Z = placer()
    P = Z.P
    assert Z.C.ids == ids
    sc, n1, ll1, KM = B.kept_scores(qi, P)
    K, Rr, d = terms(P, ids, B.kept_lines, R.grams)
    W = Comp(K, Rr, d)
    say("queries", len(q), "sequences", len(d))
    st = strict.scores(W, qi, strict.taint(P, ids, qi))
    KK, KR, RR = W.parts(qi)
    nq = W.nF[qi][:, None]
    new = dict(comp=(KK + KR + RR) / nq / W.nF, comp_big=(KK + KR + RR) / nq / np.sqrt(W.nF), other=(KR + RR) / nq / np.sqrt(W.nF))
    S4 = W.S4
    X = dense(S4[qi], S4)
    X[np.arange(len(q)), qi] = 0
    via = np.zeros_like(X)
    for r in range(len(q)):
        nb = np.argpartition(-X[r], 10)[:10]
        w = X[r, nb] ** 2
        w = w / (w.sum() + 1e-6)
        via[r] = np.asarray((sp.csr_matrix(w) @ S4[nb] @ S4.T).todense()).ravel()
        via[r, nb] -= w  # a candidate does not vouch for itself
    new["comp_via"] = via
    T3 = np.stack([third(Z, k, n) for k in qi])
    new["third"] = T3[:, :, 0] + T3[:, :, 3]
    for m in (*sc.values(), *new.values()):
        m[np.arange(len(q)), qi] = -9
    say("signals")
    names, nn = list(sc), list(new)
    rows = []
    want = collections.defaultdict(list)
    G, sz, wg = bigrams(P, ids)
    M = Meta(R.F, P)
    say("catalogue")
    E_, C = Z.E, Z.C
    for r, (x, t) in enumerate(Q.items()):
        k = qi[r]
        no = [IX[y] for y in bad[x] - t] + [k]
        rk = {**B.ranks_all(sc, names, r, no), **B.ranks_all(new, nn, r, no)}
        du = np.array(sorted(IX[y] for y in dup[x]), int)
        al = [np.where(rk[z] <= TOP)[0] for z in names]
        c0 = np.unique(np.concatenate(al + [du]))
        c0 = c0[~np.isin(c0, no)]
        live = [np.where((rk[z] <= TOP) & (new[z][r] > 0))[0] for z in nn]
        c = np.unique(np.concatenate([c0] + live))
        c = c[~np.isin(c, no)]
        tot = KK[r, c] + KR[r, c] + RR[r, c] + 1
        nc, a = W.nF[c], W.nF[k]
        bl = {z: np.array([np.log(rk[z][c]), new[z][r][c], new[z][r][c] / (np.sort(new[z][r])[-20] + 1e-6)], float).T for z in nn}
        kk = np.asarray(G[c].multiply(wg).multiply(G[k]).sum(1)).ravel()
        mn = np.minimum(sz[1][c], sz[1][k])
        e = Z.byown[Z.own0[k] : Z.own0[k + 1]]
        di = np.bincount(C.own[E_["c"][e]], E_["v"][e], n)[c]
        F = dict(
            base=np.array(B.block(names, sc, r, c, rk) + B.meta_block(c, k, n1, ll1), float).T,
            comp=np.hstack([bl["comp"], bl["comp_big"], bl["comp_via"]]),
            other=np.c_[bl["other"], KR[r, c] / np.sqrt(a * nc), RR[r, c] / np.sqrt(a * nc)],
            share=np.c_[KK[r, c] / tot, KR[r, c] / tot],
            third=np.c_[bl["third"], T3[r, c][:, :6]],
            over=np.c_[T3[r, c][:, 6:], (T3[r, c, 0] + T3[r, c, 3]) / (T3[r, c, 0] + T3[r, c, 3] + T3[r, c, 6] + 1)],
            copy=np.c_[kk, kk / (mn + 20), np.log1p(np.minimum(sz[0][c], sz[0][k])), np.log1p(np.maximum(sz[0][c], sz[0][k])), di],
        )
        m = M.features(x, c)
        F["meta"] = m[:, META]
        F["hab"] = m[:, HAB]
        F["strict"] = strict.feats(st, W, r, c)
        rows.append(dict(c=c, F=F, y=np.isin(c, [IX[y] for y in t]), dup=np.isin(c, du), in0=np.isin(c, c0)))
        for y in c:
            want[int(y)].append(r)
    say(
        "pair features; candidates per query",
        round(np.mean([len(r["c"]) for r in rows])),
        "| share of queries with the partner among them",
        round(np.mean([r["y"].any() for r in rows]), 3),
    )
    # reciprocity and shared neighbours: the rank of the query in the candidate's own list
    KM1 = R.l2(KM)
    Cn = np.array(sorted(want))
    rec = {}
    KT, S4T = KM1.T.tocsr(), S4.T.tocsr()

    def nb30(M, MT, sel):
        o = np.zeros((len(sel), 30), int)
        for s in range(0, len(sel), 400):
            X = np.asarray((M[sel[s : s + 400]] @ MT).todense(), "f4")
            X[np.arange(len(X)), sel[s : s + 400]] = -1
            p = np.argpartition(-X, 30, 1)[:, :30]
            o[s : s + 400] = np.take_along_axis(p, np.argsort(-np.take_along_axis(X, p, 1), 1), 1)
        return o

    for s in range(0, len(Cn), 400):
        ch = Cn[s : s + 400]
        j = np.arange(len(ch))
        A = [np.asarray((KM1[ch] @ KT).todense(), "f4"), np.asarray((R.expand(KM1, ch) @ KT).todense(), "f4"), dense(R.wd1[ch], R.wd1)]
        a, b, c = W.parts(ch)
        A.append((a + b + c) / W.nF / W.nF[ch][:, None])
        A.append(np.asarray((R.expand(S4, ch) @ S4T).todense(), "f4"))
        for X in A:
            X[j, ch] = -1
        hub = [-np.partition(-A[z], 10, 1)[:, :10].mean(1) for z in (0, 3)]
        so = [np.sort(X) for X in A]
        for z, y in enumerate(ch):
            rs = want[int(y)]
            o = []
            for h, X in enumerate(A):
                v = X[z, qi[rs]] if h != 3 else new["comp"][rs, y]
                o.append(-np.log(np.maximum(1, X.shape[1] - np.searchsorted(so[h][z], v - 1e-7, "right") + 1)))
            rec[int(y)] = dict(zip(rs, np.array(o).T)), hub[0][z], hub[1][z]
    say("reciprocity")
    al = np.arange(n)
    NK, N4 = nb30(KM1, KT, al), nb30(S4, S4T, al)
    one = lambda N: sp.csr_matrix((np.ones(n * 30, "f4"), (np.repeat(al, 30), N.ravel())), (n, n))
    AK, A4 = one(NK), one(N4)
    for r, w in enumerate(rows):
        c = w["c"]
        Y = np.array([rec[int(y)][0][r] for y in c])
        h = np.array([rec[int(y)][1:] for y in c])
        w["F"]["rec"] = np.c_[Y[:, :3], -h[:, 0]]
        w["F"]["rec2"] = np.c_[Y[:, 3:], -h[:, 1]]
        for nm, A, N in (("nbk", AK, NK), ("nb", A4, N4)):
            i = np.asarray((A[c] @ A[qi[r]].T).todense()).ravel()
            w["F"][nm] = np.c_[
                i / (60 - i), np.asarray(A[N[qi[r], :10]][:, c].sum(0)).ravel(), np.asarray(A[c][:, qi[r]].todense()).ravel()
            ]
    say("neighbours")
    return dict(Q=Q, rows=rows, wide=[wide[x] for x in q], ids=ids)


if __name__ == "__main__":
    D = build(sys.argv[1])
    pickle.dump(D, open(WORK / f"feat-{sys.argv[1]}.pkl", "wb"), 4)
