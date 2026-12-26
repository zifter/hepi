"""S6: lays a photo of the front of a tablet over a 3D scan of the same tablet, so that a network's answer to the photo can be measured.

  photo_on_scan.py NAME --photo PHOTO.jpg --scan SCAN.ply

PHOTO is a photo as CDLI shows it: all sides of the tablet on black. SCAN is a mesh of HeiCuBeDa in millimetres. Neither is in this repository.
Output in JOINS_DATA/depth: photos/NAME.png, the front cut out on black, and scans/NAME.npy, the height of the scan in millimetres on the same grid,
0.1 mm per pixel (the photo has 20 pixels per mm). Next: depth_nets.py, then relief.py score.

How: the scan is lit from several directions and turned in steps of 3 degrees, and the best agreement with the two largest pieces of the photo is
refined by an affine transform. No network takes part. The printed `fit` is the correlation of the two pictures; in S6 a tablet counts from 0.6, and
somebody looks at JOINS_WORK/depth/fit-NAME.png, the photo beside the lit scan. Badly broken tablets fall below 0.6 more often.
Needs numpy, scipy and opencv, no graphics card."""

import argparse
import cv2, numpy as np
from scipy import ndimage as nd

from common import DATA, WORK

PIXEL = 0.1  # mm
FAR = -999.0
LIGHTS = ((-0.6, 0, 0.7), (-0.5, -0.5, 0.7), (-0.5, 0.5, 0.7), (0, -0.6, 0.7), (0, 0.6, 0.7), (0.5, -0.5, 0.7), (0.6, 0, 0.7))
TYPES = dict(char="i1", int8="i1", uchar="u1", uint8="u1", short="<i2", int16="<i2", ushort="<u2", uint16="<u2")
TYPES |= dict(int="<i4", int32="<i4", uint="<u4", uint32="<u4", float="<f4", float32="<f4", double="<f8", float64="<f8")
blur = nd.gaussian_filter


def read_ply(path):
    """Points and triangles of a binary little-endian PLY. Lists must have the same length in every line of the file, as in HeiCuBeDa."""
    with open(path, "rb") as f:
        parts, line = [], b""
        while line != b"end_header":
            line = f.readline()
            if not line:
                raise SystemExit(f"{path}: not a PLY file")
            line = line.strip()
            w = line.decode("latin1").split()
            if w[:1] == ["format"] and w[1] != "binary_little_endian":
                raise SystemExit(f"{path}: only binary little-endian PLY")
            if w[:1] == ["element"]:
                parts.append((w[1], int(w[2]), []))
            elif w[:1] == ["property"]:
                parts[-1][2].append(w[1:])
        got = {}
        for name, n, columns in parts:
            start, kind = f.tell(), []
            for c in columns:
                if c[0] == "list":  # its length stands before it; read it from the first line
                    f.seek(start + np.dtype(kind).itemsize)
                    kind += [(c[3] + "_n", TYPES[c[1]]), (c[3], TYPES[c[2]], (int(np.fromfile(f, TYPES[c[1]], 1)[0]),))]
                else:
                    kind.append((c[1], TYPES[c[0]]))
            f.seek(start)
            got[name] = np.fromfile(f, np.dtype(kind), n)
            if len(got[name]) < n or any((got[name][k] != got[name][k][0]).any() for k in got[name].dtype.names if k.endswith("_n") and n):
                raise SystemExit(f"{path}: cut short, or its lists differ in length")
            if name == "face":
                break
    v, face = got["vertex"], got["face"]
    k = next(k for k in face.dtype.names if k.startswith("vert") and not k.endswith("_n"))
    return np.c_[v["x"], v["y"], v["z"]].astype("f8"), face[k].astype("i8")


