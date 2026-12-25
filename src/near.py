"""How well does a nearly equal text show that one tablet was recorded twice? NEAR, INSIDE and ROWS of tools/addition.py come from here.

Usage: near.py, after manuscripts.py. Reads only the open snapshot and CDLI, no answers of any test.
Two texts are compared by their rows of three signs, and only if both have LEAST of them:
  likeness  twice the common rows, divided by the sum of both      inside  the common rows, divided by those of the smaller text
Two kinds of mistakes:
  missed    one tablet recorded twice, but taken for two: eBL pieces with a CDLI number of their own, against the CDLI text of that number
  lost      a tablet taken for a double although it is none: records that would be thrown out because of a record of ANOTHER tablet
The rules by which the thresholds are chosen stand in log/2026-12-25-count-again-with-new-material.md."""

import collections, pickle, re, sys
import numpy as np, scipy.sparse as sp
from scipy.stats import beta
from common import DATA, ROOT, WORK, load
from manuscripts import cdli_line

sys.path.insert(0, str(ROOT / "tools"))
from addition import INSIDE, LEAST, NEAR, ROWS, triples

STEPS = [x / 100 for x in range(30, 101, 5)]


def others(sets, tab):
    """(new, old, common rows, rows of the new, rows of the old) for all pairs of records of different tablets with something in common."""
    voc, out = {}, []
    r, c = zip(*[(k, voc.setdefault(t, len(voc))) for k, s in enumerate(sets) for t in s])
    M = sp.csr_matrix((np.ones(len(r), "f4"), (r, c)), (len(sets), len(voc)))
    n, T = np.array([len(s) for s in sets]), M.T.tocsr()
    for a in range(0, len(sets), 400):
        X = (M[a : a + 400] @ T).tocoo()
        i, j = X.row + a, X.col
        k = (X.data >= 0.3 * np.minimum(n[i], n[j])) & (tab[i] != tab[j]) & (np.minimum(n[i], n[j]) >= LEAST)
        out.append(np.stack([i[k], j[k], X.data[k], n[i[k]], n[j[k]]]))
    return np.concatenate(out, 1), n


def best(P, value, size):
    out = np.zeros(size)
    np.maximum.at(out, P[0].astype(int), value)
    return out


def exact(k, n):
    """k of n with the interval of Clopper and Pearson."""
    return f"{k} of {n} = {k / n:.3f} [{beta.ppf(0.025, k, n - k + 1) if k else 0:.3f}; {beta.ppf(0.975, k + 1, n - k) if k < n else 1:.3f}]"


def whole_cdli(wanted):
    """{number: lines of signs} of CDLI texts with the signs that an editor restored, as the field 'signs' of eBL has them."""
    seen = collections.defaultdict(collections.Counter)
    for f in pickle.load(open(WORK / "parse.pkl", "rb")).values():
        for x in f:
            for r, s, *_ in x.get("toks", ()):
                if s and r != "..." and "X" not in s:
                    seen[r][tuple(s)] += 1
    sign, out, cur = {r: c.most_common(1)[0][0] for r, c in seen.items()}, collections.defaultdict(list), None
    for l in open(DATA / "cdli/cdliatf_unblocked.atf", encoding="utf8", errors="replace"):
        if l[:1] == "&":
            cur = l[1:8]
        elif cur in wanted and l[0] not in "#$@>&" and (m := re.match(r"^[\w.]*\d+['’]?\S*\.\s(.*)$", l.rstrip("\n"))):
            out[cur].append([s for r, g, _ in cdli_line(m[1], sign) for s in (("X",) if r == "..." or not g else g)])
    return out


