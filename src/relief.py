"""S6: from the output of a depth network to the front of a tablet in millimetres, and how far that is from a 3D scan.

  relief.py build NAME --net NET [--mm 0.05]    the front as a height map, NAME.npy, and as a 3D surface, NAME.obj
  relief.py score NAME ... --net NET            the same with outlines from a scan, and its errors against that scan
  relief.py fit NAME ... --net NET              raw output of the network, stretched to fit the scan: a comparison of networks without our recipe,
                                                also for `plane` and `brightness`, which are no networks

A network gives no millimetres and bends the large shape. So the large shape comes from the outlines, and only the small relief, the wedges, comes from
the network. One recipe serves all five networks; two numbers of each were chosen in the same way on five tuning tablets. `--settings` takes older
recipes: `earlier`, with other numbers, for marigold and v2-large; `depth-only`, without the slopes, for marigold and moge2; and `first`, the recipe of the first test, for v2-large.

Before: depth_nets.py --net NET NAME. Inputs in JOINS_DATA/depth:
  photos/NAME.png       the front, cut out on black; --mm is the size of its pixel in millimetres
  photos/NAME-side.png  build: the tablet from the side at the same scale, cut out on black, front to the right, the same edge up
  photos/NAME-end.png   build: the tablet from its lower or upper edge, front up, the same edge on the left
  scans/NAME.npy        score, fit: height of the scan in millimetres, 0.1 mm per pixel, lying exactly on the photo, minus infinity outside
Output of `build`: JOINS_WORK/depth/relief-NET/. Needs numpy, scipy and opencv, no graphics card.
With outlines from photos expect an error of the shape of about 0.6 mm, not the 0.32 mm of the test, where they came from the scan."""

import argparse
import cv2, numpy as np
from scipy import ndimage as nd
from scipy.fft import dctn, idctn

from common import DATA, WORK

PIXEL, CELL = 0.1, 0.2  # mm: height maps, and the solid body
NETS = ("marigold", "v2-large", "v2-small", "da3", "moge2")
blur = nd.gaussian_filter


def smooth(z, m, s):
    """Gaussian blur that does not look outside the tablet."""
    return blur(np.where(m, z, 0), s) / np.maximum(blur(m * 1.0, s), 1e-6)


def resize(x, shape):
    return cv2.resize(x.astype("f4"), shape[::-1], interpolation=cv2.INTER_AREA).astype("f8")


# ---------- the output of a network ----------
def depth(net, name, shape):
    if net == "plane":
        return np.zeros(shape)
    if net == "brightness":  # lighter = higher, a rival that knows nothing about shape
        return resize(cv2.imread(str(DATA / f"depth/photos/{name}.png"), cv2.IMREAD_GRAYSCALE), shape)
    return resize(np.load(WORK / f"depth/{net}/{name}.npy"), shape)


def slopes(net, name, mask):
    return heights(np.load(WORK / f"depth/{net}/{name}-normals.npy"), mask)


def heights(n, mask):
    """Height in millimetres from the directions of the surface (x to the right, y down, z to the camera): a slope has no unknown scale.
    Poisson equation, solved with cosines."""
    n = n.astype("f4")
    n = np.stack([resize(n[..., k], mask.shape) for k in range(3)], -1)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
    if np.median(n[..., 2][mask]) < 0.5:
        raise SystemExit("these directions do not look at the camera: z must count towards it")
    z = np.maximum(n[..., 2], 0.25)
    p, q = (np.where(mask, -n[..., k] / z, 0) * PIXEL for k in (0, 1))
    f, (h, w) = np.zeros(mask.shape), mask.shape
    px, qy = (p[:, 1:] + p[:, :-1]) / 2, (q[1:] + q[:-1]) / 2
    f[:, :-1] += px
    f[:, 1:] -= px
    f[:-1] += qy
    f[1:] -= qy
    d = (2 * np.cos(np.pi * np.arange(h) / h) - 2)[:, None] + 2 * np.cos(np.pi * np.arange(w) / w) - 2
    d[0, 0] = 1
    f = dctn(f, norm="ortho") / d
    f[0, 0] = 0
    return idctn(f, norm="ortho")


