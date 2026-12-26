"""S7: are tablets from one spot of the dig alike in size? Counted from the CDLI catalogue alone -> work/results/S7.csv, S7-ranks.csv, S7-halves.csv.

Usage: same_lot.py, after fetch.py text --only cdli. Under a minute. The tables hold no numbers of tablets and no sizes.

Lot: the main field number, W 9656,gs -> 9656. Spot: lots that the catalogue itself ties, by "Fundstelle wie W ...", "same locus as W ...", "s. W ..." or by
the same square with the same remark, word for word. Layer: period, genre, museum and publication; everything is compared inside one layer.
For a tablet i, another one j of its lot and a stranger k from another spot: the share of k that are further from i than j is. 0.5 is a coin toss.
Distance: natural logarithms of thickness, width and height, each divided by its spread inside the layers. Mean over tablets, then lots, then spots.

Rules that the plan did not spell out: a square written with "?" is no square, a museum number without a digit is no number, and the limits on the strangers
(five from four spots, a quarter of the weight for one spot) are set before the strangers are filtered by area. The code reviewer found the last one, and that
museum numbers with different letters (IM 1,a and IM 1,b) count as two. Both were counted the strict way too, after the result: "strict ..." in S7.csv."""

import collections, csv, hashlib, re
import numpy as np
from common import DATA, RESULTS

csv.field_size_limit(10**8)
Bag = collections.defaultdict
SAME = r"(?:Fundstelle wie|same locus as|(?:^|; ?)s\.) W ?0*(\d+)|wie 0*(\d{4,5})"
GENERAL = {"Hoffüllung", "im Schutt", "in Schicht III", "Schutt", "Oberfläche"}  # remarks that name no spot
MAYBE = r"(möglicherweise|vielleicht|wohl|possibl|perhaps|probabl).{0,60}(join|zusammen|\+)|(join|gehört).{0,40}(möglicherweise|vielleicht|\?)"
CAP, STRANGERS, SPOTS, CLOSE = 0.25, 5, 4, 3  # largest weight of one spot; fewest strangers and spots of strangers; "neighbouring" museum numbers


# ---------- the tablets ----------
def size(s):
    return float(s) if re.fullmatch(r"\s*\d+(\.\d+)?\s*", s or "") and float(s) > 0 else None


def read():
    """(tablets of Uruk with a field number, tablets of Nuzi with a room). All three sizes must be there."""
    uruk, nuzi, seen, up, spot = [], [], set(), {}, Bag(set)

    def root(x):
        while up.setdefault(x, x) != x:
            up[x] = up[up[x]]
            x = up[x]
        return x

    for r in csv.DictReader(open(DATA / "cdli/cdli_cat.csv", encoding="utf8", errors="replace")):
        site = re.sub(r"\(.*", "", r["provenience"] or "").strip()
        clean = lambda k: re.sub(r"\s+", " ", r[k] or "").strip()
        no, room = r["excavation_no"] or "", clean("findspot_square").lower()
        m = re.match(r"W ?0*(\d+)", no)
        if site == "Uruk" and m:
            lot = "W" + m[1]
            for z in re.finditer(SAME, (r["author_remarks"] or "") + "; " + (r["findspot_remarks"] or "")):
                up[root(lot)] = root("W" + (z[1] or z[2]))
            square, remark = clean("findspot_square"), re.sub(r"\s*//.*|\s+", " ", r["findspot_remarks"] or "").strip()
            if square and "?" not in square and remark and remark not in GENERAL:
                spot[square, remark].add(lot)
        elif site == "Gasur/Nuzi" and room:
            lot = room
        else:
            continue
        d = [size(r[k]) for k in ("thickness", "width", "height")]
        if None in d or r["object_type"] != "tablet" or site == "Uruk" and len({int(x) for x in re.findall(r"W ?0*(\d+)", no)}) > 1:
            continue  # the last: pieces from different lots, joined
        museum = r["museum_no"] if re.search(r"\d", r["museum_no"] or "") else ""
        key = (museum, *d) if museum else r["id_text"]
        if key in seen:
            continue
        seen.add(key)
        pub = r["primary_publication"] or ""
        pub = re.sub(r"(CDLI Lexical).*", r"\1", pub.split(",")[0]) if site == "Uruk" else " ".join(pub.split()[:2]).strip(",")
        layer = (re.sub(r" \(.*| \?", "", r["period"] or ""), r["genre"] or "", re.sub(r",.*| \?", "", r["collection"] or ""), pub)
        part = re.fullmatch(r"W ?0*\d+, ?0*(\d+)[a-z]", no.strip())  # W 24013,11a and 11b may be one tablet
        t = dict(lot=lot, layer=layer, z=np.log(d), museum=museum, part=part[1] if part else "", maybe=bool(re.search(MAYBE, r["author_remarks"] or "", re.I)))
        t["square"] = r["findspot_square"].strip() if site == "Uruk" and "?" not in r["findspot_square"] else ""
        t["numbers"] = [int(x) for x in re.findall(r"\d+", museum)]
        (uruk if site == "Uruk" else nuzi).append(t)
    for lots in spot.values():
        first, *rest = sorted(lots)
        for x in rest:
            up[root(first)] = root(x)
    for t in uruk:
        t["spot"] = root(t["lot"])  # the name decides the half, so the order of the ties above must stay
    for t in nuzi:
        t["spot"] = t["lot"]
    return uruk, nuzi


