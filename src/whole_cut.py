"""S8: nearly whole tablets are broken by the computer, and each piece is measured the way a person with the piece in hand could measure it.

pieces(surface, name, noise) -> one dict for each piece: the clues (`simple`, `edges`, `volume`) and the answers (W, H, u, v).
surface: two height maps on a grid of 1 mm, front and back, see whole_size.py. noise: None, "soft", "hard" or "edges"
(each side of the piece is named wrongly in 10% of the cases: an old rim taken for a break, or a break for an old rim).

The program that measures sees a turned piece. It is told which rim is old and which side is broken, and the direction of the lines of writing with an
error of 5 degrees. It is not told which side is the front."""

import zlib
import numpy as np
from scipy import ndimage as nd

PIECES = 12
SIDES = np.array([[-1, 0], [1, 0], [0, -1], [0, 1]], float)  # left, right, bottom, top
FROM_RIM = ((0, 3), (3, 6), (6, 10), (10, 15), (15, 22))  # mm


def field(r, shape, s):
    """Smooth random waves with a root mean square of 1. s: the width of the blur in mm."""
    p = int(4 * s) + 1
    w = r.normal(size=(shape[0] + 2 * p, shape[1] + 2 * p))
    return nd.gaussian_filter(w, s, mode="constant")[p:-p, p:-p] * 2 * s * np.sqrt(np.pi)


def surface(z):
    """The saved maps with the old rim and its direction outwards."""
    full = z["full"]
    g = nd.gaussian_filter(np.pad(full, 6).astype(float), 2)
    n = -np.stack(np.gradient(g), -1)[6:-6, 6:-6]
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    return dict(top=z["top"].astype(float), bot=z["bot"].astype(float), full=full, rim=full & ~nd.binary_erosion(full), n=n, dim=z["dim"])


# ---------- breaking ----------
def cut(T, r):
    """One piece: its front, its back, its old rim, or None. Uneven slanting breaks, with up to 2.5 mm chipped off each face along them."""
    full = T["full"]
    A = full.sum()
    I = np.argwhere(full)
    thick = np.nanmedian(T["top"] - T["bot"])
    most = min(4000, 0.6 * A)
    least = min(300, 0.5 * most)
    area = np.exp(r.uniform(np.log(least), np.log(most)))  # in mm2, not as a share: a share would give the size away
    k = max(2, round(A / area))
    bend = np.stack([4 * field(r, full.shape, 5) + 1.5 * field(r, full.shape, 1.2) for _ in "xy"], -1)
    C = I + bend[full]
    Z = I[r.choice(len(I), k, replace=False)].astype(float)
    for _ in range(2):  # pieces of more even size
        lab = ((I[:, None] - Z[None]) ** 2).sum(2).argmin(1)
        Z = np.array([I[lab == q].mean(0) if (lab == q).any() else Z[q] for q in range(k)])
    slant = r.normal(0, 0.2 * thick, (k, 2))
    q = r.integers(k)
    face, whole = [], []
    for s in (0.5, -0.5):
        lab = ((C[:, None] - (Z + s * slant)[None]) ** 2).sum(2).argmin(1)
        M = np.zeros(full.shape, bool)
        M[full] = lab == q
        l, c = nd.label(M)
        if c == 0:
            return None
        M = l == 1 + np.argmax(nd.sum(M, l, range(1, c + 1)))
        d = nd.distance_transform_edt(M | ~full)  # to the break; the old rim is no break
        whole.append(M)
        face.append(M & (d > np.clip(1.25 + 0.8 * field(r, full.shape, 2), 0, 2.5)))
    return face[0], face[1], T["rim"] & (whole[0] | whole[1])


# ---------- the errors of a model made from photos ----------
def quad(P, z):
    """z = c0 + gx x + gy y + cxx x2/2 + cyy y2/2 + cxy xy, fitted three times, each time without the outliers. -> (six numbers, spread)"""
    X = np.c_[np.ones(len(P)), P, P[:, 0] ** 2 / 2, P[:, 1] ** 2 / 2, P[:, 0] * P[:, 1]]
    k = np.ones(len(z), bool)
    for _ in range(3):
        b = np.linalg.lstsq(X[k], z[k], rcond=None)[0]
        e = z - X @ b
        s = np.median(np.abs(e[k])) * 1.48 + 1e-6
        k = np.abs(e) < 3 * s
    return b, s