def main():
    F, D = load(), pickle.load(open(WORK / "manuscripts.pkl", "rb"))
    R = D["R"]
    at = {r["id"]: r for r in R}
    number = lambda f: f["externalNumbers"].get("cdliNumber")
    one = collections.Counter(map(number, F.values()))  # a number shared by several pieces stands for more text than one of them has
    known = [(i, number(f)) for i, f in F.items() if one[number(f)] == 1 and i in at and number(f) in at]
    alive = lambda i: triples(l[0].tolist() for l in at[i]["L"])
    field = lambda i, part=1: triples([l.split() for l in F[i]["signs"].split("\n")][: max(2, -(-len(F[i]["signs"].split("\n")) // part))])
    whole = whole_cdli({p for _, p in known})
    like = lambda a, b: 2 * len(a & b) / (len(a) + len(b))
    pairs = {"surviving signs on both sides": [(alive(i), alive(p)) for i, p in known], "restored signs too": [(field(i), triples(whole[p])) for i, p in known]}
    pairs = {k: [x for x in v if min(map(len, x)) >= LEAST] for k, v in pairs.items()}
    print(f"known doubles {len(known)}; too short to compare: " + ", ".join(f"{len(known) - len(v)} ({k})" for k, v in pairs.items()))
    P, n = others([alive(r["id"]) for r in R], np.array([r["tab"] for r in R]))
    E = [r for r in R if r["src"] == 0]
    Q, m = others([field(r["id"]) for r in E], np.array([r["tab"] for r in E]))
    print(f"records that can be compared: {(n >= LEAST).sum()} of {len(R)} in both collections, {(m >= LEAST).sum()} of {len(E)} by the field 'signs' of eBL\n")
    same = {k: np.array([like(*x) for x in v]) for k, v in pairs.items()}
    lost = [(best(Z, 2 * Z[2] / (Z[3] + Z[4]), len(k)), k >= LEAST) for Z, k in ((P, n), (Q, m))]
    print("likeness   missed: surviving   restored too   lost: both collections   field 'signs'")
    for t in STEPS:
        print(f"{t:8.2f}" + "".join(f"{np.mean(v < t):15.3f}" for v in same.values()) + "".join(f"{np.mean(b[k] >= t):19.3f}" for b, k in lost))
    near = max(t for t in STEPS if np.mean(same["surviving signs on both sides"] < t) <= 0.1)
    for k, v in same.items():
        print(f"at {near}, {k}: missed", exact((v < near).sum(), len(v)), "| with the short ones", exact((v < near).sum() + len(known) - len(v), len(known)))

    # a part of an old text
    bad0, ok = lost[1][0] >= near, m >= LEAST
    print(f"\npieces cut anew (the smaller text, share of it, least rows): lost together with the first test, missed of a quarter, of a half; first test alone {bad0[ok].mean():.3f}")
    cut = [[(field(i, part), triples(whole[p])) for i, p in known] for part in (4, 2)]
    short = lambda x: min(map(len, x)) < LEAST
    first = [np.array([short(x) or like(*x) < near for x in C]) for C in cut]
    print("  first test alone: missed", *[exact(x.sum(), len(x)) for x in first], "| of those with enough rows", *[exact(sum(x) - sum(map(short, C)), len(C) - sum(map(short, C))) for x, C in zip(first, cut)])
    found = []
    for new_only in (False, True):
        for rows in (10, 20, 30):
            size, small = (Q[3] if new_only else np.minimum(Q[3], Q[4])), lambda a, b: len(a) if new_only else min(len(a), len(b))
            b = best(Q, np.where(np.minimum(size, Q[4]) >= rows, Q[2] / size, 0), len(m))
            for t in [x for x in STEPS if x >= 0.5]:
                miss = [f & np.array([small(*x) < rows or min(map(len, x)) < rows or len(x[0] & x[1]) / small(*x) < t for x in C]) for f, C in zip(first, cut)]
                all_lost = (bad0 | (b >= t))[ok].mean()
                found.append((all_lost, sum(x.sum() for x in miss), t, rows, new_only))
                if t >= 0.75 or all_lost <= 0.1:
                    print(f"  {'the new' if new_only else 'either '} {t:.2f} {rows:3}  lost {all_lost:.3f}  missed {miss[0].mean():.3f} {miss[1].mean():.3f}" + ("  allowed" if all_lost <= 0.1 else ""))
    part = best(P, np.where(np.minimum(P[3], P[4]) >= ROWS, P[2] / P[3], 0), len(n))
    print(f"  in both collections the two tests of tools/addition.py ({NEAR}; {INSIDE} of at least {ROWS} rows) together: lost {((lost[0][0] >= NEAR) | (part >= INSIDE))[n >= LEAST].mean():.3f}")
    good = [x for x in found if x[0] <= 0.1 and x[1] < sum(x.sum() for x in first)]
    print("chosen:", near)
    if good:
        all_lost, miss, t, rows, new_only = min(good, key=lambda x: (x[1], -x[2]))
        print(f"chosen for cut pieces: {t} of {'the new' if new_only else 'the smaller'} text, at least {rows} rows; lost {all_lost:.3f}, missed {miss} of {2 * len(known)}")


if __name__ == "__main__":
    main()