# ---------- recipes: hull = what the outlines allow, m = inside, g = size of a cell in mm ----------
def hollow(z, m, g):
    """How far the surface lies under its own hull by rows and columns. Outlines touch only the ridges and cannot show this."""
    z = smooth(z, m, 1 / g)
    q = np.where(m, z, -np.inf)
    return np.where(m, np.minimum(q.max(1)[:, None], q.max(0)[None]) - z, 0)


def recipe(hull, m, g, small, deep, gain, border):
    """small: the wedges, deep: the hollows, both from the network; gain: millimetres in one unit; border between large and small in mm."""
    return smooth(hull - hollow(gain * deep, m, g), m, border / g) + gain * (small - smooth(small, m, border / g))


def first(hull, m, g, small, deep, gain, border):
    d = gain * (small - smooth(small, m, border / g))
    return smooth(hull, m, border / g) + np.where(d > 0, 0.5 * np.tanh(d / 0.5), d)


# (gain, border). `equal`: 27 pairs tried for each output of each network on the tuning tablets, aim: agreement of the signs minus error of the shape in mm
SETTINGS = {
    "equal": {"marigold": (2.2069, 5), "moge2": (2.1536, 3), "v2-large": (0.073616, 5), "da3": (44.782, 8), "v2-small": (5.4012, 5)},
    "depth-only": {"marigold": (2.5355, 5), "moge2": (2.0401, 3)},
    "earlier": {"marigold": (1.3, 5), "v2-large": (0.07, 5)},
    "first": {"v2-large": (0.10, 3)},
}
SLOPES = ("marigold", "moge2")  # these also give the direction of the surface, and with it millimetres


def in_mm(d, s, m, g):
    """Depth in millimetres, by the slopes of the same network: no scan is needed."""
    inner = nd.distance_transform_edt(m) > 1.5 / g
    a, b = ((z - smooth(z, m, 3 / g))[inner] for z in (d, s))
    return d * max((a * b).sum() / (a * a).sum(), 0)


def maps(net, name, mask, settings="equal"):
    d = depth(net, name, mask.shape)
    if net not in SLOPES:
        return dict(small=d, deep=d)
    s = slopes(net, name, mask)
    d = in_mm(d, s, mask, PIXEL)
    return dict(small=d if settings == "depth-only" else s, deep=d)


def maker(net, settings="equal"):
    gain, border = SETTINGS[settings][net]
    how = first if settings == "first" else recipe
    if settings == "earlier" and net in SLOPES:  # it found the millimetres on the coarser cells of the body
        return lambda hull, m, g, small, deep: how(hull, m, g, small, in_mm(deep, small, m, g), gain, border)
    return lambda hull, m, g, small, deep: how(hull, m, g, small, deep, gain, border)


def body(mask, rows, cols, thick, make, **D):
    """Height of the front, read off a solid body with cells of 0.2 mm. rows, cols: the highest point of every row and column, 0 = the highest of all."""
    h, w = mask.shape
    n = [round(v / CELL) + 4 for v in (w * PIXEL, h * PIXEL, thick)]
    cells = lambda im, u, v, mode="constant": np.pad(cv2.resize(np.ascontiguousarray(im), (v, u), interpolation=cv2.INTER_AREA), 2, mode=mode)
    z = (np.arange(round(thick / 0.05)) + 0.5) * 0.05
    side = lambda top, k: cells((z[None] >= np.where(np.isfinite(top), -top, 1e9)[:, None]).astype("u1"), n[k] - 4, n[2] - 4) > 0
    inside = (cells(mask.T.astype("u1"), n[0] - 4, n[1] - 4) > 0)[:, :, None] & side(cols, 0)[:, None, :] & side(rows, 1)[None]
    field = np.full(n, 99.0, "f4")  # millimetres to the surface, more than 0 inside
    for axis in range(3):
        at = (np.arange(n[axis]) + 0.5) * CELL
        at = at.reshape([-1 if k == axis else 1 for k in range(3)])
        some = inside.any(axis)
        for sign in (1, -1):
            if sign > 0:
                top = (n[axis] - np.argmax(np.flip(inside, axis), axis)) * CELL
            else:
                top = -np.argmax(inside, axis) * CELL
            if (axis, sign) == (2, -1):  # the front: here the network speaks
                m = some
                core = nd.binary_erosion(m, iterations=round(0.8 / CELL))  # at the rim a network falls into the background
                near = tuple(nd.distance_transform_edt(~core, return_distances=False, return_indices=True))
                D = {k: cells(v.T.astype("f4"), n[0] - 4, n[1] - 4, "edge").astype("f8")[near] for k, v in D.items()}
                top = make(np.where(m, top, 0), m, CELL, **D)
            field = np.minimum(field, np.expand_dims(np.where(some, top, -99), axis) - sign * at)
    field = np.pad(blur(np.maximum(field, -3), 0.7), 1, constant_values=-3)[1:-1, 1:-1, 1:-1]
    solid = field > 0
    first, some = np.argmax(solid, 2), solid.any(2)
    k = np.clip(first, 1, None)
    a, b = (np.take_along_axis(field, (k - j)[..., None], 2)[..., 0] for j in (0, 1))
    top = np.where(some, -(k + 0.5 - np.clip(a / np.maximum(a - b, 1e-6), 0, 1)) * CELL, np.nan)
    top = top[tuple(nd.distance_transform_edt(~some, return_distances=False, return_indices=True))]
    return np.where(mask, cv2.resize(top[2:-2, 2:-2].T.astype("f4"), (w, h), interpolation=cv2.INTER_LINEAR), -np.inf).astype("f8")