def upright(X, F):
    """Turn the mesh: z is the direction most of the surface looks at, x and y the sides of the tablet."""
    X = X - X.mean(0)
    a, b, c = X[F[:, 0]], X[F[:, 1]], X[F[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    middle = ((a + b + c) / 3 * area[:, None]).sum(0) / area.sum()
    spread = np.einsum("ni,nj,n->ij", n, n, 1 / (2 * area + 1e-12))
    z = np.linalg.eigh(spread)[1][:, 2]
    flat = np.eye(3) - np.outer(z, z)
    y = np.linalg.eigh(flat @ spread @ flat)[1][:, 2]
    return (X - middle) @ np.c_[np.cross(y, z), y, z]


def heights(X, F, sign):
    """Height map of one side, minus infinity outside, small holes closed. First axis x, second axis y."""
    low = X.min(0) - 1
    shape = tuple(np.ceil((X.max(0) + 1 - low) / PIXEL).astype(int)[:2])
    T = X[F]
    P = np.concatenate([X, T.mean(1), (T[:, 0] + T[:, 1]) / 2, (T[:, 1] + T[:, 2]) / 2, (T[:, 0] + T[:, 2]) / 2])
    at = ((P[:, :2] - low[:2]) / PIXEL).astype(int)
    h = np.full(shape[0] * shape[1], -np.inf)
    np.maximum.at(h, at[:, 0] * shape[1] + at[:, 1], sign * P[:, 2])
    h = h.reshape(shape)
    empty = np.isinf(h)
    hole = nd.binary_fill_holes(nd.binary_closing(np.pad(~empty, 6), iterations=3))[6:-6, 6:-6] & empty
    if hole.any():
        near = nd.distance_transform_edt(empty, return_distances=False, return_indices=True)
        h[hole] = h[tuple(k[hole] for k in near)]
    return h


def lit(h, light):
    """The height map as a matt surface under one lamp."""
    some = np.isfinite(h)
    near = nd.distance_transform_edt(~some, return_distances=False, return_indices=True)
    a, b = np.gradient(np.where(some, h, 0)[tuple(near)], PIXEL)
    n = np.stack([-a, -b, np.ones_like(a)]) / np.sqrt(1 + a**2 + b**2)
    return np.where(some, 0.12 + 0.88 * np.clip(np.tensordot(np.array(light) / np.linalg.norm(light), n, 1), 0, 1), 0)


def detail(im, m, fine=1.2, coarse=6):
    """What is compared: the picture without its slow changes of light, away from the edge."""
    inner = nd.binary_erosion(m, iterations=12)
    x = np.where(inner, blur(im, fine) - blur(im, coarse), 0)
    return (np.clip(x / (x[inner].std() + 1e-9), -3, 3) * inner).astype("f4")


def pieces(im):
    """The two largest pieces on the black photo: (where, inside). A card of exact middle grey is not a piece."""
    light = cv2.GaussianBlur(im.max(2), (0, 0), 2)
    card = nd.binary_opening(np.abs(im.astype(int) - 128).max(2) < 6, iterations=4)
    label, n = nd.label(nd.binary_opening((light > 45) & ~card, iterations=3))
    size = nd.sum(label > 0, label, range(1, n + 1))
    found = [(int(s), at, k + 1) for k, (at, s) in enumerate(zip(nd.find_objects(label), size)) if s > 8000]
    return [(at, nd.binary_fill_holes(label[at] == k)) for _, at, k in sorted(found, key=lambda x: -x[0])[:2]]


def middle(im, d, value):
    a, b = d - im.shape[0], d - im.shape[1]
    return cv2.copyMakeBorder(im, a // 2, a - a // 2, b // 2, b - b // 2, cv2.BORDER_CONSTANT, value=value)


def search(im, X, F):
    """Best agreement over the pieces of the photo, the two sides of the scan, the turns, the lamps and all shifts."""
    half = lambda A: cv2.resize(A, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    side = np.ptp(X, axis=0)[:2]
    best = None
    for at, M in pieces(im):
        photo = cv2.cvtColor(im[at], cv2.COLOR_BGR2GRAY) * M
        if M.shape[0] < 0.8 * M.shape[1] * side.min() / side.max():
            continue  # an edge of the tablet, not its front
        for sign in (1, -1):
            h = heights(X, F, sign)
            h = np.swapaxes(h if sign > 0 else h[::-1], 0, 1)[::-1]  # as the viewer sees it: x to the right, y down
            y, x = np.nonzero(np.isfinite(h))
            h = h[y.min() : y.max() + 1, x.min() : x.max() + 1]
            some = np.isfinite(h)
            scale = np.sqrt(M.sum() / some.sum())  # pixels of the photo for one of the scan
            d = int(np.hypot(*h.shape)) + 60
            size = (round(M.shape[1] / scale), round(M.shape[0] / scale))
            I = middle(cv2.resize(photo.astype("f4"), size, interpolation=cv2.INTER_AREA), d, 0)
            inside = middle(cv2.resize(M.astype("u1"), size), d, 0) > 0
            H = middle(np.where(some, h, FAR).astype("f4"), d, FAR)
            T = half(detail(I, inside, 2, 10))
            wave = np.fft.rfft2(T)
            for turn in range(0, 360, 3):
                R = cv2.getRotationMatrix2D((d / 2, d / 2), turn, 1)
                r = cv2.warpAffine(H, R, (d, d), flags=cv2.INTER_NEAREST, borderValue=FAR)
                z = np.where(r > -900, r, -np.inf)
                for light in LIGHTS[:4] if turn % 6 else LIGHTS:
                    S = half(detail(lit(z, light), r > -900, 2, 10))
                    c = np.fft.irfft2(wave * np.conj(np.fft.rfft2(S)), T.shape) / np.sqrt((T**2).sum() * (S**2).sum())
                    c[20:-20] = -1
                    c[:, 20:-20] = -1  # shifts of up to 4 mm
                    j = np.unravel_index(c.argmax(), c.shape)
                    if best is None or c[j] > best[0]:
                        best = (float(c[j]), light, j, z, I, inside, at, M)
    if best is None:
        raise SystemExit("no piece of the photo looks like the front of this tablet")
    return best[1:]


def lay(im, X, F):
    """(fit, photo with 20 pixels per mm, height of the scan on it at 10, the lamp). X: from upright()."""
    light, j, z, I, inside, at, M = search(im, X, F)
    d = z.shape[0]
    H = np.where(np.isfinite(z), z, FAR).astype("f4")
    shift = [(j[k] if j[k] < d // 4 else j[k] - d // 2) * 2 for k in (1, 0)]
    W = np.array([[1, 0, -shift[0]], [0, 1, -shift[1]]], "f4")
    a, b = detail(I, inside), detail(lit(np.where(H > -900, H, -np.inf), light), H > -900)
    for how, size in ((cv2.MOTION_EUCLIDEAN, 11), (cv2.MOTION_AFFINE, 5)):
        fit, W = cv2.findTransformECC(a, b, W, how, (3, 400, 1e-6), None, size)
    y, x = np.nonzero(inside)
    cut = (slice(y.min(), y.max() + 1), slice(x.min(), x.max() + 1))
    out = cv2.warpAffine(H, W, (d, d), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderValue=FAR)[cut]
    h, w = out.shape
    m = cv2.resize(M.astype("u1"), (w, h)) > 0
    photo = cv2.resize(im[at] * M[..., None].astype("u1"), (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)
    return float(fit), photo, np.where(m & (out > -900), out, -np.inf).astype("f4"), light


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name")
    ap.add_argument("--photo", required=True)
    ap.add_argument("--scan", required=True)
    a = ap.parse_args()
    im = cv2.imread(a.photo)
    if im is None:
        raise SystemExit(f"cannot read {a.photo}")
    X, F = read_ply(a.scan)
    fit, photo, Z, light = lay(im, upright(X, F), F)
    for folder in (DATA / "depth/photos", DATA / "depth/scans", WORK / "depth"):
        folder.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(DATA / f"depth/photos/{a.name}.png"), photo)
    np.save(DATA / f"depth/scans/{a.name}.npy", Z)
    beside = cv2.cvtColor((lit(Z, light) * 255).clip(0, 255).astype("u1"), cv2.COLOR_GRAY2BGR)
    look = WORK / f"depth/fit-{a.name}.png"
    cv2.imwrite(str(look), np.hstack([cv2.resize(photo, Z.shape[::-1], interpolation=cv2.INTER_AREA), beside]))
    print(f"{a.name}: fit {fit:.3f}, look at {look}")