def bulge(m, z):
    """How one face is curved, along x, along y, crosswise."""
    P = np.argwhere(m) + 0.5
    return quad(P - P.mean(0), z[m])[0][3:]


def spoil(r, top, bot, mf, mb, kind, usual):
    """soft: 0.3 to 0.6 mm of waves on each face. hard: 0.5 to 1.0 mm, half of it a tilt and a bowl as wide as the piece, a third shared by both faces, and
    the true curve of a face pulled towards the usual one of the tuning tablets. Both: the distance of the faces is wrong by 8%."""
    sh = top.shape
    if kind == "soft":
        s = r.uniform(0.3, 0.6)
        f = lambda: s * (field(r, sh, 5) + field(r, sh, 1.5)) / np.sqrt(2)
        a, b = f(), f()
    else:
        s = r.uniform(0.5, 1.0)
        u = mf | mb
        X = np.indices(sh).transpose(1, 2, 0) - np.argwhere(u).mean(0)
        X = X / X[u].std(0)

        def f():
            c = r.normal(size=5)
            w = c[0] * X[..., 0] + c[1] * X[..., 1] + c[2] * X[..., 0] * X[..., 1] + (c[3] * (X[..., 0] ** 2 - 1) + c[4] * (X[..., 1] ** 2 - 1))
            return np.sqrt(0.5 / 5) * w + np.sqrt(0.3) * field(r, sh, 5) + np.sqrt(0.2) * field(r, sh, 1.5)

        g = f()
        a, b = (s * (np.sqrt(0.3) * g + np.sqrt(0.7) * f()) for _ in "ab")
        o = []
        for m, z, c in ((mf, top, usual["top"]), (mb, bot, usual["bot"])):
            d = (r.uniform() - 1) * (bulge(m, z) - c)
            Y = np.indices(sh).transpose(1, 2, 0) + 0.5 - (np.argwhere(m) + 0.5).mean(0)
            w = d[0] * Y[..., 0] ** 2 / 2 + d[1] * Y[..., 1] ** 2 / 2 + d[2] * Y[..., 0] * Y[..., 1]
            o.append(w - w[m].mean())
        a, b = a + o[0], b + o[1]
    return top + a, bot + b - 0.08 * r.normal() * np.median((top - bot)[mf & mb])


# ---------- measuring ----------
def turn(r):
    q, u = np.linalg.qr(r.normal(size=(3, 3)))
    q = q * np.sign(np.diag(u))
    return q * np.sign(np.linalg.det(q))


def plane(P):
    return np.linalg.lstsq(np.c_[P[:, :2], np.ones(len(P))], P[:, 2], rcond=None)[0]