# ---------- against a scan ----------
def scan(name):
    """(height without single wrong points, inside). A point more than 0.25 mm off the median of its 5 x 5 neighbours is replaced by it, about 1%."""
    raw = np.load(DATA / f"depth/scans/{name}.npy").astype("f8")
    m = np.isfinite(raw)
    z = np.where(m, raw, np.median(raw[m]))
    middle = nd.median_filter(z, 5)
    return np.where(m, np.where(np.abs(z - middle) > 0.25, middle, z), -np.inf), m, np.where(m, raw, -np.inf)


def gentle(T, m):
    """Points where the surface looks at the camera: slope under 60 degrees."""
    a, b = np.gradient(np.where(m, T, np.nan), PIXEL)
    return m & (np.hypot(a, b) < 1.73)


def fine(Z, m):
    """The relief of the signs: height minus its blur of 1.5 mm, at least 2 mm from the edge."""
    z = np.where(m, Z, 0)
    return (z - smooth(z, m, 15))[nd.distance_transform_edt(m) > 20]


def measure(Z, T, m):
    """shape: median error in mm after a common shift. pattern: correlation of the fine relief, 1 = the same signs. depth: how deep it is, 1 = as in the scan."""
    d = (Z - T)[gentle(T, m)]
    a, b = fine(T, m), fine(Z, m)
    r = float(np.corrcoef(a, b)[0, 1]) if b.std() > 1e-9 else 0.0
    return dict(shape=float(np.median(np.abs(d - np.median(d)))), pattern=r, depth=float(b.std() / a.std()))


def fit(o, T, m, raw):
    """Best height = a * output + b for this scan, with little weight for outliers. pattern_raw: the pattern against the scan before cleaning."""
    ok = gentle(T, m)
    A, y, w = np.c_[o[ok], np.ones(ok.sum())], T[ok], np.ones(ok.sum())
    for _ in range(15):
        c = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]
        w = 1 / np.sqrt(np.maximum(np.abs(y - A @ c), 0.1))
    Z = np.where(m, c[0] * o + c[1] if c[0] > 0 else np.median(y), -np.inf)
    return dict(measure(Z, T, m), shape=float(np.median(np.abs(Z - T)[ok])), pattern_raw=measure(Z, raw, m)["pattern"])


# ---------- commands ----------
def from_scan(name, net, control=None, other=None, settings="equal"):
    """Controls: `outlines` without a network, `stranger` with the network's answer for another tablet, `mirror` with its answer turned left to right."""
    T, m, raw = scan(name)
    top, D = T[m].max(), {}
    if control != "outlines":
        D = maps(net, other if control == "stranger" else name, m, settings)
    if control == "mirror":
        D = {k: v[:, ::-1] for k, v in D.items()}
    make = maker(net, settings) if D else lambda hull, m, g: hull
    Z = body(m, T.max(1) - top, T.max(0) - top, min(top - T[m].min() + 1, 60), make, **D)
    return dict(measure(Z, T, m), pattern_raw=measure(Z, raw, m)["pattern"])


