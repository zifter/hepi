"""T6: where do two pieces lie relative to each other? Found through other manuscripts of the same text, on surviving signs only.

A shift d means: line k of piece y stands on line k + d of piece x. The two pieces themselves and everything known to belong to their tablets are never
used as a manuscript in between."""

import collections, json, pickle, re
import numpy as np
from blocks import align_blocks
from common import WORK, load
from edges import Index
from lines import Corpus

JOIN = re.compile(r"(?:\+/\(\+\)|\(\+\)|\+|joins?)\s*((?:[A-Z][A-Za-z\-]*|\d{4},\d{4})\.\d+(?:\.[A-Za-z0-9\-]+)?)")
NAMES = """sum sum2 max texts sum_1 sum2_1 max_1 texts_1 gap both_max next next_1 share share2 share_1 to_best to_best_1 to_best2 place total candidates
overlap lines_x lines_y abs_shift rel_x rel_y sign_gap column_spread""".split()


def kin():
    """{fragment: all pieces of its tablet}, by any note, even an uncertain one. Only a ban, never a signal."""
    F, P, par = load(), json.load(open(WORK / "pairs.json")), {}
    low = {i.lower(): i for i in F}
    copies = {frozenset((p["a"], p["b"])) for p in P["pairs"] if p["kind"] == "dupl"}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for a, b in P["all_known"]:
        if frozenset((a, b)) not in copies:
            par[find(a)] = find(b)
    for i, f in F.items():
        for m in JOIN.finditer(f["notes"]["text"]):
            o = low.get(m[1].lower())
            if o:
                par[find(i)] = find(o)
    G = collections.defaultdict(set)
    for x in list(par):
        G[find(x)].add(x)
    return {x: G[find(x)] for x in par}


