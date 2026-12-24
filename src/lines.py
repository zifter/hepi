"""Lines of the corpus as sequences of surviving signs, plus alignment of any two lines (C code in sw.c).

A lost, restored or unreadable sign is a gap (s=-1): its content is never used."""

import collections, ctypes, os, re, subprocess
from pathlib import Path
import numpy as np
from common import WORK

BASE = lambda r: re.sub(r"[₀-₉0-9ₓ@].*$", "", r).lower()
SO = WORK / "sw.so"
if not SO.exists():
    subprocess.run(
        [os.environ.get("CC", "cc"), "-O3", "-march=native", "-shared", "-fPIC", "-o", str(SO), str(Path(__file__).with_name("sw.c"))],
        check=True,
    )
lib = ctypes.CDLL(str(SO))
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)


class Corpus:
    """frags: {id: [line from parse.py]}. Per line: own, blk, lb, rb, rule, lo/hi (first and last surviving sign), first (start of side survives), last."""

    def __init__(s, frags, voc=None):
        s.ids = sorted(frags)
        s.ix = {i: k for k, i in enumerate(s.ids)}
        s.voc = voc or ({}, {})
        vs, vb = s.voc
        S, B, at, A = [], [], [0], collections.defaultdict(list)
        s.start = [0]
        for k, i in enumerate(s.ids):
            b, prev = -1, None
            for x in frags[i]:
                if "toks" not in x:
                    if x["mark"] == "end" and len(at) - 1 > s.start[k]:
                        A["end"][-1] = 1
                    continue
                key = (x["surf"], x["col"])
                first = key != prev
                b += first
                prev = key
                l = []
                for r, sg, st, *_ in x["toks"]:
                    if r == "...":
                        l.append((-1, -1, 9))
                        continue
                    for g in sg or ():
                        if st >= 2 or g == "X":
                            l.append((-1, -1, 9 if st >= 2 else 1))
                            continue
                        rb = BASE(r) if len(sg) == 1 else ""
                        l.append((vs.setdefault(g, len(vs)), vb.setdefault(rb, len(vb)) if rb and rb != "x" else -1, st))
                n0 = at[-1]
                S += [t[0] for t in l]
                B += [t[1] for t in l]
                at.append(n0 + len(l))
                live = [z for z, t in enumerate(l) if t[2] < 9]
                A["lo"].append(live[0] if live else 0)
                A["hi"].append(live[-1] + 1 if live else 0)
                A["nk"].append(sum(t[0] >= 0 for t in l))
                A["own"].append(k)
                A["blk"].append(b)
                A["lb"].append(x["lb"])
                A["rb"].append(x["rb"])
                A["rule"].append(x["rule"])
                A["first"].append(first and x["num"] == 1 and not x["prime"])
                A["end"].append(0)
                A["surf"].append({"obverse": 1, "reverse": 2}.get(x["surf"], 0))
            s.start.append(len(at) - 1)
        s.S, s.B, s.at, s.start = np.array(S, "i4"), np.array(B, "i4"), np.array(at, "i8"), np.array(s.start)
        s.n = len(at) - 1
        for a, v in A.items():
            setattr(s, a, np.array(v))
        s.base0 = np.concatenate([np.zeros(0, int)] + [s.start[k : k + 1] for k in range(len(s.ids))])
        # line number inside a side/column
        s.row = np.zeros(s.n, int)
        for z in range(1, s.n):
            s.row[z] = s.row[z - 1] + 1 if s.own[z] == s.own[z - 1] and s.blk[z] == s.blk[z - 1] else 0
        s.uid = s.own * 100 + np.minimum(s.blk, 99)  # side/column

    def idf(s):
        o = []
        for a, v in ((s.S, s.voc[0]), (s.B, s.voc[1])):
            c = np.bincount(a[a >= 0], minlength=len(v))
            o.append(np.clip(-np.log((c + 1) / c.sum()), 1.5, 8).astype("f4"))
        return o

    def grams(s, rows=None):
        """Bigrams of each line, by sign and by reading: pairs (line, code)."""
        r = np.repeat(np.arange(s.n), np.diff(s.at))
        R, G = [], []
        for t, a in enumerate((s.S, s.B)):
            a = a.astype("i8")
            ok = (a[:-1] >= 0) & (a[1:] >= 0) & (r[:-1] == r[1:])
            R.append(r[:-1][ok])
            G.append((a[:-1][ok] * 20011 + a[1:][ok]) * 4 + t)
        return np.concatenate(R), np.concatenate(G)


def sw(C1, p, C2, q, idf):
    """Score and matching span of lines p (corpus C1) with lines q (C2). Span: a0, a1, b0, b1, number of matching signs."""
    if C1 is C2:
        S, B, at, q2 = C1.S, C1.B, C1.at, q
    else:
        S, B = np.concatenate([C1.S, C2.S]), np.concatenate([C1.B, C2.B])
        at = np.concatenate([C1.at, C2.at[1:] + C1.at[-1]])
        q2 = np.asarray(q) + C1.n
    p, q2 = np.ascontiguousarray(p, "i4"), np.ascontiguousarray(q2, "i4")
    sc = np.zeros(len(p), "f4")
    o = np.zeros((len(p), 5), "i4")
    lib.run(ctypes.c_long(len(p)), ptr(p), ptr(q2), ptr(S), ptr(B), ptr(at), ptr(idf[0]), ptr(idf[1]), ptr(sc), ptr(o))
    return sc, o