def reach(path, across, length, mm):
    """How far the front reaches in every row (side view) or column (end view), 0 = the farthest."""
    im = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if im is None:
        raise SystemExit(f"cannot read {path}: `build` needs the side and the end view")
    m = nd.binary_opening(im > 20, iterations=2)
    m = m[:, ::-1] if across else m.T  # the front comes first in every line
    m = m[np.flatnonzero(m.any(1))[0] : np.flatnonzero(m.any(1))[-1] + 1]
    x = -np.where(m.any(1), np.argmax(m, 1), m.shape[1]) * mm
    x = np.interp(np.linspace(0, len(x) - 1, length), np.arange(len(x)), x)
    thick = np.ptp(np.flatnonzero(m.any(0))) * mm
    return x - x.max(), thick


def build(name, net, mm, settings="equal"):
    P = DATA / "depth/photos"
    im = cv2.imread(str(P / f"{name}.png"), cv2.IMREAD_GRAYSCALE)
    if im is None:
        raise SystemExit(f"cannot read {P / name}.png")
    shape = tuple(round(s * mm / PIXEL) for s in im.shape)
    m = nd.binary_fill_holes(nd.binary_opening(resize(im > 20, shape) > 0.5, iterations=2))
    rows, a = reach(P / f"{name}-side.png", True, np.ptp(np.flatnonzero(m.any(1))) + 1, mm)
    cols, b = reach(P / f"{name}-end.png", False, np.ptp(np.flatnonzero(m.any(0))) + 1, mm)
    full = lambda x, some: np.interp(np.arange(len(some)), np.flatnonzero(some)[0] + np.arange(len(x)), x)
    Z = body(m, full(rows, m.any(1)), full(cols, m.any(0)), max(a, b) + 1, maker(net, settings), **maps(net, name, m, settings))
    out = WORK / f"depth/relief-{net}"
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / f"{name}.npy", Z.astype("f4"))
    k = np.full(shape, -1)
    k[m] = np.arange(m.sum())
    y, x = np.nonzero(m)
    quads = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
    with open(out / f"{name}.obj", "w") as f:
        f.writelines(f"v {u * PIXEL:.2f} {-v * PIXEL:.2f} {z:.3f}\n" for v, u, z in zip(y, x, Z[m]))
        f.writelines("f " + " ".join(str(i + 1) for i in q) + "\n" for q in quads[(quads >= 0).all(1)])
    print("written:", out / f"{name}.obj")


def show(rows):
    keys = list(rows[0][1])
    print("name".ljust(20), *(k.rjust(11) for k in keys))
    for n, r in rows + [("mean", {k: np.mean([r[k] for _, r in rows]) for k in keys})] * (len(rows) > 1):
        print(n.ljust(20), *(f"{r[k]:11.3f}" for k in keys))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("build", "score", "fit"))
    ap.add_argument("names", nargs="+")
    ap.add_argument("--net", default="marigold", choices=(*NETS, "plane", "brightness"), help="plane and brightness: only for `fit`")
    ap.add_argument("--control", choices=("outlines", "stranger", "mirror"), help="for `score`; the stranger is the next tablet of the list")
    ap.add_argument("--settings", default="equal", choices=SETTINGS)
    ap.add_argument("--mm", type=float, default=0.05, help="size of a photo pixel in millimetres")
    a = ap.parse_args()
    if a.what != "fit" and a.net not in SETTINGS[a.settings]:
        raise SystemExit(f"there is no recipe `{a.settings}` for {a.net}, only for {', '.join(SETTINGS[a.settings])}")
    if a.control == "stranger" and len(set(a.names)) < 2:
        raise SystemExit("the stranger needs at least two different names")
    if a.what == "build":
        for name in a.names:
            build(name, a.net, a.mm, a.settings)
    elif a.what == "score":
        after = dict(zip(a.names, a.names[1:] + a.names[:1]))
        show([(name, from_scan(name, a.net, a.control, after[name], a.settings)) for name in a.names])
    else:
        for kind in ("depth", "normals"):
            rows = []
            for name in a.names:
                T, m, raw = scan(name)
                file = WORK / f"depth/{a.net}/{name}{'-normals' * (kind == 'normals')}.npy"
                if file.exists() or kind == "depth" and a.net in ("plane", "brightness"):
                    rows.append((name, fit(depth(a.net, name, T.shape) if kind == "depth" else slopes(a.net, name, m), T, m, raw)))
            if rows:
                print(f"\n{a.net}, {kind}")
                show(rows)
