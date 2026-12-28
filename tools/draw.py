"""Parts for the drawings on the pages of the hypotheses: pieces of clay, lists, photos, scans, and comparisons. Captions and values wrap as ordinary HTML.

A drawing holds both languages; the style sheet shows one of them. Colours come from classes, so that one drawing works on a light and a dark page."""

import math, re, zlib
from html import escape

LANG = ("en", "ru")


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def both(p, tag="span", cls=""):
    """The same text in two languages, one of them hidden."""
    en, ru = (p["en"], p["ru"]) if isinstance(p, dict) else p
    c = f" {cls}" if cls else ""
    ru = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", ru)  # a number such as 15 635 stays on one line
    ru = ru.replace(" — ", "\u00a0— ")  # a line does not start with a dash
    en, ru = (re.sub(r"(?<=\d) (?=(mm|мм)\b)", "\u00a0", x) for x in (en, ru))  # nor break before its unit
    return "".join(f'<{tag} class="{l}{c}" lang="{l}">{escape(x, quote=False)}</{tag}>' for l, x in zip(LANG, (en, ru)))


def wrap(text, width):
    out = [""]
    # a long word may be parted at its hyphen
    words = [x for w in text.split() for x in (re.findall(r"[^-]+-?", w) if len(w) > width and "-" in w else [w])]
    for w in words:
        if out[-1] and len(out[-1]) + 1 + len(w) > width:
            out.append(w)
        else:
            out[-1] = f"{out[-1]} {w}".strip()
    return out


def tx(x, y, en, ru=None, cls="", mid=True, width=99, step=16):
    """Text in both languages; `y` is the baseline of the first line."""
    a = ' text-anchor="middle"' if mid else ""
    out = ""
    for l, s in zip(LANG, (en, en if ru is None else ru)):
        spans = "".join(f'<tspan x="{n(x)}" y="{n(y + k * step)}">{escape(w, quote=False)}</tspan>' for k, w in enumerate(wrap(s, width)))
        out += f'<text class="{l}{" " * bool(cls)}{cls}" lang="{l}"{a}>{spans}</text>'
    return out


def rnd(*key):
    return zlib.crc32(repr(key).encode()) / 2**32


def crack(seed, size, steps=6, deep=6):
    """Points along a break: [(along, offset)]. Two pieces with the same seed fit together."""
    return [(size * k / steps, (rnd(seed, k) - 0.5) * 2 * deep) for k in range(steps + 1)]


def wedge(x, y, s, kind):
    """One sign made of two or three wedges."""
    v = f"M{n(x)} {n(y)}h{n(0.5 * s)}l{n(-0.25 * s)} {n(0.32 * s)}zM{n(x + 0.25 * s)} {n(y + 0.2 * s)}v{n(0.75 * s)}"
    h = f"M{n(x + 0.45 * s)} {n(y + 0.35 * s)}v{n(0.4 * s)}l{n(0.25 * s)} {n(-0.2 * s)}zM{n(x + 0.6 * s)} {n(y + 0.55 * s)}h{n(0.35 * s)}"
    return (v, h, v + h)[kind % 3]


def signs(x, y, row, s=11, seed=0):
    """A row of signs. x: a sign, o: a sign that matters, -: a wrong sign, ?: a sign added by an editor, a dot: nothing."""
    out = ""
    for k, c in enumerate(row):
        X = x + k * (s + 3)
        if c in "xo-":
            out += f'<path class="sg{" on" if c == "o" else ""}" d="{wedge(X, y, s, int(rnd(seed, y, k) * 3))}"/>'
        if c == "-":
            out += f'<path class="bad" d="M{n(X - 1)} {n(y + s)}L{n(X + s)} {n(y - 1)}"/>'
        if c == "?":
            out += f'<rect class="lost" x="{n(X)}" y="{n(y)}" width="{s}" height="{s}" rx="2"/>'
    return out


def piece(x, y, w, h, rows=(), l=None, r=None, t=None, b=None, cls="", s=11, seed=0, pad=10, step=None):
    """A piece of clay. l, r, t, b: seeds of broken sides; a side without a seed is a whole edge."""
    P = []
    P += [(x + k, y + (o if t is not None else 0)) for k, o in (crack(t, w) if t is not None else [(5, 0), (w - 5, 0)])]
    P += [(x + w + o, y + k) for k, o in (crack(r, h)[1:-1] if r is not None else [(5, 0), (h - 5, 0)])]
    P += [(x + k, y + h + o) for k, o in reversed(crack(b, w) if b is not None else [(5, 0), (w - 5, 0)])]
    P += [(x + o, y + k) for k, o in reversed(crack(l, h)[1:-1] if l is not None else [(5, 0), (h - 5, 0)])]
    out = f'<path class="cl {cls}" d="M' + "L".join(f"{n(a)} {n(c)}" for a, c in P) + 'Z"/>'
    step = step or (h - 2 * pad + 4) / max(1, len(rows))
    return out + "".join(signs(x + pad, y + pad + k * step, row, s, seed) for k, row in enumerate(rows))


