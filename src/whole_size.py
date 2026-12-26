"""S8: can one piece tell how large its tablet was, and where on it the piece sat? Pieces are cut by the computer from 3D scans of nearly whole tablets.

Usage: whole_size.py surfaces <folder with the archives "part*.zip" of HeiCuBeDa, part C>   -> work/surfaces/ (archives of 169 GB, minutes)
       whole_size.py count                                                                  -> work/results/S8.csv, S8-pieces.csv, S8-pairs.csv
       whole_size.py tune <exact|soft|hard|edges>                                           prints the choice of the model on the tuning tablets

The tablets and their halves: hypotheses/S8/tablets.csv, as checksums of the names of the scans, in the order of the count.
Four sets of clues: nothing (R0), thickness and size of the piece (R1), with its old edges (R2), with its volume (F). One model, chosen on the tuning half."""

import csv, hashlib, os, pickle, re, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
from functools import partial

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from scipy import ndimage as nd
from sklearn.cluster import KMeans
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import whole_cut
from common import RESULTS, ROOT, WORK

MAPS = WORK / "surfaces"
NOISE = {"exact": None, "soft": "soft", "hard": "hard", "edges": "edges"}
KINDS = [(m, t) for m in ("boosting", "trees", "ridge") for t in ("direct", "edges")]
CHOSEN = {"R0": None, "R1": ("boosting", "direct"), "R2": ("boosting", "edges"), "F": ("boosting", "edges")}  # by `tune`, the same for exact, soft and hard; "edges" takes the choice of exact
VERTEX = np.dtype([("p", "<f4", 3), ("q", "<f4"), ("fl", "<i4"), ("c", "u1", 3), ("n", "<f4", 3), ("l", "<u4"), ("k", "u1"), ("f", "<f4", 16)])


# ---------- scans ----------
def tablets(half=None):
    """[checksum of the scan] in the order of the count."""
    with open(ROOT / "hypotheses/S8/tablets.csv", encoding="utf8") as f:
        return [r["scan_sha256"] for r in csv.DictReader(f) if half in (None, r["half"])]


