"""Draws the cover of the README, assets/cover.svg, and writes its table of stages, both from assets/progress.json.

    python tools/cover.py            # draw and write
    python tools/cover.py --check    # only say whether they are up to date

The cover copies the idea of https://github.com/DenisSergeevitch/whales2human: pixel art and a bar of evidence checks.
Everything here is drawn by this program, no file of that project is used.
"""

import json
import random
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COVER, README = ROOT / "assets/cover.svg", ROOT / "README.md"
START, END = "<!-- progress-table:start -->", "<!-- progress-table:end -->"
W, H = 438, 236
CHECKS = ["found", "held", "transferred", "settled"]

INK, MUTED, GOLD, BLUE, LINE = "#f7ead6", "#b39a80", "#ffc24a", "#46c6d6", "#6b4c36"
CLAY = {"light": "#eab583", "mid": "#cf8f5c", "dark": "#a9683d", "deep": "#6e3f24"}

# 5 x 7 letters: five columns each, the lowest bit is the top row
FONT = {
    c: [int(h[i : i + 2], 16) for i in range(0, 10, 2)]
    for c, h in zip(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,:/%?-'=",
        "7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 "
        "2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 "
        "4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 3E5149453E "
        "00427F4000 4261514946 2141454B31 1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E "
        "0060600000 0050300000 0036360000 2010080402 2313086462 0201510906 0808080808 0005030000 1414141414".split(),
    )
}


def glyph(c):
    cols = FONT[c]
    while cols and not cols[0]:
        cols = cols[1:]
    while cols and not cols[-1]:
        cols = cols[:-1]
    return cols


def width(text, size=1):
    return size * (sum(4 if c == " " else len(glyph(c)) + 1 for c in text.upper()) - 1)


def path(dots, size=1):
    """One SVG path for a set of dots, rows of neighbours joined."""
    out, dots = [], set(dots)
    for x, y in sorted(dots, key=lambda p: (p[1], p[0])):
        if (x - 1, y) in dots:
            continue
        n = 1
        while (x + n, y) in dots:
            n += 1
        out.append(f"M{x * size} {y * size}h{n * size}v{size}h-{n * size}z")
    return "".join(out)


def text(x, y, s, fill, size=1, middle=False, right=False):
    assert x - (width(s, size) if right else 0) >= 0 and (right or middle or x + width(s, size) <= W - 8), f"too long: {s}"
    x = x - width(s, size) // 2 if middle else x - width(s, size) if right else x
    dots, at = [], 0
    for c in s.upper():
        if c == " ":
            at += 4
            continue
        for i, col in enumerate(glyph(c)):
            dots += [(at + i, r) for r in range(7) if col >> r & 1]
        at += len(glyph(c)) + 1
    return f'<path transform="translate({x} {y})" fill="{fill}" d="{path(dots, size)}"/>'