def solid(x, y, w, h, rows=(), d=12, **k):
    """A piece seen as a body, with its thickness."""
    side = f'<path class="cl dk" d="M{n(x + w - 2)} {n(y + 4)}l{d} {d}v{n(h - 8)}l{-d} {n(-d + 6)}zM{n(x + 4)} {n(y + h - 2)}l{d} {d}h{n(w - 8)}l{-d} {n(-d)}z"/>'
    return side + piece(x, y, w, h, rows, **k)


def photo(x, y, w, h, inner=""):
    ruler = "".join(f'<rect class="{"rk" if k % 2 else "rw"}" x="{n(x + 8 + k * 9)}" y="{n(y + h - 12)}" width="9" height="5"/>' for k in range(5))
    return f'<rect class="ph" x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>{inner}{ruler}'


def ranks(x, y, hit, slots=10, w=74, h=13, cut=None, other=()):
    """The list of answers. `hit`: the place of the right piece, 0 if it is not among them. `other`: places of a copy."""
    out = ""
    for k in range(1, slots + 1):
        c = "hit" if k == hit else "cp" if k in other else ""
        out += f'<rect class="slot {c}" x="{x}" y="{n(y + (k - 1) * h)}" width="{w}" height="{h - 3}" rx="2"/>'
        if k in (1, slots):
            out += f'<text class="num" x="{x - 5}" y="{n(y + (k - 1) * h + h - 4)}" text-anchor="end">{k}</text>'
    if hit == 0:
        out += f'<path class="hair" stroke-dasharray="2 4" d="M{n(x + w / 2)} {n(y + slots * h)}v11"/><rect class="slot hit" x="{x}" y="{n(y + slots * h + 14)}" width="{w}" height="{h - 3}" rx="2"/>'
    return out


def strip(x, y, h, parts, w=26, en="", ru=""):
    """A composition as a column of lines. parts: [(from, to, class)] in shares of its height."""
    lines = "".join(f'<path class="hair" d="M{x + 5} {n(y + 6 + k * 8)}h{w - 10}"/>' for k in range(int((h - 6) / 8)))
    return (
        f'<rect class="book" x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>{lines}'
        + "".join(f'<rect class="{c}" x="{x - 3}" y="{n(y + a * h)}" width="{w + 6}" height="{n((b - a) * h)}" rx="3"/>' for a, b, c in parts)
        + (tx(x + w / 2, y + h + 17, en, ru, "m") if en else "")
    )


def arrow(x1, y1, x2, y2, cls="", head=7):
    a = math.atan2(y2 - y1, x2 - x1)
    p = lambda d: f"{n(x2 - head * math.cos(a + d))} {n(y2 - head * math.sin(a + d))}"
    return f'<path class="ar {cls}" d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}M{p(0.5)}L{n(x2)} {n(y2)}L{p(-0.5)}"/>'


def ok(x, y, good=True, r=11):
    """A tick or a cross: never colour alone."""
    d = f"M{n(x - 5)} {n(y)}l4 4l7 -8" if good else f"M{n(x - 4)} {n(y - 4)}l8 8m0 -8l-8 8"
    return f'<circle class="{"yes" if good else "no"}" cx="{n(x)}" cy="{n(y)}" r="{r}"/><path class="mk" d="{d}"/>'


def ask(x, y, r=11):
    return f'<circle class="maybe" cx="{n(x)}" cy="{n(y)}" r="{r}"/><text class="mkt" x="{n(x)}" y="{n(y + 5)}" text-anchor="middle">?</text>'


def bar(x, y, w, share, en, ru, cls="hit", h=12):
    """A bar without numbers: a drawing of more and less, not data."""
    return f'{tx(x, y - 5, en, ru, "m", mid=False)}<rect class="slot" x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/><rect class="slot {cls}" x="{x}" y="{y}" width="{n(w * share)}" height="{h}" rx="2"/>'


def dots(x, y, w, places, cls=""):
    """Points on a line from alike to unlike."""
    return "".join(f'<circle class="pt {cls}" cx="{n(x + w * p)}" cy="{n(y - 7 * (k % 2))}" r="5"/>' for k, p in enumerate(places))


def scale(x, y, w, left, right):
    return f'<path class="hair" d="M{x} {y + 9}h{w}"/>{tx(x, y + 26, *left, "m", mid=False)}<g text-anchor="end">{tx(x + w, y + 26, *right, "m", mid=False)}</g>'