def middle_height(ix, z, n):
    o = np.full(n, np.nan)
    k = np.lexsort((z, ix))
    ix, z = ix[k], z[k]
    u, a, c = np.unique(ix, return_index=True, return_counts=True)
    g = c >= 3
    o[u[g]] = (z[a[g] + (c[g] - 1) // 2] + z[a[g] + c[g] // 2]) / 2
    return o


def surface(job):
    """x along the lines, y up, z towards the reader, as the scans were set up. Median height of each face in every square millimetre."""
    name, archive, file = job
    with zipfile.ZipFile(archive).open(file) as s:
        b = s.read(65536)
        k = b.index(b"end_header") + 11
        nv = int(re.search(rb"element vertex (\d+)", b[:k])[1])
        if b[:k].count(b"property") != 14:
            raise ValueError(f"{file}: another kind of header")
        b += s.read(k + nv * VERTEX.itemsize - len(b))
    v = np.frombuffer(b, VERTEX, nv, k)
    if (v["k"] != 16).any():
        raise ValueError(f"{file}: another number of function values")
    P, N = v["p"], v["n"]
    q = np.isfinite(P).all(1) & np.isfinite(N).all(1)
    P, N = P[q].astype("f8"), N[q]
    nz = N[:, 2] / (np.linalg.norm(N, axis=1) + 1e-9)
    P = P - P.min(0)
    dim = P.max(0)
    s = tuple(dim[:2].astype(int) + 1)
    ix = P[:, 0].astype(int) * s[1] + P[:, 1].astype(int)
    m = np.zeros(s[0] * s[1], bool)
    m[ix] = True
    top, bot = (middle_height(ix[k], P[k, 2], len(m)).reshape(s).astype("f4") for k in (nz > 0.3, nz < -0.3))
    np.savez_compressed(MAPS / f"{name}.npz", top=top, bot=bot, full=nd.binary_fill_holes(m.reshape(s)), dim=dim)


def surfaces(folder):
    MAPS.mkdir(parents=True, exist_ok=True)
    want, jobs = {t: n for n, t in enumerate(tablets())}, []
    for p in sorted(ROOT.joinpath(folder).glob("*part*.zip")):
        for i in zipfile.ZipFile(p).infolist():
            m = re.search(r"/HS_(\w+?)_GMOCF", i.filename)
            if m and i.filename.endswith(".ply") and hashlib.sha256(m[1].encode()).hexdigest() in want and not (MAPS / f"{m[1]}.npz").exists():
                jobs.append((m[1], str(p), i.filename))
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(surface, jobs))
    print("surfaces", len(list(MAPS.glob("*.npz"))), "of", len(want))


def names(half):
    have = {hashlib.sha256(p.stem.encode()).hexdigest(): p.stem for p in MAPS.glob("*.npz")}
    return [have[t] for t in tablets(half)]


def load(name):
    return whole_cut.surface(np.load(MAPS / f"{name}.npz"))


def broken(name, noise, usual):
    return whole_cut.pieces(load(name), name, noise, usual)


def build(half, kind):
    """All pieces of one half, kept in work/."""
    f = WORK / f"S8-pieces-{half}-{kind}.pkl"
    if not f.exists():
        L = names(half)
        usual = whole_cut.usual_bulge([(x, load(x)) for x in names("tuning")]) if kind == "hard" else None
        with ProcessPoolExecutor(2) as ex:
            got = list(ex.map(partial(broken, noise=NOISE[kind], usual=usual), L, chunksize=4))
        pickle.dump([dict(x, tablet=i) for i, l in enumerate(got) for x in l], open(f, "wb"))
    return Data(pickle.load(open(f, "rb")))


# ---------- models ----------
class Data:
    def __init__(s, rows):
        g = lambda k: np.array([x[k] for x in rows], float)
        s.rows, s.n, s.tablet = rows, len(rows), np.array([x["tablet"] for x in rows])
        s.W, s.H, s.u, s.v, s.ex, s.ey, s.seen, s.area, s.share, s.t = map(g, ("W", "H", "u", "v", "ex", "ey", "seen", "area", "share", "t"))
        r1, r2, f = g("simple"), g("edges"), g("volume")
        s.ext, s.known = np.c_[s.ex, s.ex, s.ey, s.ey], r2[:, [1, 3, 5, 7]]
        r1, r2 = np.c_[r1, r1[:, 0] - r1[:, 2] / 2], np.c_[r2, s.known / s.ext]
        s.X = {"R1": r1, "R2": np.c_[r1, r2], "F": np.c_[r1, r2, f]}
        s.vol = f[:, [0, 1, 2, 3, 5, 6, 8, 9]]
        s.Y = np.c_[np.log(s.W / s.ex), np.log(s.H / s.ey), s.u, s.v]
        s.D = np.log(np.maximum(np.c_[s.u * s.W, (1 - s.u) * s.W, s.v * s.H, (1 - s.v) * s.H] / s.ext, 0.02))

    def sub(s, k):
        return Data([s.rows[i] for i in np.where(k)[0]])


def model(m):
    if m == "boosting":
        return HistGradientBoostingRegressor(learning_rate=0.05, max_iter=200, max_leaf_nodes=15, min_samples_leaf=20, l2_regularization=1.0, random_state=0)
    if m == "trees":
        return ExtraTreesRegressor(300, min_samples_leaf=3, max_features=0.5, n_jobs=2, random_state=0)
    return make_pipeline(StandardScaler(), Ridge(30.0))


def clip(p):
    return np.c_[np.maximum(p[:, :2], 0), np.clip(p[:, 2:], 0, 1)]


def predict(train, test, clues, kind):
    """-> log of width and height over those of the piece, and the place of its middle, 0 to 1. `edges`: the four distances to the edges are predicted, and
    those that the piece shows are taken as measured."""
    if clues == "R0":
        return np.c_[np.log(np.maximum(np.median(train.W) / test.ex, 1)), np.log(np.maximum(np.median(train.H) / test.ey, 1)), np.full((test.n, 2), 0.5)]
    if kind[0] == "correction":  # only for F: the errors of R2 are learned from eight numbers of the volume
        f, oof = train.tablet % 5, np.zeros((train.n, 4))
        for i in range(5):
            oof[f == i] = predict(train.sub(f != i), train.sub(f == i), "R2", CHOSEN["R2"])
        p = predict(train, test, "R2", CHOSEN["R2"])
        small = lambda: HistGradientBoostingRegressor(learning_rate=0.05, max_iter=100, max_depth=3, min_samples_leaf=30, random_state=0)
        x = lambda q, d: np.c_[d.vol, q, d.seen]
        return clip(p + np.array([small().fit(x(oof, train), train.Y[:, j] - oof[:, j]).predict(x(p, test)) for j in range(4)]).T)
    m, target = kind
    fill = lambda X: np.c_[np.nan_to_num(X), np.isnan(X).astype(float)] if m == "ridge" else X
    A, B, Y = fill(train.X[clues]), fill(test.X[clues]), train.Y if target == "direct" else train.D
    p = np.array([model(m).fit(A, Y[:, j]).predict(B) for j in range(4)]).T
    if target == "edges":
        d = np.exp(p) * test.ext
        if clues != "R1":
            d = np.where(np.isfinite(test.known), np.maximum(test.known, 0.5), d)
        W, H = d[:, 0] + d[:, 1], d[:, 2] + d[:, 3]
        p = np.c_[np.log(W / test.ex), np.log(H / test.ey), d[:, 0] / W, d[:, 2] / H]
    return clip(p)


def errors(p, d):
    """Size: mean of the errors of the logarithms of width and height. Place: distance from the true middle, in widths and heights of the tablet."""
    return np.abs(p[:, :2] - d.Y[:, :2]).mean(1), np.hypot(p[:, 2] - d.u, p[:, 3] - d.v)


def crossed(d, clues, kind, group=None):
    """Every tuning tablet is judged by a model that has not seen it, or not its group."""
    g = (np.random.default_rng(1).permutation(d.tablet.max() + 1) % 5)[d.tablet] if group is None else group
    p = np.zeros((d.n, 4))
    for i in np.unique(g):
        p[g == i] = predict(d.sub(g != i), d.sub(g == i), clues, kind)
    return p


def mixed(d):
    """The same pieces with the sizes of other tablets and the places of other pieces."""
    r = np.random.default_rng(5)
    other, place = r.permutation(d.tablet.max() + 1), r.permutation(d.n)
    size = {t: (d.W[d.tablet == t][0], d.H[d.tablet == t][0]) for t in np.unique(d.tablet)}
    new = lambda x, i: dict(W=max(size[other[x["tablet"]]][0], x["ex"]), H=max(size[other[x["tablet"]]][1], x["ey"]), u=d.u[place[i]], v=d.v[place[i]])
    return Data([x | new(x, i) for i, x in enumerate(d.rows)])


def tune(kind):
    d = build("tuning", kind)
    base = [e.mean() for e in errors(crossed(d, "R0", None), d)]
    for clues in ("R1", "R2", "F"):
        for k in KINDS + [("correction", "")] * (clues == "F"):
            e = [x.mean() for x in errors(crossed(d, clues, k), d)]
            print(f"{kind} {clues} {' '.join(k):18} size {100 * e[0]:.1f}% place {e[1]:.3f} together {(e[0] / base[0] + e[1] / base[1]) / 2:.3f}", flush=True)


# ---------- two pieces of one tablet that do not touch ----------
def pairs(d, near, seed=0):
    """(piece, other piece, own or not, question). Strangers: up to 10, with an area within 25% and as many old edges as the own piece;
    `near`: only of tablets within 15% in width and height."""
    r, out, q, T = np.random.default_rng(seed), [], 0, d.tablet
    at = {t: np.where(T == t)[0] for t in np.unique(T)}
    size = {t: np.log([d.W[k[0]], d.H[k[0]]]) for t, k in at.items()}
    for t, k in at.items():
        wide = {a: nd.binary_dilation(d.rows[a]["mask"], iterations=3) for a in k}
        for a in k:
            own = [b for b in k if b != a and not (wide[a] & d.rows[b]["mask"]).any()]
            if not own:
                continue
            b = r.choice(own)
            c = np.where((T != t) & (np.abs(np.log(d.area / d.area[b])) < np.log(1.25)) & (d.seen == d.seen[b]))[0]
            if near:
                c = np.array([x for x in c if np.abs(size[T[x]] - size[t]).max() < np.log(1.15)], int)
            if len(c) < 3:
                continue
            out += [(a, b, 1, q)] + [(a, x, 0, q) for x in r.permutation(c)[:10]]
            q += 1
    return np.array(out)


def alike(d, p, S):
    t = np.log(d.t)
    out = [np.abs(t[S[:, 0]] - t[S[:, 1]])]
    if p is not None:
        w = np.c_[np.log(d.ex) + p[:, 0], np.log(d.ey) + p[:, 1]]
        out += list(np.abs(w[S[:, 0]] - w[S[:, 1]]).T)
    return np.array(out).T


def judge(train, test, inside, outside, near):
    """{tablet: [share of strangers less alike than the own piece: thickness alone, with the size from R2, with the size from F]}"""
    A, B = pairs(train, near), pairs(test, near)
    won = []
    for clues in (None, "R2", "F"):
        c = LogisticRegression(class_weight="balanced").fit(alike(train, inside.get(clues), A), A[:, 2])
        z = c.decision_function(alike(test, outside.get(clues), B))
        won.append([np.mean((z[k][0] > z[k][1:]) + 0.5 * (z[k][0] == z[k][1:])) for k in (B[:, 3] == q for q in range(B[-1, 3] + 1))])
    who = test.tablet[B[B[:, 2] == 1, 0]]
    return {t: np.array(won)[:, who == t].mean(1) for t in np.unique(who)}


# ---------- the count ----------
def by_tablet(d, P):
    """[(tablet, the errors of the four sets)], each averaged over the pieces of the tablet."""
    E = [errors(P[c], d) for c in CHOSEN]
    return [(t, *(E[c][i][d.tablet == t].mean() for i in (0, 1) for c in range(4))) for t in np.unique(d.tablet)]


def count():
    RESULTS.mkdir(parents=True, exist_ok=True)
    cols = [f"{a}_{b}" for a in ("size", "place") for b in ("none", "simple", "edges", "volume")]
    rows, small, two = [], [], []
    for kind in NOISE:
        train, test = build("tuning", kind), build("held-out", kind)
        P = {c: predict(train, test, c, k) for c, k in CHOSEN.items()}
        rows += [("held-out", kind, f"t{t + 1:03}", *e) for t, *e in by_tablet(test, P)]
        if kind == "exact":
            E = [errors(P[c], test) for c in CHOSEN]
            for j in range(test.n):
                long = int(max(test.W[j], test.H[j]) > 100)
                small.append((f"t{test.tablet[j] + 1:03}", f"{test.area[j]:.1f}", f"{test.share[j]:.3f}", int(test.share[j] < 0.15), int(test.seen[j]), long, *(E[c][i][j] for i in (0, 1) for c in range(4))))
            # after the result was known: the other model that the plan allowed
            T = dict(P, **{c: predict(train, test, c, ("trees", "edges")) for c in ("R2", "F")})
            rows += [("held-out", "exact, other model", f"t{t + 1:03}", *e) for t, *e in by_tablet(test, T)]
        inside = {c: crossed(train, c, k) for c, k in CHOSEN.items()}
        rows += [("tuning", kind, f"d{t + 1:03}", *e) for t, *e in by_tablet(train, inside)]
        if kind == "exact":
            with open(ROOT / "hypotheses/S8/tablets.csv", encoding="utf8") as f:
                g = np.array([int(r["period"]) for r in csv.DictReader(f) if r["half"] == "tuning"])[train.tablet]
            rows += [("tuning", "exact, periods apart", f"d{t + 1:03}", *e) for t, *e in by_tablet(train, {c: crossed(train, c, k, g) for c, k in CHOSEN.items()})]
            m = mixed(train)
            rows += [("tuning", "exact, answers mixed up", f"d{t + 1:03}", *e) for t, *e in by_tablet(m, {c: crossed(m, c, k) for c, k in CHOSEN.items()})]
            g = KMeans(5, n_init=5, random_state=0).fit_predict(np.c_[np.log(train.W), np.log(train.H)])
            rows += [("tuning", "exact, similar sizes apart", f"d{t + 1:03}", *e) for t, *e in by_tablet(train, {c: crossed(train, c, k, g) for c, k in CHOSEN.items()})]
        if kind != "edges":  # the test with two pieces was not planned for wrong edges
            two += [(kind, what, f"t{t + 1:03}", *x) for what in ("same format", "any") for t, x in judge(train, test, inside, P, what != "any").items()]
        print(kind, "counted", flush=True)
    for name, head, out in (
        ("S8.csv", ["data", "scan", "group", *cols], rows),
        ("S8-pieces.csv", ["group", "area_cm2", "share", "small", "old_edges", "long", *cols], small),
        ("S8-pairs.csv", ["scan", "strangers", "group", "thickness", "with_edges", "with_volume"], two),
    ):
        with open(RESULTS / name, "w", encoding="utf8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows([[f"{x:.4f}" if isinstance(x, float) else x for x in r] for r in out])
        print(name, len(out), "rows")


if __name__ == "__main__":
    dict(surfaces=surfaces, tune=tune, count=count)[sys.argv[1]](*sys.argv[2:])