def tablet():
    """A clay tablet in two pieces; the right one drifts towards the left one and back."""
    rnd = random.Random(7)
    w, h = 92, 46
    bulge = lambda y: max(0, 3 - min(y, h - 1 - y))  # noqa: E731
    shape = {(x, y) for y in range(h) for x in range(w) if bulge(y) <= x < w - bulge(y)}
    crack, x = [], 57
    for y in range(h):
        x += rnd.choice([-2, -1, -1, 0, 1, 1, 2]) if y % 2 else 0
        x = min(64, max(50, x))
        crack.append(x)
    colour = {}
    for x, y in shape:
        edge = min(y - 0, x - bulge(y))
        far = min(h - 1 - y, w - 1 - bulge(y) - x)
        c = "light" if edge < 2 else "dark" if far < 3 else "mid"
        if c == "mid" and (x * 7 + y * 13 + x * y) % 29 == 0:
            c = "dark"
        colour[x, y] = c
    for row in range(5):  # lines of signs, each made of a few wedges
        y, x = 5 + row * 8, 6
        while x < w - 12:
            for dx, dy, kind in rnd.choice([
                [(0, 0, "v"), (3, 0, "v")], [(0, 1, "h"), (0, 4, "h")], [(0, 0, "h"), (6, 0, "v")],
                [(0, 2, "h"), (3, 0, "v"), (7, 0, "v")], [(0, 1, "c"), (4, 0, "v")], [(0, 0, "h"), (0, 3, "h"), (7, 1, "c")],
            ]):  # fmt: skip
                px, py = x + dx, y + dy
                if kind == "v":
                    marks = [(px, py), (px + 1, py), (px + 2, py), (px + 1, py + 1)] + [(px + 1, py + k) for k in range(2, 6)]
                elif kind == "h":
                    marks = [(px, py - 1), (px, py), (px, py + 1), (px + 1, py)] + [(px + k, py) for k in range(2, 6)]
                else:
                    marks = [(px + 2, py - 1), (px + 1, py), (px, py + 1), (px + 1, py + 2), (px + 2, py + 3)]
                for m in marks:
                    if m in colour and abs(m[0] - crack[m[1]]) > 1 and m[0] < w - 4:
                        colour[m] = "deep"
            x += rnd.choice([11, 12, 13])
    left = {p: c for p, c in colour.items() if p[0] < crack[p[1]]}
    right = {p: c for p, c in colour.items() if p[0] >= crack[p[1]]}
    for y in range(h):  # the broken faces
        for p in ((crack[y] - 1, y), (crack[y] - 2, y)):
            if p in left:
                left[p] = "deep" if p[0] == crack[y] - 1 else "dark"
        if (crack[y], y) in right:
            right[crack[y], y] = "light"
    draw = lambda part: "".join(  # noqa: E731
        f'<path fill="{CLAY[c]}" d="{path([p for p, k in part.items() if k == c])}"/>' for c in CLAY
    )
    crumbs = path([(60, 50), (61, 50), (60, 51), (66, 52), (70, 49), (71, 49), (71, 50), (55, 51)])
    return (
        f'<g transform="translate(14 8)">{draw(left)}<g class="p">{draw(right)}</g>'
        f'<path fill="{CLAY["dark"]}" d="{crumbs}"/></g>'
    )


def brick(x, y, w, h):
    """A passed check: a brick with a wedge pressed into it."""
    cx, cy = x + w // 2, y + h // 2
    wedge = path([(cx - 2, cy - 3), (cx - 1, cy - 3), (cx, cy - 3), (cx + 1, cy - 3), (cx + 2, cy - 3), (cx - 1, cy - 2),
                  (cx, cy - 2), (cx + 1, cy - 2), (cx, cy - 1), (cx, cy), (cx, cy + 1), (cx, cy + 2)])  # fmt: skip
    return (
        f'<path fill="{CLAY["mid"]}" d="M{x} {y}h{w}v{h}h-{w}z"/><path fill="{CLAY["light"]}" d="M{x} {y}h{w}v1h-{w}z"/>'
        f'<path fill="{CLAY["dark"]}" d="M{x} {y + h - 1}h{w}v1h-{w}z"/><path fill="{CLAY["deep"]}" d="{wedge}"/>'
    )


def frame(x, y, w, h, stroke):
    return f'<path fill="{stroke}" fill-rule="evenodd" d="M{x} {y}h{w}v{h}h-{w}zM{x + 1} {y + 1}v{h - 2}h{w - 2}v-{h - 2}z"/>'


