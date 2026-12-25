"""Parts for the drawings on the pages of the hypotheses: pieces of clay, lists, photos, scans, and the diagram of a test. Everything is plain SVG text.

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


# ---------- the diagram of a test ----------
LANES = {
    "action": ("our way", "наш способ"),
    "baseline": ("compared with", "с чем сравниваем"),
    "control": ("control", "контроль"),
}


def layers(flow):
    """{node: (depth, lane, row)}, columns, rows. Shared nodes, the input and the result, take the lane of our way."""
    N, E = {x["id"]: x for x in flow["nodes"]}, flow["edges"]
    depth = {i: 0 for i in N}
    for _ in N:
        for a, b in E:
            depth[b] = max(depth[b], depth[a] + 1)
    last = max(depth.values())
    for i, x in N.items():
        after = [depth[b] for a, b in E if a == i]
        if after and not any(b == i for _, b in E):  # a source stands right before its first use
            depth[i] = min(after) - 1
        if x["role"] == "result" and not after:
            depth[i] = last
    used = [k for k in LANES if any(x["role"] == k for x in N.values())]
    if not used:
        used = ["action"]
    lane = {}
    for i, x in N.items():
        lane[i] = x["role"] if x["role"] in used else None
    for i in N:  # an input that feeds one lane only stands in that lane
        if lane[i] is None:
            near = {lane[b] for a, b in E if a == i} if N[i]["role"] == "input" else set()
            lane[i] = near.pop() if len(near) == 1 and None not in near else used[0]
    row = {}
    for d in range(last + 1):  # our way on top, the branches under it
        here = sorted((i for i in N if depth[i] == d), key=lambda i: (N[i]["role"] in ("baseline", "control"), used.index(lane[i])))
        side = bool(here) and N[here[0]]["role"] in ("baseline", "control") and d > 0
        row |= {i: k + side for k, i in enumerate(here)}
    return {i: (depth[i], lane[i], row[i]) for i in N}, last + 1, max(row.values()) + 1


def box(role, x, y, w, h):
    """The outline tells the role without colour."""
    if role == "control":
        c = 11
        d = f"M{n(x + c)} {n(y)}H{n(x + w - c)}L{n(x + w)} {n(y + h / 2)}L{n(x + w - c)} {n(y + h)}H{n(x + c)}L{n(x)} {n(y + h / 2)}Z"
        return f'<path class="nd control" d="{d}"/>'
    return f'<rect class="nd {role}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{ {"input": h / 2 if h < 50 else 22}.get(role, 5) }"/>'


def flow(f, tall):
    """The diagram, from left to right, or from top to bottom for a phone."""
    P, cols, rows = layers(f)
    N = {x["id"]: x for x in f["nodes"]}
    if tall:
        W, gap = 340, 48
        w, h = min(150, (W - 4 - 8 * (rows - 1)) / rows), 84
        at = {i: ((W - rows * w - (rows - 1) * 8) / 2 + r * (w + 8), 24 + d * (h + gap)) for i, (d, _, r) in P.items()}
        H = 24 + cols * (h + gap) - gap + 4
    else:
        W, gap = 860, 38
        w, h = min(170, (W - gap * (cols - 1) - 4) / cols), 80
        off = (W - cols * w - (cols - 1) * gap) / 2
        at = {i: (off + d * (w + gap), 22 + r * (h + 30)) for i, (d, _, r) in P.items()}
        H = 22 + rows * (h + 30) - 26
    busy = {(d, r) for d, _, r in P.values()}
    out = ""
    for a, b in f["edges"]:
        (xa, ya), (xb, yb), (da, _, ra), (db, _, rb) = at[a], at[b], P[a], P[b]
        free = lambda r: not any((d, r) in busy for d in range(da + 1, db))
        role = N[b]["role"] if N[b]["role"] in LANES else N[a]["role"]
        cls = role if role in LANES else "action"
        apart = {"action": 0, "baseline": -5, "control": 5}[cls]  # lines of different branches do not run over one another
        if tall:
            x1, y1, x2, y2 = xa + w * 0.86, ya + h, xb + w * 0.86, yb - 2  # at the side, so that the names of the branches stay free
            turn = (y1 + gap / 2 - 3 if free(rb) else y2 - gap / 2 + 3) + apart
            d = f"M{n(x1)} {n(y1)}V{n(turn)}H{n(x2)}V{n(y2)}"
            if not free(rb) and not free(ra):  # both columns are taken: go round between them
                side = max(xa, xb) - 4 if ra != rb else xa + w + 4
                d = f"M{n(x1)} {n(y1)}v{n(gap / 2 - 3)}H{n(side)}V{n(y2 - gap / 2 + 3)}H{n(x2)}V{n(y2)}"
            tip = f"M{n(x2 - 5)} {n(y2 - 7)}l5 7l5 -7"
        else:
            x1, y1, x2, y2 = xa + w, ya + h / 2, xb - 2, yb + h / 2
            turn = (x1 + gap / 2 if free(rb) else x2 - gap / 2) + apart
            d = f"M{n(x1)} {n(y1)}H{n(turn)}V{n(y2)}H{n(x2)}"
            if not free(rb) and not free(ra):
                side = max(y1, y2) - h / 2 - 9 if ra != rb else y1 + h / 2 + 9
                d = f"M{n(x1)} {n(y1)}h{n(gap / 2)}V{n(side)}H{n(x2 - gap / 2)}V{n(y2)}H{n(x2)}"
            tip = f"M{n(x2 - 7)} {n(y2 - 5)}l7 5l-7 5"
        out += f'<path class="eg {cls}" d="{d}"/><path class="eg tip {cls}" d="{tip}"/>'
    for i, (x, y) in at.items():
        role = N[i]["role"]
        out += box(role, x, y, w, h) + f'<g class="ng {role}">' + icon(N[i]["icon"], x + w / 2 - 10, y + 7, 20)
        room = w - {"control": 30, "input": 22}.get(role, 14)  # the text does not touch the outline
        word = max(len(x) for l in LANG for w_ in N[i]["label"][l].split() for x in (w_.split("-") if len(w_) > 12 else [w_]))
        size = max(9.5, min(13, room / word / 0.6))  # a long word in a narrow box
        chars = max(word, int(room / size / 0.56))
        lines = max(len(wrap(N[i]["label"][l], chars)) for l in LANG)
        out += f'<g style="--f:{n(size)}px">{tx(x + w / 2, y + (39 if lines > 3 else 42 if lines > 2 else 46), N[i]["label"]["en"], N[i]["label"]["ru"], "nl", width=chars, step=12 if lines > 3 else 14)}</g></g>'
    seen = set()
    for i, (d, l, r) in sorted(P.items(), key=lambda z: z[1]):
        if N[i]["role"] == l and (l if l == "action" else (l, d)) not in seen:  # the name of the branch over its first node, for the side branches in every column
            seen.add(l if l == "action" else (l, d))
            x, y = at[i]
            if tall:
                out += f'<g class="lane {l}" style="--f:{n(min(13, (0.86 * w - 8) / 5.8))}px">{tx(x + 1, y - 6, *TALL[l], "ln", mid=False)}</g>'
            else:
                out += f'<g class="lane {l}">{tx(x, y - 7, *LANES[l], "ln", mid=False)}</g>'
    return f'<svg class="flow {"tall" if tall else "wide"}" viewBox="0 0 {W} {n(H)}" role="img" aria-labelledby="how-h">{out}</svg>'


TALL = {"action": ("ours", "наш"), "baseline": ("compared", "сравнение"), "control": ("control", "контроль")}