# ---------- the measure ----------
def close(a, b):
    """Museum numbers at most three apart. Only the digits are read. Some museums use the field number, so such neighbours can be neighbours in the field."""
    p, q = a["numbers"], b["numbers"]
    return bool(p) and len(p) == len(q) and p[:-1] == q[:-1] and abs(p[-1] - q[-1]) <= CLOSE


def capped(spots):
    """Weights of the strangers of one tablet: no spot has more than a quarter of all."""
    _, at, n = np.unique(spots, return_inverse=True, return_counts=True)
    share, full = n / n.sum(), np.zeros(len(n), bool)
    while (more := ~full & (share > CAP + 1e-12)).any():
        full |= more
        share = np.where(full, CAP, (1 - CAP * full.sum()) * n / max(1, n[~full].sum()))
    return (share / n)[at]


def place(values, mask):
    out = np.zeros(len(mask))
    out[mask] = values
    return out


class Layers:
    """All pairs of one set of tablets. own: 'lot', 'far' (without neighbouring museum numbers), 'near' (such neighbours, but from another spot)
    or 'stem' (without one museum number, whatever its letters)."""

    def __init__(s, tablets, own="lot"):
        by, lot_size = Bag(list), collections.Counter(t["lot"] for t in tablets)
        for t in tablets:
            by[t["layer"]].append(t)
        s.parts = []
        for g in by.values():
            a = lambda k: np.array([t[k] for t in g])
            lot, spot, square, part, museum, maybe = map(a, ("lot", "spot", "square", "part", "museum", "maybe"))
            eq = lambda x: (x[:, None] == x[None]) & (x[:, None] != "")
            mate = eq(lot) & ~(eq(part)) & ~eq(museum) & ~maybe[None] & ~maybe[:, None] & ~np.eye(len(g), dtype=bool)
            if own == "stem":
                mate &= ~eq(np.array([" ".join(map(str, t["numbers"])) for t in g]))
            elif own != "lot":
                near = np.array([[close(p, q) for q in g] for p in g])
                mate = mate & ~near if own == "far" else near & ~eq(spot) & ~eq(museum) & ~eq(lot) & ~maybe[None] & ~maybe[:, None]
            strange = ~eq(spot) & ~eq(square) & np.array([lot_size[x] > 1 for x in lot])[None]
            here = collections.Counter(lot)
            # a neighbour from another spot is looked for around every tablet, also a lone one
            here = np.array([2 if own == "near" else here[x] for x in lot])
            s.parts.append(dict(z=a("z"), mate=mate, strange=strange, lot=lot, spot=spot, here=here, id=[id(t) for t in g]))

    def count(s, thickness=False, least=2, strict=False, only=None):
        """{spot: value}. thickness: only this size, and a stranger must have an area within 1.5 times that of j. least: tablets of the layer in the lot.
        strict: the limits on the strangers hold after the filter by area too. only: count these tablets."""
        X = [p["z"][:, :1] if thickness else p["z"] for p in s.parts]
        spread = np.sqrt(sum(((x - x.mean(0)) ** 2).sum(0) for x in X) / (sum(map(len, X)) - len(X)))
        lots, s.rows, s.used = Bag(list), 0, set()
        for p, x in zip(s.parts, X):
            x, area = x / spread, p["z"][:, 1] + p["z"][:, 2]
            for i in np.where(p["mate"].any(1) & (p["here"] >= least))[0]:
                k, j = np.where(p["strange"][i])[0], np.where(p["mate"][i])[0]
                if only is not None and p["id"][i] not in only:
                    continue
                if len(k) < STRANGERS or len(set(p["spot"][k])) < SPOTS:
                    continue
                far = lambda q: np.sqrt(((x[q] - x[i]) ** 2).sum(1))
                gap = far(k)[None] - far(j)[:, None]
                win = (gap > 1e-9) + 0.5 * (np.abs(gap) <= 1e-9)
                w = np.broadcast_to(capped(p["spot"][k]), win.shape)
                if thickness:
                    like = np.abs(area[k][None] - area[j][:, None]) < np.log(1.5)
                    ok = like.sum(1) >= 3
                    w = w * like
                    if strict:
                        ok = np.array([m.sum() >= STRANGERS and len(set(p["spot"][k[m]])) >= SPOTS for m in like])
                        w = np.array([place(capped(p["spot"][k[m]]), m) if o else 0.0 * m for m, o in zip(like, ok)])
                    win, w = win[ok], w[ok]
                if len(w):
                    lots[p["spot"][i], p["lot"][i]].append(((win * w).sum(1) / w.sum(1)).mean())
                    s.rows += 1
                    s.used.add(p["id"][i])
        out = Bag(list)
        for (spot, _), v in lots.items():
            out[spot].append(np.mean(v))
        s.lots = len(lots)
        return {k: float(np.mean(v)) for k, v in sorted(out.items())}