def cover(d):
    stages, here = d["stages"], d["here"]
    done, total = sum(s["checks"] for s in stages), len(stages) * len(CHECKS)
    rnd = random.Random(3)
    dust = path({(rnd.randrange(W), rnd.randrange(H)) for _ in range(90)})
    steps = path([(x, y) for y in (63, 64, 121, 122, 211) for x in range(W) if (x + y) % 2])
    out = [
        f'<path fill="#2b1a12" d="M0 0h{W}v{H}h-{W}z"/><path fill="#241610" d="M0 64h{W}v{H - 64}h-{W}z"/>'
        f'<path fill="#1c110c" d="M0 122h{W}v{H - 122}h-{W}z"/><path fill="#1c110c" opacity=".6" d="{steps}"/>'
        f'<path fill="#6b4c36" opacity=".45" d="{dust}"/>',
        tablet(),
        text(128, 11, "hepi", INK, 4),
        text(128, 45, "mending broken clay tablets", BLUE),
        text(W - 14, 11, f"{done}/{total}", GOLD, 4, right=True),
        text(W - 14, 45, "checks passed", MUTED, right=True),
    ]
    bw, gap = 55, 4
    for i, s in enumerate(stages):
        x, tone = 14 + i * (bw + gap), GOLD if i + 1 == here else INK if s["checks"] else MUTED
        out += [text(x + bw // 2, 66, str(i + 1), tone, middle=True), frame(x, 76, bw, 18, GOLD if i + 1 == here else LINE)]
        out += [brick(x + 2 + k * 13, 78, 12, 14) for k in range(s["checks"])]
        out += [text(x + bw // 2, 98, s["name"], tone, middle=True)]
        if i + 1 == here:
            c = x + bw // 2
            out += [f'<path fill="{GOLD}" d="M{c} 107h1v1h1v1h1v1h-5v-1h1v-1h1z"/>']
    out += [text(W // 2, 113, d["question"], GOLD, middle=True)]
    for i, s in enumerate(stages):
        y, tone = 128 + i * 11, GOLD if i + 1 == here else INK if s["checks"] else MUTED
        out += [text(14, y, str(i + 1), MUTED), text(24, y, s["name"], tone)]
        for k in range(len(CHECKS)):
            x = 78 + k * 8
            out += [f'<path fill="{CLAY["mid"]}" d="M{x} {y + 1}h6v6h-6z"/><path fill="{CLAY["light"]}" d="M{x} {y + 1}h6v1h-6z"/>'
                    if k < s["checks"] else frame(x, y + 1, 6, 6, LINE)]  # fmt: skip
        out += [text(118, y, s["line"], tone if s["checks"] == 0 else INK)]
    out += [f'<path fill="{LINE}" d="M14 207h{W - 28}v1h-{W - 28}z"/>', text(14, 213, "each stage needs 4 checks: " + ", ".join(CHECKS), MUTED)]
    out += [text(14, 224, d["goal"], GOLD)]
    says = " ".join(f"{s['title']}: {s['checks']} of 4." for s in stages)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d" shape-rendering="crispEdges">\n'
        f'<title id="t">hepi: {done} of {total} checks passed on the way to a whole tablet</title>\n'
        f'<desc id="d">Pixel art of a clay tablet in two pieces. {escape(says)} No new join is proven yet.</desc>\n'
        "<style>.p{transform:translate(9px,3px);animation:m 7s steps(1) infinite}"
        "@keyframes m{0%{transform:translate(9px,3px)}30%{transform:translate(7px,2px)}35%{transform:translate(5px,2px)}"
        "40%{transform:translate(3px,1px)}45%{transform:translate(1px,0)}80%{transform:translate(4px,1px)}85%{transform:translate(7px,2px)}"
        "90%,100%{transform:translate(9px,3px)}}@media (prefers-reduced-motion:reduce){.p{animation:none}}</style>\n"
    )
    return svg + "\n".join(out) + "\n</svg>\n"


def table(d):
    stages = d["stages"]
    done, total = sum(s["checks"] for s in stages), len(stages) * len(CHECKS)
    rows = "\n".join(
        f"| {i} · {s['title']} | {s['takes']} | {s['checks']} / 4 | {s['stands']} |" for i, s in enumerate(stages, 1)
    )
    return f"""{START}
<details>
<summary><strong>How far along are we?</strong> {done} of {total} checks passed. No new join is proven yet.</summary>

| Stage | What it takes | Checks | Where it stands |
| --- | --- | :---: | --- |
{rows}

Each stage needs four checks, in order: **found** (a signal, even if only on tuning tablets), **held** (a rule fixed in advance held on tablets kept aside), **transferred** (it held in another collection or language), **settled** (the strongest rival explanation is ruled out). The checks count evidence, not tablets. The cover and this table are made from [assets/progress.json](assets/progress.json) by `python tools/cover.py`.

</details>
{END}"""


def built():
    d = json.loads((ROOT / "assets/progress.json").read_text(encoding="utf-8"))
    readme = README.read_text(encoding="utf-8")
    assert readme.count(START) == readme.count(END) == 1, "README.md needs one pair of progress-table marks"
    block = re.compile(re.escape(START) + ".*?" + re.escape(END), re.S)
    return {COVER: cover(d), README: block.sub(lambda _: table(d), readme)}


if __name__ == "__main__":
    old = [p for p, new in built().items() if not p.exists() or p.read_text(encoding="utf-8") != new]
    if "--check" in sys.argv:
        for p in old:
            print(f"{p.relative_to(ROOT)} is out of date: run python tools/cover.py")
        sys.exit(bool(old))
    for p, new in built().items():
        p.write_text(new, encoding="utf-8")
    print("written:", ", ".join(str(p.relative_to(ROOT)) for p in old) or "nothing to change")