class Placer:
    """Matches of every side of every fragment with every other (blocks.py), and the same for new pieces."""

    def __init__(s, least=9.5):
        s.P, s.least = pickle.load(open(WORK / "parse.pkl", "rb")), least
        s.C = Corpus(s.P)
        s.I, s.kin = Index(s.C), kin()
        s.B, _ = pickle.load(open(WORK / "blocks.pkl", "rb"))
        s.ord = np.argsort(s.B["ua"], kind="stable")
        s.ua = s.B["ua"][s.ord]

    def ban(s, *names):
        return np.array([s.C.ix[z] for n in names for z in s.kin.get(n, {n}) | {n} if z in s.C.ix])

    def new(s, frags, real=False):
        """{name: matches of this piece}. real: the piece is itself in the corpus and must not match itself."""
        Q = Corpus(frags, s.C.voc)
        me = np.array([s.C.ix[n] for n in Q.ids]) if real else None
        a, c, v, m = s.I.edges(Q, ban=(lambda i, j: me[Q.own[i]] == s.C.own[j]) if real else None)
        B, e = align_blocks(Q.uid[a], Q.row[a], s.C.uid[c], s.C.row[c], v.astype(float), s.least)
        k = e >= 0
        o = np.argsort(e[k], kind="stable")
        a, c, v, m, e = (x[k][o] for x in (a, c, v, m, e))
        own, out = B["ua"] // 100, {}
        for i, k in Q.ix.items():
            l, h = np.searchsorted(own, [k, k + 1])
            q = slice(*np.searchsorted(e, [l, h]))
            E = dict(v=v[q], s=m[q, :4], a=a[q], c=c[q], g=e[q] - l, ra=Q.row[a[q]], rc=s.C.row[c[q]])
            b = {n: x[l:h] for n, x in B.items()}
            out[i] = dict(Q=Q, id=i, k=k, B=b, E=E, own=b["uc"] // 100)
        return out

    def far(s, x, ban, top=60):
        """Manuscripts two steps away: x matches w, w matches w2, both near the same lines of w."""
        B = x["B"]
        k = np.where(~np.isin(x["own"], ban))[0]
        k = k[np.argsort(-B["T"][k])][:top]
        O = [dict(w=np.zeros(0, int), u=np.zeros(0, int), d=np.zeros(0, int), T=np.zeros(0), via=np.zeros(0, int), lo=np.zeros(0, int), hi=np.zeros(0, int))]
        for z in k:
            w = B["uc"][z]
            i = s.ord[np.searchsorted(s.ua, w) : np.searchsorted(s.ua, w, "right")]
            q = {n: v[i] for n, v in s.B.items()}
            ow = q["uc"] // 100
            lo, hi = B["r0"][z] - B["d"][z], B["r1"][z] - B["d"][z]
            gap = np.maximum(0, np.maximum(q["r0"] - hi, lo - q["r1"]))
            T = np.minimum(B["T"][z], q["T"]) * np.exp(-gap / 12.0) * 0.5
            m = ~np.isin(ow, ban) & (ow != s.C.ix.get(x["id"], -1)) & (T > 5)
            clip = lambda v: (np.clip(v, q["r0"], q["r1"]) - q["d"])[m]
            u = np.full(m.sum(), B["ua"][z] % 100)
            O.append(dict(w=q["uc"][m], u=u, d=(B["d"][z] + q["d"])[m], T=T[m], via=np.full(m.sum(), w // 100), lo=clip(lo), hi=clip(hi)))
        R = {q: np.concatenate([o[q] for o in O]) for q in O[0]}
        o = np.argsort(R["w"], kind="stable")
        return {q: v[o] for q, v in R.items()}

    def far_votes(s, S, y, ban):
        """[(side of x, side of y, shift, weight, manuscript, distance)] or None."""
        B = y["B"]
        k = np.where(~np.isin(y["own"], ban))[0]
        l, r = np.searchsorted(S["w"], B["uc"][k]), np.searchsorted(S["w"], B["uc"][k], "right")
        if not (r - l).sum():
            return None
        a, b = np.repeat(k, r - l), np.concatenate([np.arange(p, q) for p, q in zip(l, r) if q > p])
        m = ~np.isin(S["via"][b], ban)
        a, b = a[m], b[m]
        if not len(a):
            return None
        lo, hi = B["r0"][a] - B["d"][a], B["r1"][a] - B["d"][a]
        gap = np.maximum(0, np.maximum(lo - S["hi"][b], S["lo"][b] - hi))
        w = np.minimum(B["T"][a], S["T"][b]) * np.exp(-gap / 12.0)
        return np.stack([S["u"][b], B["ua"][a] % 100, S["d"][b] - B["d"][a], w, B["uc"][a], gap], 1)

    def near_votes(s, x, y, ban):
        """Votes of one manuscript that matches both pieces, line by line: also how many signs lie between the two ends."""
        C, O = s.C, []
        bx, by = (np.where(~np.isin(p["own"], ban))[0] for p in (x, y))
        part = lambda z, t: {n: v[np.searchsorted(z["E"]["g"], t) : np.searchsorted(z["E"]["g"], t, "right")] for n, v in z["E"].items()}

        def ends(z, E, i):  # where the whole surviving line would begin and end on the manuscript
            Q, l, sp = z["Q"], E["a"][i], E["s"][i].astype(int)
            at = C.at[E["c"][i]]
            return at + sp[:, 2] - sp[:, 0] + Q.lo[l], at + sp[:, 3] + Q.hi[l] - sp[:, 1]

        for w in np.intersect1d(x["B"]["uc"][bx], y["B"]["uc"][by]):
            for p in bx[x["B"]["uc"][bx] == w]:
                for q in by[y["B"]["uc"][by] == w]:
                    X, Y = part(x, p), part(y, q)
                    a, b = (v.ravel() for v in np.meshgrid(np.arange(len(X["a"])), np.arange(len(Y["a"])), indexing="ij"))
                    gap = np.abs(X["rc"][a] - Y["rc"][b])
                    k = gap <= gap.min() + 6
                    if k.sum() > 400:
                        k &= gap <= np.sort(gap)[400]
                    a, b, gap = a[k], b[k], gap[k]
                    (x0, x1), (y0, y1) = ends(x, X, a), ends(y, Y, b)
                    Tx, Ty = x["B"]["T"][p], y["B"]["T"][q]
                    full = lambda v: np.full(len(a), v)
                    weight = min(Tx, Ty) * np.exp(-gap / 8.0) * np.minimum(1, np.minimum(X["v"][a], Y["v"][b]) / 18)
                    shift = X["ra"][a] - X["rc"][a] - Y["ra"][b] + Y["rc"][b]
                    signs = np.maximum(y0 - x1, x0 - y1)
                    O.append(np.stack([full(x["B"]["ua"][p] % 100), full(y["B"]["ua"][q] % 100), shift, weight, full(w), gap, signs, full(Tx), full(Ty)], 1))
        return np.concatenate(O) if O else np.zeros((0, 9))


def candidates(Z, x, S, y, ban):
    """(K, F): possible (side of x, side of y, shift) and their features NAMES; None if nothing connects the pieces."""
    ev, V, L = Z.near_votes(x, y, ban), Z.far_votes(S, y, ban), []

    def once(V):  # one manuscript votes once for a shift, with its best vote
        V = V[np.argsort(-V[:, 3], kind="stable")]
        return V[np.unique(V[:, [0, 1, 2, 4]].astype(int), axis=0, return_index=True)[1]]

    if len(ev):
        e = once(ev)
        L.append(np.c_[e[:, :6], np.ones(len(e)), e[:, 7], e[:, 8]])
    if V is not None:
        V = once(V)
        L.append(np.c_[V, np.full(len(V), 2), np.full((len(V), 2), np.nan)])
    if not L:
        return None
    V = np.concatenate(L)
    K, inv = np.unique(V[:, :3].astype(int), axis=0, return_inverse=True)
    inv, n = inv.ravel(), len(K)
    w, near = V[:, 3], V[:, 6] == 1
    add = lambda v: np.bincount(inv, v, n)

    def top(v):
        o = np.full(n, 0.0)
        np.fmax.at(o, inv, v)
        return o

    s1, s2, m, c = add(np.sqrt(w)), add(w * w), top(w), add(np.ones(len(w)))
    a1, a2, am, ac = add(np.sqrt(w) * near), add(w * w * near), top(w * near), add(near * 1.0)
    at = {tuple(k): z for z, k in enumerate(K)}
    beside = lambda q: np.array([sum(q[at[u, v, d + e]] for e in (-1, 1) if (u, v, d + e) in at) for u, v, d in K])
    nb, nb1 = beside(s1), beside(a1)
    rank = np.empty(n)
    rank[np.argsort(-(s1 + 0.3 * nb))] = np.arange(n)
    tx, ty = V[:, 7], V[:, 8]
    sides = lambda j, p: np.array([(p["Q"].uid[p["Q"].start[p["k"]] : p["Q"].start[p["k"] + 1]] % 100 == u).sum() for u in K[:, j]])
    nx, ny, d = sides(0, x), sides(1, y), K[:, 2]
    rel = lambda t: top(np.nan_to_num(t)) / np.nanmax(t) if near.any() else np.full(n, np.nan)
    sep, sd = np.full(n, np.nan), np.full(n, np.nan)
    for z, k in enumerate(K if len(ev) else []):
        q = ev[(ev[:, 0] == k[0]) & (ev[:, 1] == k[1]) & (ev[:, 2] == k[2])]
        if len(q):
            sep[z] = np.average(q[:, 6], weights=q[:, 3])
            sd[z] = np.sqrt(np.average((q[:, 6] - sep[z]) ** 2, weights=q[:, 3])) if len(q) > 1 else np.nan
    F = [s1, np.sqrt(s2), m, c, a1, np.sqrt(a2), am, ac, add(V[:, 5] * w) / add(w), top(np.nan_to_num(tx + ty)), nb, nb1]
    F += [s1 / s1.sum(), s2 / s2.sum(), a1 / max(a1.sum(), 1e-6), s1 / s1.max(), a1 / max(a1.max(), 1e-6), s2 / s2.max(), rank]
    F += [np.full(n, s1.sum()), np.full(n, float(n)), np.minimum(nx, ny + d) - np.maximum(0, d), nx, ny, np.abs(d), rel(tx), rel(ty), sep, sd]
    k = np.unique(np.r_[np.argsort(rank)[:40], np.argsort(-a2)[:15], np.argsort(-am)[:10]])
    return K[k], np.stack(F, 1)[k]