FOUR = {"sizes": {}, "thickness": dict(thickness=True), "sizes, lots of 10": dict(least=10), "thickness, lots of 10": dict(thickness=True, least=10)}


def ranks(tablets):
    """How far down the list of spots the right one stands: by the number of tablets, and by number and look.
    Only spots with 5 other tablets, lists of 5 or more."""
    L, out = Layers(tablets), []
    X = [p["z"] for p in L.parts]
    spread = np.sqrt(sum(((x - x.mean(0)) ** 2).sum(0) for x in X) / (sum(map(len, X)) - len(X)))
    for p in L.parts:
        if not (p["mate"].any() and p["strange"].any()):
            continue
        x = p["z"] / spread
        names, at, n = np.unique(p["spot"], return_inverse=True, return_counts=True)
        near = np.exp(-2 * ((x[:, None] - x[None]) ** 2).sum(-1))  # a normal curve of width 0.5
        np.fill_diagonal(near, 0)
        for i in range(len(x)):
            m = n - (np.arange(len(n)) == at[i])
            c = np.where(m >= 5)[0]
            if m[at[i]] < 5 or len(c) < 5:
                continue
            look = np.log(np.array([near[i, at == q].sum() for q in c]) / m[c] + 1e-9)
            t = np.where(c == at[i])[0][0]
            place = lambda v: 1 + (v > v[t] + 1e-9).sum() + ((np.abs(v - v[t]) <= 1e-9).sum() - 1) / 2
            out.append([names[at[i]], len(c), place(np.log(m[c])), place(look), place(np.log(m[c]) + look)])
    return out


def write(name, head, rows):
    with open(RESULTS / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(head.split())
        w.writerows(rows)


def main():
    uruk, nuzi = read()
    half = lambda t: int(hashlib.sha256(f"place|Uruk {t['spot']}".encode()).hexdigest(), 16) % 2
    tuning, held = [t for t in uruk if half(t)], [t for t in uruk if not half(t)]
    print(len(uruk), "tablets of Uruk,", len({t["lot"] for t in uruk}), "lots,", len({t["spot"] for t in uruk}), "spots;", len(nuzi), "of Nuzi")
    rows = []  # spots get numbers by lot
    order = np.random.default_rng(0).permutation(len({t["spot"] for t in uruk + nuzi}))
    number = {s: int(k) + 1 for s, k in zip(sorted({t["spot"] for t in uruk + nuzi}), order)}

    def add(data, name, tablets, own="lot", four=("sizes",), **kw):
        L = Layers(tablets, own)
        for k in four:
            v = L.count(**FOUR[k], **kw)
            k = "strict " + k if name == "strict" else name or k
            print(f"{data:14} {k:28} {np.mean(list(v.values())):.4f}  tablets {L.rows}, lots {L.lots}, spots {len(v)}", flush=True)
            rows.extend([number[s], data, k, f"{x:.4f}"] for s, x in v.items())
        return L.used

    add("tuning", "", tuning, four=FOUR)
    add("held-out", "", held, four=FOUR)
    left = add("held-out", "no neighbours", held, "far")
    add("held-out", "the same tablets, all pairs", held, only=left)
    add("held-out", "neighbours, other spot", held, "near")
    add("held-out", "strict", held, "stem", FOUR, strict=True)
    add("tuning", "strict", tuning, "stem", FOUR, strict=True)
    add("nuzi rooms", "", nuzi, four=("sizes", "thickness"))
    write("S7.csv", "group data measure value", rows)
    write("S7-ranks.csv", "group list by_number by_look by_both", [[number[r[0]], *r[1:]] for r in ranks(held)])
    names, out = sorted({t["spot"] for t in uruk}), []
    for seed in range(100, 110):  # ten other ways to split all spots in two: how often does the whole rule come out?
        rng = np.random.default_rng(seed)
        side = {s: rng.random() < 0.5 for s in names}
        for one in (False, True):
            L, got = Layers([t for t in uruk if side[t["spot"]] == one]), []
            for kw in FOUR.values():
                v = np.array(list(L.count(**kw).values()))
                low = np.quantile(np.random.default_rng(0).choice(v, (2000, len(v))).mean(1), 0.025)
                got += [v.mean(), low]
            out.append([seed, *(f"{x:.4f}" for x in got), int(got[0] >= 0.55 and min(got[1::2]) > 0.5)])
    write("S7-halves.csv", "group sizes sizes_low thickness thickness_low sizes10 sizes10_low thickness10 thickness10_low passed", out)
    print("other halves in which the whole rule comes out:", sum(r[-1] for r in out), "of", len(out))


if __name__ == "__main__":
    main()