ICONS = {
    "pieces": "M3 5h7l-1 4 2 3-2 3 1 4H3zM14 5h7v14h-8l2-4-2-3 2-3z",
    "photo": "M3 7h4l2-3h6l2 3h4v12H3zM12 9a4 4 0 1 0 .01 0z",
    "text": "M4 5h16M4 10h16M4 15h11M4 20h7",
    "search": "M10 4a6 6 0 1 0 .01 0zM14.5 14.5L21 21",
    "list": "M8 6h13M8 12h13M8 18h13M3 6h1M3 12h1M3 18h1",
    "compare": "M12 3v18M7 21h10M12 6L5 8l-3 6h6L5 8M12 6l7 2-3 6h6l-3-6",
    "shuffle": "M3 7h4l9 10h5M3 17h4l3-3.500M13 10l3-3h5M18 4l3 3-3 3M18 14l3 3-3 3",
    "judge": "M2 12q10-14 20 0q-10 14-20 0zM12 9a3 3 0 1 0 .01 0z",
    "scan3d": "M12 3l8 4.500v9L12 21l-8-4.500v-9zM4 7.500l8 4.500 8-4.500M12 12v9",
    "measure": "M2 8h20v8H2zM6 8v4M10 8v3M14 8v4M18 8v3",
    "train": "M4 6a2 2 0 1 0 .01 0zM4 14a2 2 0 1 0 .01 0zM12 10a2 2 0 1 0 .01 0zM20 10a2 2 0 1 0 .01 0zM6 8.500l4.500 2.500M6 15.500l4.500-2.500M14 12h4",
    "count": "M4 20V11M10 20V4M16 20v-7M21 20H2",
    "lock": "M5 11h14v10H5zM8 11V7a4 4 0 0 1 8 0v4",
}


def icon(name, x=0, y=0, size=24):
    return f'<path class="ic" transform="translate({n(x)} {n(y)}) scale({n(size / 24)})" d="{ICONS[name]}"/>'


def tablets(copy=False):
    """A broken tablet, or two whole tablets with the same invented signs."""
    marks = signs(5, 6, "o", 9) + signs(6, 16, "x", 7)
    if copy:
        shape = '<rect class="cl" x="1" y="2" width="18" height="24" rx="4"/>'
        other = f'<g transform="translate(24)">{shape}{marks}</g>'
    else:
        shape = '<path class="cl" d="M22 2H5Q1 2 1 6V22Q1 26 5 26H17L21 18L16 11Z"/>'
        other = '<path class="cl" d="M27 2H39Q43 2 43 6V22Q43 26 39 26H22L26 18L21 11Z"/>' + signs(30, 6, "x", 9, 2) + signs(30, 16, "o", 7, 2)
    return f'<svg viewBox="0 0 44 28" aria-hidden="true">{shape}{marks}{other}</svg>'


def measure(label, value, total=1, number="", halfway=False):
    """The length encodes a fraction of a stated whole. All information is also text."""
    if not 0 <= value <= total or total <= 0:
        raise ValueError(f"Bad scale for {label}: {value} of {total}")
    tick = '<i class="half"></i>' if halfway else ""
    return (
        f'<div class="measure"><div class="reading">{both(label)}{number}</div>'
        f'<div class="track" aria-hidden="true"><i class="fill" style="width:{100 * value / total:.4f}%"></i>{tick}</div></div>'
    )


def interval(value, low, high, start, end, zero, threshold):
    """A dot and a range on the same scale for all the rows in a chart."""
    def at(x):
        return 100 * (x - start) / (end - start)

    out = f'<i class="origin" style="left:{at(zero):.4f}%"></i>'
    if threshold is not None and threshold != zero:
        out += f'<i class="cut" style="left:{at(threshold):.4f}%"></i>'
    if low is not None and high is not None:
        out += f'<i class="spread" style="left:{at(low):.4f}%;width:{at(high) - at(low):.4f}%"></i>'
    out += f'<i class="estimate" style="left:{at(value):.4f}%"></i>'
    return f'<div class="interval" aria-hidden="true">{out}</div>'


def flow(f):
    """Group the branches of the comparison. A long label can wrap even at 360 px."""
    roles = {
        "input": ("Starting material", "Что взяли"),
        "action": ("Method", "Что сделали"),
        "baseline": ("Compared with", "С чем сравнили"),
        "control": ("Other explanations", "Что ещё проверили"),
        "result": ("Outcome", "Итог"),
    }
    out = ""
    for role, name in roles.items():
        labels = [both(x["label"]) for x in f["nodes"] if x["role"] == role]
        if labels:
            out += f'<div><dt>{both(name)}</dt><dd>{" · ".join(labels)}</dd></div>'
    return f'<dl class="branches">{out}</dl>'
