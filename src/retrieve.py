"""Several sparse search engines; each scores query x all fragments."""

import collections, json, re
import numpy as np, scipy.sparse as sp
from common import WORK, load, clean_atf, sign_lines

F = load()
IDS = sorted(F)
IX = {i: k for k, i in enumerate(IDS)}
P = json.load(open(WORK / "pairs.json"))
KNOWN = collections.defaultdict(set)
for a, b in P["all_known"]:
    KNOWN[a].add(b)
    KNOWN[b].add(a)


def queries(split, kind="join"):
    q = collections.defaultdict(set)
    for p in P["pairs"]:
        if p["split"] == split and p["kind"] == kind:
            q[p["a"]].add(p["b"])
            q[p["b"]].add(p["a"])
    return dict(sorted(q.items()))


def grams(lines, ns, cross=False):
    if cross:
        lines = [[g for l in lines for g in l]]
    return [" ".join(t[i : i + n]) for t in lines for n in ns for i in range(len(t) - n + 1) if "X" not in t[i : i + n]]


def words(f):
    out = []
    for l in clean_atf(f["atf"]).split("\n"):
        if l.startswith("@"):
            continue
        l = re.sub(r"\[[^\]]*\]|\([^)]*\)|%\w+|^\S+\.\s", " ", l)  # restorations are not used
        out.append([w for w in (re.sub(r"[#?!*<>⸢⸣{}\[\]|$_.…]", "", w).lower() for w in l.split()) if len(w) > 1 and w not in ("x", "&")])
    return out


def matrix(tok):
    voc = {}
    r, c, v = [], [], []
    for k, t in enumerate(tok):
        for g, n in collections.Counter(t).items():
            r.append(k)
            c.append(voc.setdefault(g, len(voc)))
            v.append(1 + np.log(n))
    M = sp.csr_matrix((v, (r, c)), (len(tok), len(voc)), dtype="f4")
    df = np.bincount(M.indices, minlength=M.shape[1])
    M = M[:, df > 1]
    df = df[df > 1]
    return M @ sp.diags(np.log(len(tok) / df).astype("f4"))


def l2(M, p=1.0):
    n = np.sqrt(np.asarray(M.multiply(M).sum(1)).ravel()) + 1e-6
    return sp.diags((n**-p).astype("f4")) @ M


S = {i: sign_lines(F[i]) for i in IDS}
Wd = {i: words(F[i]) for i in IDS}
sg = matrix([grams(S[i], (1, 2, 3)) for i in IDS])
wd = matrix([grams(Wd[i], (1, 2)) for i in IDS])
sg1, wd1 = l2(sg), l2(wd)


def expand(M, qi, k=10):
    """Neighbours of the query (copies of the same composition) lend it the text it lacks."""
    s = np.asarray((M[qi] @ M.T).todense())
    s[np.arange(len(qi)), qi] = 0
    out = []
    for r, q in enumerate(qi):
        nb = np.argpartition(-s[r], k)[:k]
        w = s[r, nb] ** 2
        out.append(sp.csr_matrix(w / (w.sum() + 1e-6)) @ M[nb])
    return l2(sp.vstack(out).tocsr())


def scores(qs):
    qi = np.array([IX[q] for q in qs])
    D = lambda A, B: np.asarray((A @ B.T).todense(), "f4")
    out = dict(
        sign=D(sg1[qi], sg1),
        sign_big=D(sg1[qi], l2(sg, 0.5)),
        word=D(wd1[qi], wd1),
        word_big=D(wd1[qi], l2(wd, 0.5)),
        sign_via=D(expand(sg1, qi), sg1),
        word_via=D(expand(wd1, qi), wd1),
    )
    for m in out.values():
        m[np.arange(len(qi)), qi] = -9
    return out


def rank_of(row, q, truth):
    row = row.copy()
    t = [IX[x] for x in truth]
    o = [IX[x] for x in KNOWN[q] - truth]
    row[o] = -99
    return int((row > row[t].max()).sum()) + 1


KS = (1, 10, 50, 100, 300)


def recall(R):
    return {k: round(float(np.mean(np.array(R) <= k)), 3) for k in KS}


if __name__ == "__main__":
    Q = queries("dev")
    sc = scores(list(Q))
    print("dev queries", len(Q))
    for n, m in sc.items():
        print(f"{n:12}", recall([rank_of(m[r], q, t) for r, (q, t) in enumerate(Q.items())]))