def one(T, r, noise, usual):
    c = cut(T, r)
    if c is None:
        return None
    mf, mb, rim = c
    top, bot = T["top"], T["bot"]
    mf, mb = mf & np.isfinite(top), mb & np.isfinite(bot)
    both, uni = mf & mb, mf | mb
    if mf.sum() < 150 or mb.sum() < 150 or both.sum() < 100:
        return None
    if noise in ("soft", "hard"):
        top, bot = spoil(r, top, bot, mf, mb, noise, usual)
    points = lambda m, z: np.c_[np.argwhere(m) + 0.5, z[m]]
    middle = np.nanmean(np.where(np.isfinite(top + bot), top + bot, np.nan)) / 2  # the height of the rim; hardly matters, see the code review
    F, B, E = points(mf, top), points(mb, bot), points(rim, middle * np.ones_like(top))
    en = np.c_[T["n"][rim], np.zeros(len(E))]
    W, H = T["dim"][:2]
    cen = np.argwhere(uni).mean(0) + 0.5
    # turn it over in half of the cases, then turn it in space
    flip = r.random() < 0.5
    Q = turn(r)
    along, up, out = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
    if flip:
        up, out = -up, -out
    a = np.deg2rad(r.normal(0, 5))
    along = np.cos(a) * along + np.sin(a) * up
    F, B, E, en, along, out = F @ Q, B @ Q, E @ Q, en @ Q, along @ Q, out @ Q
    if flip:
        F, B = B, F
    # from here on only what the reader sees: the axis through the piece is found from the two faces
    P0 = np.r_[F, B].mean(0)

    def axes(z):
        x = along - z * (along @ z)
        x /= np.linalg.norm(x)
        return np.c_[x, np.cross(z, x), z]

    z = out
    for _ in range(4):
        M = axes(z)
        p, q = plane((F - P0) @ M), plane((B - P0) @ M)
        n = np.array([-(p[0] + q[0]) / 2, -(p[1] + q[1]) / 2, 1.0])
        z = M @ (n / np.linalg.norm(n))
    M = axes(z)
    f, b, e, en = (F - P0) @ M, (B - P0) @ M, (E - P0) @ M, en @ M
    c0 = np.unique(np.r_[f, b][:, :2].round(), axis=0).mean(0)
    for v in (f, b, e):
        v[:, :2] -= c0
    al = np.r_[f[:, :2], b[:, :2], e[:, :2]]
    ext, lo = np.ptp(al, 0), al.min(0)
    cell = lambda v: np.floor((v[:, :2] - lo) / 2).astype(int)  # 2 mm
    s = cell(al).max(0) + 1

    def mean(v):
        i = cell(v)[:, 0] * s[1] + cell(v)[:, 1]
        n = np.bincount(i, minlength=s[0] * s[1])
        return np.where(n > 0, np.bincount(i, v[:, 2], s[0] * s[1]) / np.maximum(n, 1), np.nan)

    t = mean(f) - mean(b)
    G = (np.argwhere(np.ones(s, bool)) + 0.5) * 2 + lo
    k = np.isfinite(t)
    t, G = t[k], G[k]
    if len(t) < 25:
        return None
    t0, t95 = np.median(t), np.percentile(t, 95)
    simple = [np.log(max(t0, 1)), np.log(max(t95, 1)), np.log((len(f) + len(b)) / 2), np.log(ext[0]), np.log(ext[1])]
    edges, profile, seen = [], [], 0
    for D in SIDES:
        on = (en[:, :2] @ D) > np.cos(np.pi / 4)
        wrong = noise == "edges" and r.random() < 0.1
        if wrong and on.sum() < 5:  # a break taken for an old rim
            seen += 1
            edges += [15, (al @ D).max()]
            profile += [np.nan] * 5
            continue
        if on.sum() < 5 or wrong:
            edges += [0, np.nan]
            profile += [np.nan] * 5
            continue
        dist = np.percentile(e[on, :2] @ D, 90)
        seen += 1
        edges += [on.sum(), dist]
        v = dist - G @ D
        profile += [np.median(t[q]) / t95 if (q := (v >= near) & (v < far)).sum() >= 3 else np.nan for near, far in FROM_RIM]
    edges.append(seen)
    (q, sq), (qf, sf), (qb, sb) = quad(G, t), quad(f[:, :2], f[:, 2]), quad(b[:, :2], b[:, 2])
    h = np.clip((G - lo) / ext * 3, 0, 2.999).astype(int)
    zones = [np.median(t[j]) / t95 if (j := (h[:, 0] == i) & (h[:, 1] == l)).sum() >= 3 else np.nan for i in range(3) for l in range(3)]
    thickest = [np.clip(-q[1 + i] / q[3 + i], -80, 80) if q[3 + i] < -1e-4 else np.nan for i in (0, 1)]
    volume = [*q[1:3], *(q[3:] * 10), *(qf[3:] * 10), *(-qb[3:] * 10), *(q[1:3] / t0 * 10), *thickest, t95 / t0, sq, sf, sb, *zones, *profile]
    v = cen[1] / H
    return dict(simple=simple, edges=edges, volume=volume, W=W, H=H, u=cen[0] / W, v=1 - v if flip else v, ex=ext[0], ey=ext[1], seen=seen, area=uni.sum() / 100, share=uni.sum() / T["full"].sum(), t=t0, mask=uni)


def pieces(T, name, noise=None, usual=None):
    out = []
    for i in range(PIECES):
        for again in range(20):
            x = one(T, np.random.default_rng([zlib.crc32(name.encode()), i, again]), noise, usual)
            if x:
                out.append(x)
                break
    return out


def usual_bulge(tablets):
    """The usual curve of each face. tablets: [(name, surface)] of the tuning tablets only."""
    q = {"top": [], "bot": []}
    for name, T in tablets:
        for i in range(4):
            c = cut(T, np.random.default_rng([7, zlib.crc32(name.encode()), i]))
            if c is None:
                continue
            for k, m in zip(("top", "bot"), c):
                m = m & np.isfinite(T[k])
                if m.sum() > 150:
                    q[k].append(bulge(m, T[k]))
    return {k: np.median(v, 0).tolist() for k, v in q.items()}
