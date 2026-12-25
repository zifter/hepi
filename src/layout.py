"""T4 features: do the lines of two pieces lie on each other with one shift, and do they complete each other?

In a join the lines agree in their place in the text and the surviving words are NOT repeated; in a copy they are repeated."""

import re
import numpy as np, scipy.sparse as sp
from common import clean_atf

NAMES = ["best shift", "lines on it", "second best shift", "surviving in both", "its share", "completed", "break right to left", "break left to right"]


def parse(f):
    """[(all words of a line, surviving words, left edge broken, right edge broken)]; [ ] = lost."""
    out = []
    for l in clean_atf(f["atf"]).split("\n"):
        if l.startswith("@") or not re.match(r"^\S+\.\s", l):
            continue
        l = re.sub(r"%\w+", " ", re.sub(r"^\S+\.\s", "", l))
        full, kept, lost = [], [], False
        for part in re.split(r"([\[\]])", l):
            if part and part in "[]":
                lost = part == "["
                continue
            t = [w for w in re.split(r"[\s\-.]+", re.sub(r"[#?!*<>⸢⸣{}()|$_…:]", " ", part).lower()) if w and w != "x"]
            full += t
            kept += [] if lost else t
        s = l.strip()
        out.append((full, kept, s.startswith("["), s.endswith("]")))
    return out


class Layout:
    """surviving=False: lines are placed by all words, restored ones too, as in the first test. True: by surviving words only."""

    def __init__(s, F, ids, surviving=False):
        T = [parse(F[i]) for i in ids]
        s.start = np.r_[0, np.cumsum([len(t) for t in T])]
        L = [x for t in T for x in t]
        s.left, s.right = (np.array([x[k] for x in L]) for k in (2, 3))
        voc, M = {}, []
        for c in (0, 1):
            r, col = [], []
            for n, x in enumerate(L):
                for w in set(x[c]):
                    r.append(n)
                    col.append(voc.setdefault(w, len(voc)))
            M.append((r, col))
        full, kept = (sp.csr_matrix((np.ones(len(r), "f4"), (r, c)), (len(L), len(voc))) for r, c in M)
        df = np.asarray(full.sum(0)).ravel()
        idf = np.log(len(L) / np.maximum(df, 1)).astype("f4")
        idf[df < 2] = 0
        s.K = (kept @ sp.diags(idf)).tocsr()
        s.W = s.K if surviving else (full @ sp.diags(idf)).tocsr()
        s.WT, s.KT = s.W.T.tocsr(), s.K.T.tocsr()
        s.norm = 1 / (np.sqrt(np.asarray(s.W.multiply(s.W).sum(1)).ravel()) + 3)

    def features(s, k, cand):
        a = np.arange(s.start[k], s.start[k + 1])
        X = np.zeros((len(cand), len(NAMES)))
        if not len(a):
            return X
        S, B = (np.asarray((M[a] @ T).todense()) * s.norm[a][:, None] * s.norm[None] for M, T in ((s.W, s.WT), (s.K, s.KT)))
        for n, c in enumerate(cand):
            j = np.arange(s.start[c], s.start[c + 1])
            if not len(j):
                continue
            m, kept = np.where(S[:, j] > 0.12, S[:, j], 0), B[:, j]
            d = np.subtract.outer(np.arange(len(a)), np.arange(len(j))) + len(j) - 1
            t = np.bincount(d.ravel(), m.ravel())
            o = int(t.argmax())
            if t[o] <= 0:
                continue
            on = (d == o) & (m > 0)
            rest, both = np.delete(t, o), kept[on].sum()
            r, q = np.where(on)
            x, y = a[r], j[q]
            ends = np.mean(s.right[x] & s.left[y]), np.mean(s.left[x] & s.right[y])
            X[n] = t[o], on.sum(), rest.max() if len(rest) else 0, both, both / t[o], t[o] - both, *ends
        return X
