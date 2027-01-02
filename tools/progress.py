"""Draws assets/progress.svg and assets/progress-dark.svg for the README: one small tablet for each candidate pair.

    python tools/progress.py

The numbers are in assets/progress.json: candidate pairs, how many of them were sent to a specialist, and how many
of those were confirmed as new joins.
"""

import json
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
W, H, PAD = 960, 232, 24
THEMES = {
    "progress.svg": dict(bg="#ffffff", ink="#111111", muted="#575b5f", line="#d8dce0", none="#b4b9be", sent="#1f45c4", ok="#1a7f37"),
    "progress-dark.svg": dict(bg="#0d1117", ink="#f0f3f6", muted="#a5adb5", line="#30363d", none="#59616a", sent="#8ab0ff", ok="#56d364"),
}


def draw(d, c):
    n, sent, ok = d["candidates"], d["sent"], d["confirmed"]
    assert 0 <= ok <= sent <= n
    columns = [
        (n, "candidate pairs", "found by our search, not proven", c["ink"]),
        (sent, "sent for verification", "waiting for confirmation", c["sent"]),
        (ok, "new joins confirmed", "by a specialist", c["ok"]),
    ]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">',
        f'<title id="t">{n} candidate pairs, {sent} sent for verification, {ok} new joins confirmed. {d["date"]}</title>',
        '<style>text{font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}</style>',
        f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>',
    ]
    for i, (number, name, note, colour) in enumerate(columns):
        x = PAD + i * 316
        out += [
            f'<text x="{x}" y="66" font-size="64" font-weight="700" fill="{colour}">{number}</text>',
            f'<text x="{x}" y="96" font-size="19" font-weight="650" fill="{c["ink"]}">{name}</text>',
            f'<text x="{x}" y="118" font-size="14" fill="{c["muted"]}">{note}</text>',
        ]
    step = min(48, (W - 2 * PAD) / n)
    k = step / 40
    for i in range(n):  # confirmed first, then sent, then the rest
        colour = c["ok"] if i < ok else c["sent"] if i < sent else c["none"]
        fill = f'fill="{colour}"' if i < sent else f'fill="none" stroke="{colour}" stroke-width="2"'
        out.append(
            f'<g transform="translate({PAD + i * step:.1f} 146) scale({k:.3f})" {fill} stroke-linejoin="round">'
            '<path d="M4 1H15L12 9L17 17L12 26L16 35L13 43H4Q1 43 1 40V4Q1 1 4 1Z"/>'
            '<path d="M20 1H29Q32 1 32 4V40Q32 43 29 43H18L21 35L17 26L22 17L17 9Z"/></g>'
        )
    out.append(f'<text x="{PAD}" y="216" font-size="13" fill="{c["muted"]}">One tablet = one pair of fragments. {d["date"]}</text>')
    return "\n".join(out) + "\n</svg>\n"


def built():
    d = json.loads((ASSETS / "progress.json").read_text(encoding="utf-8"))
    return {ASSETS / name: draw(d, colours) for name, colours in THEMES.items()}


if __name__ == "__main__":
    for path, new in built().items():
        path.write_text(new, encoding="utf-8")
        print("written:", path.name)
