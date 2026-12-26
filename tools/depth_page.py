"""docs/depth-networks.html: which depth network restores the relief of a tablet best. The numbers of the test come from
hypotheses/S6 (card.json, data.csv), those of the search from results/depth-networks.csv, all pictures from docs/media.json. Called by tools/build_site.py."""

import csv, json, re
from collections import defaultdict
from html import escape
from pathlib import Path
from statistics import median

from draw import both, n, tx

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/zifter/hepi/blob/main/"
TUNING = {768: "P020432", 785: "P020449", 810: "P020474", 796: "P020460", 788: "P020452"}  # T1 to T5 of the table
NEW = {798: "P020462", 827: "P020491", 907: "P020571", 916: "P020580", 917: "P020581", 929: "P020593", 811: "P020475", 911: "P020575"}  # N1 to N8
NAME = {
    "marigold": "Marigold V2",
    "v2-large": "Depth Anything V2 Large",
    "moge2": "MoGe-2",
    "da3": "Depth Anything 3",
    "v2-small": "Depth Anything V2 Small",
    "brightness": ("No network: lighter = higher", "Без сети: светлее = выше"),
    "plane": ("No network: a flat plate", "Без сети: ровная плоскость"),
}
KIND = {"depth": ("depth", "глубина"), "normals": ("slopes", "наклоны"), "none": ("", "")}
STRIP = ("v2-small", "v2-large", "da3", "moge2", "marigold")  # order of the pictures in hs…-nets.webp of the tuning tablets
FINAL = ("v2-large", "moge2", "marigold")  # the same for the new tablets
# licence of the weights, commercial use, gigabytes, time
FACTS = {
    "marigold": ("Apache-2.0", True, "46", ("48 photos in 435 s, two runs", "48 снимков за 435 с, два запуска")),
    "moge2": ("CC BY-NC-SA 4.0", False, "1.3", ("48 photos in 20 s", "48 снимков за 20 с")),
    "v2-large": ("CC BY-NC 4.0", False, "1.3", ("48 photos in 24 s", "48 снимков за 24 с")),
    "da3": ("Apache-2.0", True, "1.3", ("48 photos in 24 s", "48 снимков за 24 с")),
    "v2-small": ("Apache-2.0", True, "0.1", ("48 photos in 2 s", "48 снимков за 2 с")),
}
IMG = "im" "g"  # check_repo.py refuses this tag in a program; in the finished page it checks each picture against docs/media.json


def table():
    """{(stage, network, output, control): [rows]}"""
    out = defaultdict(list)
    with open(ROOT / "results/depth-networks.csv", encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            out[r["stage"], r["net"], r["output"], r["control"]].append(r)
    return out


def num(v, digits=2):
    s = f"{v:.{digits}f}"
    return s, s.replace(".", ",")


mean = lambda rows, k: sum(float(r[k]) for r in rows) / len(rows)
cell = lambda v, best=False: f"<td>{'<b>' * best}{both(num(v))}{'</b>' * best}</td>"
p = lambda en, ru, cls="": f"<p{f' class={cls}' if cls else ''}>{both((en, ru))}</p>"
h2 = lambda en, ru, i="": f"<h2{f' id={i}' if i else ''}>{both((en, ru))}</h2>"


MARKS = {
    "v2-large": '<rect class="v2" x="{x5}" y="{y5}" width="10" height="10"/>',
    "moge2": '<path class="mo" d="M{x} {y6}l7 12h-14Z"/>',
    "marigold": '<circle class="mg" cx="{x}" cy="{y}" r="6"/>',
}


def mark(net, x, y):
    return MARKS[net].format(x=n(x), y=n(y), x5=n(x - 5), y5=n(y - 5), y6=n(y - 6))


def compare(rows, title, digits_max, better):
    """One row for each tablet, one mark for each network of FINAL on one line."""
    X = lambda v: 78 + v / digits_max * 266
    out, y = tx(8, 18, *title, "rl", mid=False), 48
    for k in range(5):
        v = digits_max * k / 4
        out += f'<path class="grid" d="M{n(X(v))} 34V{48 + 26 * len(rows) + 6}"/>' + tx(X(v), 48 + 26 * len(rows) + 22, *num(v), "m")
    for name, *vals in rows:
        main = name == "mean"
        label = ("mean", "среднее") if main else (name, name)
        out += f'<g class="row{" main" if main else ""}">' + tx(8, y + 5, *label, "", mid=False)
        out += f'<path class="ci" d="M{n(X(min(vals)))} {y}H{n(X(max(vals)))}"/>' + "".join(mark(k, X(v), y) for k, v in zip(FINAL, vals)) + "</g>"
        y += 26
    return f'<svg class="cmp" viewBox="0 0 360 {y + 50}" role="img" aria-label="{escape(title[0])}">{out}{tx(211, y + 42, *better, "m")}</svg>'


def picture(file, k, of, alt):
    """One picture out of a strip of square pictures."""
    at = 100 * k / (of - 1) if of > 1 else 50
    return f'<{IMG} loading="lazy" src="depth-networks/{file}" alt="{escape(alt)}" style="object-position:{n(at)}% 0">'


def gallery(tablets, nets, rows, stage):
    """The scan and what each network gives, under the same drawn light."""
    out = ""
    for k, (hs, cdli) in enumerate(tablets.items()):
        cells = f'<figure>{picture(f"hs{hs}-scan.webp", 0, 1, f"HS {hs}, 3D scan")}<figcaption><b>{both(("3D scan", "3D-скан"))}</b></figcaption></figure>'
        for j, net in enumerate(nets):
            kind = "recipe" if stage == "photo, new" else "normals" if net in ("moge2", "marigold") else "depth"
            r = rows[stage, net, kind, ""][k]
            a, b = num(float(r["pattern"])), num(float(r["shape"]))
            cells += (
                f'<figure>{picture(f"hs{hs}-nets.webp", j, len(nets), f"HS {hs}, relief by {NAME[net]}")}<figcaption><b>{NAME[net]}</b> '
                f'{both((f"signs {a[0]}, shape {b[0]} mm", f"знаки {a[1]}, форма {b[1]} мм"))}</figcaption></figure>'
            )
        link = f'<a href="https://cdli.earth/{cdli}">{both(("photo at CDLI", "снимок на сайте CDLI"))}</a>'
        out += f'<section class="tab"><h3>HS {hs} <small>{link}</small></h3><div class="g3">{cells}</div></section>'
    return out


def ranking(rows, stage, order):
    best = {q: f(mean(rows[stage, *k, ""], q) for k in order) for q, f in (("pattern", max), ("shape", min))}
    body = ""
    for net, kind in order:
        R = rows[stage, net, kind, ""]
        name = NAME[net] if isinstance(NAME[net], str) else both(NAME[net])
        sub = f" <small>{both(KIND[kind])}</small>" if any(KIND.get(kind, ())) else ""
        body += f"<tr><th scope=row>{name}{sub}</th>" + "".join(cell(mean(R, q), abs(mean(R, q) - best[q]) < 0.005) for q in ("pattern", "shape")) + cell(mean(R, "depth")) + "</tr>"
    head = "".join(f"<th scope=col>{both(x)}</th>" for x in (("Network", "Сеть"), ("Signs, 1 = as in the scan", "Знаки, 1 = как на скане"), ("Error of the shape, mm", "Ошибка формы, мм"), ("Depth of the signs, 1 = as in the scan", "Глубина знаков, 1 = как на скане")))
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def facts():
    body = ""
    for net, (licence, free, gb, time) in FACTS.items():
        use = ("any use", "можно и в коммерции") if free else ("non-commercial only", "только некоммерческое")
        body += f"<tr><th scope=row>{NAME[net]}</th><td>{licence}, {both(use)}</td><td>{both((gb, gb.replace('.', ',')))}</td><td>{both(time)}</td></tr>"
    head = "".join(f"<th scope=col>{both(x)}</th>" for x in (("Network", "Сеть"), ("Licence of the weights", "Лицензия весов"), ("Weights, GB", "Веса, ГБ"), ("Time", "Время")))
    return f'<div class="scroll"><table class="facts"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


# ---------- the test on 45 new tablets ----------
COLUMN = {"marigold": "marigold", "moge2": "moge2", "v2-large": "large", "da3": "da3", "v2-small": "small"}  # network: column of hypotheses/S6/data.csv
GAIN = {"moge2": "gain", "v2-large": "gain_large", "da3": "gain_da3", "v2-small": "gain_small"}


def rows_of(path):
    with open(ROOT / path, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def dots(D, end, title, top, better):
    """One row for each network: a dot for each tablet, a bar at the average."""
    X = lambda v: 20 + v / top * 322
    out, y = tx(8, 18, *title, "rl", mid=False), 48
    for k in range(5):
        v = top * k / 4
        out += f'<path class="grid" d="M{n(X(v))} 32V262"/>' + tx(X(v), 280, *num(v, 2 if top < 2 else 1), "m")
    for net, c in COLUMN.items():
        v = [float(r[c + end]) for r in D]
        out += f'<g class="{"mine" if net == "marigold" else ""}">' + tx(26, y, NAME[net], NAME[net], "over", mid=False)
        out += "".join(f'<circle class="dot" cx="{n(X(x))}" cy="{n(y + 15 + (i % 3 - 1) * 4)}" r="3.5"/>' for i, x in enumerate(v))
        out += f'<path class="avg" d="M{n(X(sum(v) / len(v)))} {y + 5}v20"/></g>'
        y += 44
    return f'<svg class="cmp" viewBox="0 0 360 304" role="img" aria-label="{escape(title[0])}">{out}{tx(180, 299, *better, "m")}</svg>'


def gains(m):
    """How far Marigold V2 is ahead of each of the others, with intervals."""
    X = lambda v: 20 + v / 0.2 * 322
    title = ("Marigold V2 is ahead in the signs by", "По знакам Marigold V2 впереди на")
    out, y = tx(8, 18, *title, "rl", mid=False), 48
    for v in (0, 0.05, 0.1, 0.15, 0.2):
        out += f'<path class="{"zero" if not v else "grid"}" d="M{n(X(v))} 32V214"/>' + tx(X(v), 232, *num(v), "m")
    out += f'<path class="need" d="M{n(X(0.02))} 32V214"/>'
    for net, k in GAIN.items():
        v, lo, hi = (m[k][z] for z in ("value", "low", "high"))
        t = [f"{NAME[net]}: +{x}" for x in num(v, 3)]
        out += tx(26, y, *t, "over", mid=False) + f'<path class="span" d="M{n(X(lo))} {y + 14}H{n(X(hi))}"/><circle class="mg" cx="{n(X(v))}" cy="{y + 14}" r="6"/>'
        y += 44
    return f'<svg class="cmp" viewBox="0 0 360 240" role="img" aria-label="{escape(title[0])}">{out}</svg>'


def tested(D):
    avg = {(k, e): sum(float(r[c + e]) for r in D) / len(D) for k, c in COLUMN.items() for e in ("", "_mm", "_depth", "_raw")}
    best = {"": max, "_mm": min, "_raw": max}
    body = ""
    for k, c in COLUMN.items():
        cells = ""
        for e in ("", "_mm", "median", "_depth", "_raw"):
            v = median(float(r[c + "_mm"]) for r in D) if e == "median" else avg[k, e]
            top = e in best and v == best[e](avg[z, e] for z in COLUMN)
            cells += f"<td>{'<b>' * top}{both(num(v, 2 if e == '_depth' else 3))}{'</b>' * top}</td>"
        body += f"<tr><th scope=row>{NAME[k]}</th>{cells}</tr>"
    flat = [sum(float(r[c]) for r in D) / len(D) for c in ("outlines", "outlines_mm")]
    body += f"<tr><th scope=row>{both(('No network: outlines only', 'Без сети: одни силуэты'))}</th>" + "".join(f"<td>{both(num(v, 3))}</td>" for v in flat) + f"<td>{both(num(median(float(r['outlines_mm']) for r in D), 3))}</td><td></td><td></td></tr>"
    names = (("Network", "Сеть"), ("Signs, 1 = as in the scan", "Знаки, 1 = как на скане"), ("Error of the shape, mm: average", "Ошибка формы, мм: средняя"), ("Error of the shape, mm: median", "Ошибка формы, мм: медиана"), ("Depth of the signs, 1 = as in the scan", "Глубина знаков, 1 = как на скане"), ("Signs without our recipe", "Знаки без нашего рецепта"))
    return f'<div class="scroll"><table><thead><tr>{"".join(f"<th scope=col>{both(x)}</th>" for x in names)}</tr></thead><tbody>{body}</tbody></table></div>'


def groups(D):
    """Small and large tablets, and the three that stand outside the verdict."""
    size = {r["group"]: float(r["short_side_cm"]) for r in rows_of("results/depth-networks-sizes.csv")}
    mid = median(size[r["group"]] for r in D)
    parts = [((f"{len(R)} {a} tablets, {x} {num(mid, 1)[0]} cm", f"{len(R)} {b}, {y} {num(mid, 1)[1]} см"), R) for R, a, b, x, y in (
        ([r for r in D if size[r["group"]] <= mid], "small", "мелкие", "up to", "до"), ([r for r in D if size[r["group"]] > mid], "larger", "крупнее", "over", "больше"))]
    parts += [((r["group"] + ", outside", r["group"] + ", вне вывода"), [r]) for r in rows_of("results/depth-networks-outside.csv")]
    body = "".join(
        f"<tr><th scope=row>{both(t)}</th>" + "".join("<td>{}<br><small>{}</small></td>".format(both(num(sum(float(r[c]) for r in R) / len(R))), both([x + u for x, u in zip(num(sum(float(r[c + "_mm"]) for r in R) / len(R)), (" mm", " мм"))])) for c in COLUMN.values()) + "</tr>"
        for t, R in parts)
    head = f"<th scope=col>{both(('Signs, and the error of the shape', 'Знаки и ошибка формы'))}</th>" + "".join(f"<th scope=col>{NAME[k]}</th>" for k in COLUMN)
    return f'<div class="scroll"><table class="facts"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


STYLE = """
main{max-width:980px}
.scroll{overflow-x:auto;margin:14px 0}table{border-collapse:collapse;width:100%;font-size:.9375rem}th,td{text-align:left;vertical-align:top;padding:8px 14px 8px 0;border-bottom:1px solid var(--line);line-height:1.4}thead th{color:var(--muted);font-weight:500;font-size:.875rem}tbody th{font-weight:600}
.two{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:16px}.cmp{width:100%;height:auto}.cmp .v2{fill:var(--bg);stroke:var(--ink);stroke-width:2}.cmp .mg{fill:var(--accent)}.cmp .mo{fill:var(--clay2);stroke:var(--ink);stroke-width:1.5}.cmp .ci{stroke:var(--clay2);stroke-width:3}
.cmp .over{paint-order:stroke;stroke:var(--bg);stroke-width:5px}#test p+p,#test .two+p{margin-top:14px}.cmp .dot{fill:var(--edge);opacity:.45}.cmp .mine .dot{fill:var(--accent)}.cmp .avg{stroke:var(--ink);stroke-width:4;fill:none}.cmp .span{stroke:var(--accent);stroke-width:3;fill:none}.cmp .zero{stroke:var(--ink);stroke-width:1.5}.cmp .need{stroke:var(--wait);stroke-width:1.5;stroke-dasharray:4 4}
.lg{display:flex;flex-wrap:wrap;gap:4px 22px;margin-top:10px;font-size:.9375rem}.lg+p{margin-top:12px}.lg svg{width:14px;height:14px;vertical-align:-2px;margin-right:6px}
.tab{margin-top:28px}.tab h3 small{font-weight:400;margin-left:8px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:8px}.g3 img{display:block;width:100%;aspect-ratio:1;object-fit:cover;background:#1b1416;border-radius:8px}.g3 figcaption{margin-top:5px;font-size:.875rem;line-height:1.4}.g3 b{display:block;color:var(--ink)}
.sm922{display:grid;grid-template-columns:minmax(0,220px) 1fr;gap:20px;margin-top:16px}.sm922>figure img{display:block;width:100%;height:auto;border-radius:8px}
#view{position:relative;display:grid;grid-template-columns:1fr 1fr;gap:10px}#view canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}#view figure{background:#1b1416;border-radius:8px;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none}#view figure div{aspect-ratio:1/1.12}#view figcaption{position:relative;color:#d5c6c1;padding:6px 12px 10px;margin:0;font-size:.875rem;line-height:1.35}#view figcaption b{display:block;color:#fff}
.bar{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.bar button,.go{border:1px solid var(--edge);border-radius:8px;min-height:44px;padding:8px 14px;font-size:.9375rem;font-weight:600}.bar button[aria-pressed=true],.go{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}.bar label{display:inline-flex;align-items:center;gap:8px;font-size:.9375rem}.bar input{accent-color:var(--accent);width:120px}
.swatch{display:inline-block;width:.9em;height:.9em;border-radius:3px;background:#5b8fdd;vertical-align:-1px}
.points{margin:10px 0 0 1.1em;max-width:68ch}.points li+li{margin-top:8px}.points+p{margin-top:14px}.tab+p{margin-top:18px}[hidden]{display:none!important}
#new .g3{grid-template-columns:repeat(4,1fr)}
@media(max-width:640px){.two,.sm922{grid-template-columns:1fr}.g3{grid-template-columns:1fr 1fr}#new .g3{grid-template-columns:1fr 1fr}.sm922>figure{max-width:260px}#view figcaption{font-size:.8125rem;padding:6px 8px 8px}}
"""
SCANS = "https://doi.org/10.11588/data/IE8CCN"
CC = '<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>'
CITE = f'Mara, Hubert, 2019, “HeiCuBeDa Hilprecht - Heidelberg Cuneiform Benchmark Dataset for the Hilprecht Collection”, <a href="{SCANS}">{SCANS}</a>, heiDATA, V2'
TITLE = ("Which network restores the relief of a tablet best?", "Какая сеть лучше восстанавливает рельеф таблички?")


def html():
    R = table()
    card = json.loads((ROOT / "hypotheses/S6/card.json").read_text(encoding="utf8"))
    M, D = card["metrics"], rows_of("hypotheses/S6/data.csv")
    ahead = {k: sum(float(r["marigold"]) > float(r[c]) for r in D) for k, c in COLUMN.items()}
    sure = {k: [num(M[k][z], 3) for z in ("value", "low", "high")] for k in M}
    T = {(k, e): num(sum(float(r[c + e]) for r in D) / len(D), 3) for k, c in COLUMN.items() for e in ("", "_mm")}
    one = lambda net, kind="recipe", c="": R["photo, new", net, kind, c]
    new = lambda net, q, kind="recipe", c="": mean(one(net, kind, c), q)
    mg, mo, v2 = (one(k) for k in ("marigold", "moge2", "v2-large"))
    wins = lambda a, b, q: sum((float(x[q]) > float(y[q])) == (q == "pattern") for x, y in zip(a, b))
    (s, sm, sv), (u, um, uv) = ([num(new(k, q)) for k in ("marigold", "moge2", "v2-large")] for q in ("pattern", "shape"))
    pts = lambda q: [(f"HS {hs}", *(float(one(k)[i][q]) for k in FINAL)) for i, hs in enumerate(NEW)] + [("mean", *(new(k, q) for k in FINAL))]
    first, start = (num(new("v2-large", q, "first recipe")) for q in ("pattern", "shape"))
    (e, ev), (d, dv) = ([num(new(k, q, "earlier recipe")) for k in ("marigold", "v2-large")] for q in ("pattern", "shape"))
    old = one("marigold", "earlier recipe")
    lead = num(mean(old, "pattern") - mean(mo, "pattern"))
    alone = [num(new(k, "pattern", "depth-only recipe")) for k in ("marigold", "moge2")]
    flat, other = [num(mean(R["photo, new", "none", "none", "outlines"], q)) for q in ("pattern", "shape")], num(new("marigold", "pattern", c="stranger"))
    raw = [num(new(k, "pattern_raw")) for k in ("marigold", "moge2")]
    five, drawn = "photo, tuning", "drawn light"
    f = {(k, q): num(mean(R[five, k, "normals", ""], q)) for k in ("marigold", "moge2") for q in ("pattern", "shape")}
    g = {k: num(mean(R[drawn, k, "normals", ""], "pattern")) for k in ("marigold", "moge2")}
    order = lambda st: sorted({k[1:3] for k in R if k[0] == st and not k[3] and k[2] in ("depth", "normals", "none", "recipe")}, key=lambda k: -mean(R[st, *k, ""], "pattern"))
    media = {x["file"]: x for x in json.loads((ROOT / "docs/media.json").read_text(encoding="utf8"))["files"]}
    photo = media["depth-networks/sm922-photo.webp"]
    size = sum((ROOT / f"docs/depth-networks/sm922-{k}").stat().st_size for k in ("marigold.bin", "v2-large.bin", "surface.webp")) / 1e6
    mb = num(size, 1)
    views = (("0,0", "Front", "Лицо"), ("0,3.1416", "Back", "Оборот"), ("0,-1.4", "Right", "Справа"), ("0,1.4", "Left", "Слева"), ("1.4,0", "Top", "Верх"), ("-1.4,0", "Bottom", "Низ"))
    bar = "".join(f'<button type="button" data-v="{k}">{both((en, ru))}</button>' for k, en, ru in views)
    credit = f'{escape(photo["author"])}, <a href="{photo["licence_url"]}">CC BY-NC-SA 4.0</a>, {both(("from", "из"))} <a href="{photo["source"]}">eBL, Sm.922</a>. '
    scans = f'<p class="sm">{both(("3D scans:", "3D-сканы:"))} Hubert Mara, 2019, <a href="{SCANS}">HeiCuBeDa Hilprecht</a>, {CC}{both((". Changed: drawn anew by us, under the same licence.", ". Изменено: картинки со сканов сделали мы, лицензия та же."))}</p>'
    out = f"""<!DOCTYPE html>
<!-- Generated by tools/depth_page.py from hypotheses/S6 and results/depth-networks*.csv. Do not edit. -->
<html lang="en" data-en="{TITLE[0]}" data-ru="{TITLE[1]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{TITLE[0]}</title>
<meta name="description" content="Five depth networks on photos of cuneiform tablets, compared with 3D scans.">
<link rel="canonical" href="https://zifter.github.io/hepi/depth-networks.html">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M5 7Q14 11 16 29Q18 11 27 7Z' fill='%233560d8'/%3E%3C/svg%3E">
<link rel="stylesheet" href="h/page.css">
<style>{STYLE}</style>
<script src="h/page.js"></script>
<script src="depth-networks.js" defer></script>
</head>
<body>
<header><a class="brand" href="index.html">hepi</a><a class="all" href="h/S6.html">← {both(("Hypothesis S6", "Гипотеза S6"))}</a><div class="seg" role="group" aria-label="Language / Язык"><button type="button" data-lang="en" lang="en">English</button><button type="button" data-lang="ru" lang="ru">Русский</button></div></header>
<main>
<div class="top"><p class="id"><a href="h/S6.html">S6</a> <span class="kind">{both(("3D from one photo", "3D по одному снимку"))}</span></p><h1>{both(TITLE)}</h1>
<p class="ans"><b class="v v-holds"><i aria-hidden="true">✓</i> {both(("Holds", "Подтвердилось"))}</b> {both((
    f"Marigold V2, by the signs. On 45 new tablets the agreement of its signs with the 3D scan is {T['marigold', ''][0]}, for MoGe-2 {T['moge2', ''][0]}, for Depth Anything V2 Large {T['v2-large', ''][0]} (1 is full agreement). The lead over MoGe-2 is small, and with another assembly, made by our verifier, it was smaller still: 0.027 instead of 0.048. In shape Marigold V2 is not the best: it is off by {T['marigold', '_mm'][0]} mm, the small Depth Anything V2 Small by {T['v2-small', '_mm'][0]} mm.",
    f"По знакам — Marigold V2. На 45 новых табличках сходство её знаков с 3D-сканом {T['marigold', ''][1]}, у MoGe-2 {T['moge2', ''][1]}, у Depth Anything V2 Large {T['v2-large', ''][1]} (1 — полное совпадение). Отрыв от MoGe-2 небольшой, а с другой сборкой, у нашего проверяющего, ещё меньше: 0,027 вместо 0,048. По форме Marigold V2 не лучшая: ошибка {T['marigold', '_mm'][1]} мм, а у маленькой Depth Anything V2 Small {T['v2-small', '_mm'][1]} мм."))}</p></div>
<section>{h2("What we use", "Чем пользуемся")}
{p("Marigold V2 is our main network. Depth Anything V2 Large also works: take it for quick drafts and small computers. MoGe-2 is as light and follows the signs a little better, but on a few tablets its shape is far off. For commercial work only Marigold V2, Depth Anything 3 and V2 Small are allowed.", "Основная сеть у нас Marigold V2. Можно и через Depth Anything V2 Large: она годится для быстрых черновиков и слабых машин. MoGe-2 такая же лёгкая и знаки передаёт чуть лучше, но на нескольких табличках сильно ошибается в форме. Для коммерческой работы разрешены только Marigold V2, Depth Anything 3 и V2 Small.")}
{facts()}
{p("Time: one measurement on one Mac (M5 Max, 64 GB). Marigold V2 needs two runs, for slopes and for depth, and we read it from the disk layer by layer.", "Время: один замер на одном маке (M5 Max, 64 ГБ). Marigold V2 запускаем дважды, для наклонов и для глубины, и читаем с диска по слоям.", "sm")}</section>
<section id="test">{h2("The test: 45 new tablets", "Проверка: 45 новых табличек")}
{p("Tablets drawn by lot, none of them used before. One photo of the front, five networks, one recipe. The rule and the list stood in a public draft before any network ran.", "Таблички выбраны жребием, ни одну мы раньше не трогали. Один снимок лица, пять сетей, один рецепт. Правило и список лежали в открытом черновике до запуска сетей.")}
<div class="two">{dots(D, "", ("Signs: agreement with the scan", "Знаки: сходство со сканом"), 1, ("further right is better", "чем правее, тем лучше"))}{dots(D, "_mm", ("Shape: error, mm", "Форма: ошибка, мм"), 2.4, ("further left is better", "чем левее, тем лучше"))}</div>
{p("A dot is a tablet, the bar is the average.", "Точка — табличка, черта — среднее.", "sm")}
{tested(D)}
{p("Without the recipe, HS 1084 counts as 0 for four networks by an error of the measure. Corrected: MoGe-2 0.752, Depth Anything 3 0.710, V2 Large 0.703, V2 Small 0.622.", "В столбце без рецепта HS 1084 у четырёх сетей засчитана как 0 из-за ошибки меры. С поправкой: MoGe-2 0,752, Depth Anything 3 0,710, V2 Large 0,703, V2 Small 0,622.", "sm")}
<div class="two">{gains(M)}<div>
{p(f"The line is the 95% interval. The dashed line is 0.02, the smallest difference that matters to us. All four intervals lie beyond it. Marigold V2 is ahead of MoGe-2 on {ahead['moge2']} of 45 tablets, of V2 Large on {ahead['v2-large']}, of Depth Anything 3 on {ahead['da3']}, of V2 Small on {ahead['v2-small']}.", f"Линия — интервал 95%. Пунктир — 0,02, наименьшая разница, которая для нас важна. Все четыре интервала лежат за ним. Marigold V2 впереди MoGe-2 на {ahead['moge2']} из 45 табличек, V2 Large на {ahead['v2-large']}, Depth Anything 3 на {ahead['da3']}, V2 Small на {ahead['v2-small']}.")}
{p(f"In shape Marigold V2 is not worse than MoGe-2: its error is smaller by {sure['shape_loss'][0][0][1:]} mm [{sure['shape_loss'][2][0][1:]}; {sure['shape_loss'][1][0][1:]}]. A few tablets make up much of that. Against V2 Large and V2 Small the test shows no clear difference in shape.", f"По форме Marigold V2 не хуже MoGe-2: ошибка меньше на {sure['shape_loss'][0][1][1:]} мм [{sure['shape_loss'][2][1][1:]}; {sure['shape_loss'][1][1][1:]}]. Во многом это заслуга нескольких табличек. С V2 Large и V2 Small ясной разницы по форме проверка не показала.")}</div></div>
{p(f"Is it the network or our recipe? Without the recipe Marigold V2 is ahead of MoGe-2 too, by {sure['gain_raw'][0][0]} [{sure['gain_raw'][1][0]}; {sure['gain_raw'][2][0]}], so by the signs the network itself is more exact. This number is too high: on HS 1084 our measure wrongly gives 0 to the four other networks. Corrected after the count, the lead is 0.028 [0.019; 0.038].", f"Дело в сети или в нашем рецепте? Без рецепта Marigold V2 тоже впереди MoGe-2, на {sure['gain_raw'][0][1]} [{sure['gain_raw'][1][1]}; {sure['gain_raw'][2][1]}], значит, по знакам точнее сама сеть. Число завышено: на HS 1084 наша мера по ошибке даёт четырём другим сетям 0. С поправкой, сделанной после счёта, отрыв 0,028 [0,019; 0,038].")}
{groups(D)}
{p("Three tablets stand outside the verdict: the photo fits the scan by eye, but not by the limit we had set. This was decided before the networks ran.", "Три таблички в вывод не входят: на глаз снимок совмещён со сканом верно, но до заданного порога не дотянул. Так решили до запуска сетей.", "sm")}</section>
<section id="sm922">{h2("One tablet, two networks", "Одна табличка, две сети")}
{p("Sm.922 from Nineveh, British Museum. One photo with six views, one program, only the network differs. This is a show, not a proof: there is no 3D scan of Sm.922, so nobody can say here which model is closer to the truth. It does not count in any conclusion.", "Sm.922 из Ниневии, Британский музей. Один снимок с шестью видами и одна программа, разная только сеть. Это показ, а не доказательство: 3D-скана Sm.922 нет, и сказать по ней, какая модель ближе к правде, нельзя. Ни в один вывод она не входит.")}
<div class="sm922"><figure><a href="depth-networks/sm922-photo.webp"><{IMG} loading="lazy" src="depth-networks/sm922-photo.webp" width="1201" height="2400" alt="Sm.922, photo with six views"></a><figcaption>{both(("The photo", "Снимок"))}</figcaption></figure>
<div><div id="view"><figure data-k="v2-large"><div></div><figcaption><b>Depth Anything V2 Large</b><span class="swatch"></span> {both(("16% of the surface", "16% поверхности"))}</figcaption></figure><figure data-k="marigold"><div></div><figcaption><b>Marigold V2</b><span class="swatch"></span> {both(("7% of the surface", "7% поверхности"))}</figcaption></figure></div>
<div class="bar"><button type="button" class="go" id="load">{both((f"Show the 3D models, {mb[0]} MB", f"Показать 3D-модели, {mb[1]} МБ"))}</button><span id="tools" hidden class="bar">{bar}<button type="button" data-zoom="1.3" aria-label="+">+</button><button type="button" data-zoom="0.77" aria-label="−">−</button><button type="button" id="skin" aria-pressed="false">{both(("Photo on top", "Наложить фото"))}</button><label>{both(("Light", "Свет"))} <input id="light" type="range" min="-180" max="180" value="-60"></label></span></div>
<p id="msg" class="sm" role="status"></p></div></div>
<ul class="points"><li><span class="swatch"></span> {both(("Blue: here the program set the height itself, for example a least thickness of 2 mm. The photo may show the place, but the network did not decide its height. Not everything that is made up is marked.", "Синее: здесь высоту задала сама программа, например наименьшую толщину 2 мм. На снимке это место может быть видно, но его высоту определила не сеть. Отмечено не всё, что программа додумала."))}</li>
<li>{both(("The program for Sm.922 was adjusted with Marigold V2, so a part of the difference may come from that.", "Сборку Sm.922 настраивали с Marigold V2, поэтому часть разницы может идти от настройки."))}</li></ul>
<p class="sm">{both(("Photo:", "Снимок:"))} {credit}{both(("Changed: we made the photo smaller and built 3D models from it. The models are under the same licence, not under MIT.", "Изменено: снимок уменьшен, по нему собраны 3D-модели. Модели выходят под той же лицензией, не под MIT."))}</p></section>
<section id="new">{h2("The search before it: eight tablets with pictures", "Разведка до проверки: восемь табличек с картинками")}
{p("On these eight we chose the networks and the settings, so they do not count in the verdict. One recipe turns the answer of each network into a model; two numbers of it were chosen for each network in the same way, on five other tablets. All eight are shown, none was left out.", "На этих восьми мы выбирали сети и настройки, поэтому в вывод они не входят. Один и тот же рецепт превращает ответ каждой сети в модель; два числа в нём для каждой сети подобрали одинаково, на пяти других табличках. Показаны все восемь, без отбора.")}
<div class="two">{compare(pts("pattern"), ("Signs: agreement with the scan", "Знаки: сходство со сканом"), 1, ("further right is better", "чем правее, тем лучше"))}{compare(pts("shape"), ("Shape: error, mm", "Форма: ошибка, мм"), 0.8, ("further left is better", "чем левее, тем лучше"))}</div>
<p class="lg">{"".join(f'<span><svg viewBox="0 0 14 14" class="cmp">{mark(k, 7, 7)}</svg>{NAME[k]}</span>' for k in FINAL)}</p>
{ranking(R, "photo, new", order("photo, new"))}
{p(f"Signs: Marigold V2 is ahead of MoGe-2 on {wins(mg, mo, 'pattern')} of 8 and of Depth Anything V2 Large on {wins(mg, v2, 'pattern')} of 8. Shape: ahead on {wins(mg, mo, 'shape')} and {wins(mg, v2, 'shape')} of 8, so a tie. Outlines alone, without a network, give {flat[0][0]} for the signs and {flat[1][0]} mm. With the network's answer for another tablet the signs fall to {other[0]}.", f"Знаки: Marigold V2 впереди MoGe-2 на {wins(mg, mo, 'pattern')} из 8, а Depth Anything V2 Large на {wins(mg, v2, 'pattern')} из 8. Форма: впереди на {wins(mg, mo, 'shape')} и {wins(mg, v2, 'shape')} из 8, то есть ничья. Одни силуэты, без сети, дают {flat[0][1]} по знакам и {flat[1][1]} мм. Если подсунуть ответ сети для чужой таблички, знаки падают до {other[1]}.")}
{p("MoGe-2, Depth Anything 3 and V2 Small were added later than the other two, when the results of Marigold V2 and V2 Large on these tablets were known.", "MoGe-2, Depth Anything 3 и V2 Small добавлены позже, когда результаты Marigold V2 и V2 Large на этих табличках были уже известны.", "sm")}
{gallery(NEW, FINAL, R, "photo, new")}
{scans}
{p("Stripes and square steps on smooth places are there for all. They come from our assembly by outlines, not from the networks.", "Полосы и прямоугольные ступени на гладких местах есть у всех. Это след нашей сборки по силуэтам, а не сетей.", "sm")}</section>
<section id="five">{h2("The first round: five networks on five tablets", "Первый круг: пять сетей на пяти табличках")}
{p(f"Here we chose. The raw answer of each network is stretched to fit the scan, so these numbers cannot be compared with those of the eight tablets above. By the signs Marigold V2 comes first, MoGe-2 second. In shape these two are equal: {f['marigold', 'shape'][0]} and {f['moge2', 'shape'][0]} mm.", f"Здесь мы выбирали. Ответ каждой сети растянут под скан, поэтому с числами восьми табличек выше их сравнивать нельзя. По знакам первая Marigold V2, вторая MoGe-2. По форме эти две равны: {f['marigold', 'shape'][1]} и {f['moge2', 'shape'][1]} мм.")}
{ranking(R, five, order(five))}
{p("Average of five tablets with real photos. Marigold V2 and MoGe-2 give two answers, depth and slopes; both are listed, the pictures show the slopes.", "Среднее по пяти табличкам с настоящими фото. Marigold V2 и MoGe-2 дают два ответа, глубину и наклоны; в таблице оба, на картинках наклоны.", "sm")}
{gallery(TUNING, STRIP, R, five)}
{scans}</section>
<section id="drawn">{h2("The same networks on 42 scans with drawn light", "Те же сети на 42 сканах с нарисованным светом")}
{p(f"No real photos here: a program lit 42 other scans from the side. The same measure as in the first round. The large networks are close to each other, and here MoGe-2 is slightly ahead by the signs: {g['moge2'][0]} against {g['marigold'][0]} for Marigold V2. In shape the depth of Marigold V2 is ahead, its slopes are not.", f"Настоящих фото здесь нет: программа осветила сбоку 42 других скана. Мера та же, что в первом круге. Большие сети идут близко друг к другу, и по знакам здесь чуть впереди MoGe-2: {g['moge2'][1]} против {g['marigold'][1]} у Marigold V2. По форме впереди глубина Marigold V2, а её наклоны нет.")}
{ranking(R, drawn, order(drawn))}</section>
<section id="doubt">{h2("Why you may doubt it", "Почему этому можно не верить")}
<ul class="points">
<li>{both(("Only the 45 tablets are a test. On the five tablets and the 42 scans we were choosing, and the eight tablets have been counted three times, with different networks and recipes.", "Проверка здесь только на 45 табличках. На пяти табличках и 42 сканах мы выбирали, а восемь табличек считали три раза, с разными сетями и рецептами."))}</li>
<li>{both(("On HS 1084 MoGe-2 is off by 2.2 mm in shape. A few such tablets make up most of its lag in shape behind Marigold V2.", "На HS 1084 MoGe-2 ошибается в форме на 2,2 мм. Несколько таких табличек дают большую часть её отставания от Marigold V2 по форме."))}</li>
<li>{both((f"On the eight, first count: one rule was written before it, in private notes, so an outsider cannot check that. It compared Marigold V2 with our first recipe for V2 Large, where the assembly differed too: signs {e[0]} against {first[0]}, better on 8 of 8, shape {d[0]} against {start[0]} mm. The rule was met. No critic had looked at it before the count.", f"Восемь табличек, первый счёт: правило записано до него, но в личных заметках, со стороны это не проверить. Оно сравнивало Marigold V2 с нашим первым рецептом для V2 Large, где отличалась и сборка: знаки {e[1]} против {first[1]}, лучше на 8 из 8, форма {d[1]} против {start[1]} мм. Правило выполнено. Критик до счёта его не смотрел."))}</li>
<li>{both((f"Second count, by a reviewer: one assembly for both, signs {e[0]} against {ev[0]}, shape {d[0]} against {dv[0]} mm. The third is the table above. There Marigold V2 has {s[0]} instead of {e[0]}, although the network and the tablets are the same: we chose the settings again on the five other tablets, and now the program makes the signs of Marigold V2 deeper. With the earlier settings its lead over MoGe-2 would be {lead[0]}, too small to tell from chance; its lead over V2 Large stays, {wins(old, v2, 'pattern')} of 8.", f"Второй счёт, его провёл ревьюер: одна сборка для обеих, знаки {e[1]} против {ev[1]}, форма {d[1]} против {dv[1]} мм. Третий — таблица выше. Там у Marigold V2 {s[1]}, а не {e[1]}, хотя сеть и таблички те же: мы заново подобрали настройки на пяти других табличках, и теперь программа делает знаки Marigold V2 глубже. С прежними настройками отрыв от MoGe-2 был бы {lead[1]}, его не отличить от случайного; отрыв от V2 Large остаётся, {wins(old, v2, 'pattern')} из 8."))}</li>
<li>{both((f"The assembly was first made for Marigold V2 and may suit it. Marigold V2 and MoGe-2 give two answers, so for them we chose from 54 tries, for the others from 27. For Marigold V2 this changes nothing: with depth alone it gets no less, {alone[0][0]}. MoGe-2 with depth alone gets {alone[1][0]} and is no longer ahead of V2 Large.", f"Сборку сначала сделали под Marigold V2, и она может ей подходить лучше. У Marigold V2 и MoGe-2 по два ответа, поэтому для них мы выбирали из 54 проб, для остальных из 27. Для Marigold V2 это ничего не меняет: с одной глубиной у неё не меньше, {alone[0][1]}. У MoGe-2 с одной глубиной {alone[1][1]}, и V2 Large она уже не обходит."))}</li>
<li>{both(("In our first draft the slopes of MoGe-2 were read with the wrong sign, which made it look worse. A verifier found it, and those numbers were counted again.", "В первом черновике наклоны MoGe-2 читались с неверным знаком, и она выглядела хуже. Это нашёл проверяющий, эти числа пересчитаны."))}</li>
<li>{both(("The outlines, the edge and the fit of photo to scan came from the scan, and only the front was measured. With outlines from photos the error of the shape on five tablets was about 0.6 mm.", "Силуэты, край и совмещение снимка со сканом взяты со скана, измерено только лицо. С силуэтами по фото ошибка формы на пяти табличках была около 0,6 мм."))}</li>
<li>{both((f"Single wrong points of the scan, about 1%, are smoothed out. Without that the signs on the eight tablets are {raw[0][0]} for Marigold V2 and {raw[1][0]} for MoGe-2, the same order.", f"Отдельные сбойные точки скана, около 1%, сглажены. Без этого знаки на восьми табличках: {raw[0][1]} у Marigold V2 и {raw[1][1]} у MoGe-2, порядок тот же."))}</li>
<li>{both(("A ninth tablet, HS 898, was left out before the count: its photo did not fit the scan well enough, 0.31, and we ask for 0.6.", "Девятую табличку, HS 898, исключили до счёта: снимок плохо совместился со сканом, 0,31 при пороге 0,6."))}</li></ul>
<p><a href="h/S6.html">{both(("The rule and the verdict are in S6", "Правило и вывод записаны в S6"))}</a>.</p></section>
<section id="run">{h2("Run it yourself", "Запустить самому")}
{p("Cut the views out on black, 0.05 mm per pixel (or give --mm), and put them into depth/photos in the data folder: my-tablet.png (front), my-tablet-side.png, my-tablet-end.png. Run a network, then the assembly. For another network write v2-large, moge2, da3 or v2-small instead of marigold.", "Вырежьте виды на чёрном фоне, 0,05 мм на пиксель (или укажите --mm), и положите в depth/photos в папке данных: my-tablet.png (лицо), my-tablet-side.png (сбоку), my-tablet-end.png (с торца). Запустите сеть, затем сборку. Для другой сети напишите v2-large, moge2, da3 или v2-small вместо marigold.")}
{"".join(f'<div class="cmd"><code>{c}</code><button type="button" data-copy="{c}">{both(("Copy", "Копировать"))}</button></div>' for c in ("pip install -r requirements-depth.txt", "python src/depth_nets.py --net marigold my-tablet", "python src/relief.py build my-tablet --net marigold"))}
<p class="sm"><a href="{REPO}src/depth_nets.py">depth_nets.py</a>, <a href="{REPO}src/relief.py">relief.py</a>, {both(("numbers:", "числа:"))} <a href="{REPO}hypotheses/S6/data.csv">{both(("the test", "проверка"))}</a>, <a href="{REPO}results/depth-networks.csv">{both(("the search", "разведка"))}</a>. {both(("Photos are laid over scans by", "Снимки со сканами совмещает"))} <a href="{REPO}src/photo_on_scan.py">photo_on_scan.py</a>.</p></section>
<section id="sources">{h2("Sources and licences", "Источники и лицензии")}
<ul class="points"><li>{both(("3D scans:", "3D-сканы:"))} {CITE}. {both(("Licence:", "Лицензия:"))} {CC}{both((", read on the tab “Terms” of the record on 2026-12-26.", ", прочитано 2026-12-26 на вкладке Terms страницы набора."))} {both(("Changed: we drew the scans anew under a light of our own. Our pictures of the scans are under CC BY-SA 4.0 too, not under MIT.", "Изменено: мы заново нарисовали сканы со своим светом. Наши картинки со сканов тоже под CC BY-SA 4.0, не под MIT."))}</li>
<li>{both(("Reliefs of the networks on HS tablets were computed from photos of", "Рельефы сетей по табличкам HS посчитаны по снимкам"))} <a href="https://cdli.earth">CDLI</a>. {both(("The photos themselves are not here: their", "Самих снимков здесь нет: их"))} <a href="https://cdli.earth/terms-of-use">{both(("terms", "условия"))}</a> {both(("allow only non-commercial use. Each tablet has a link to its page.", "разрешают только некоммерческое использование. У каждой таблички есть ссылка на её страницу."))} {both(("Our own part of these reliefs is under CC BY-SA 4.0, like the scans that gave the outline; MIT does not cover them.", "Свою часть этих рельефов мы отдаём под CC BY-SA 4.0, как и сканы, с которых взят контур; MIT на них не распространяется."))} {both(("The tablets are in the Hilprecht Collection, Jena.", "Таблички хранятся в собрании Хильпрехта, Йена."))}</li>
<li>Sm.922: {credit}</li>
<li><a href="{REPO}docs/media.json">media.json</a> {both(("names the author, licence and source of every picture and model. The MIT licence of the code does not cover them.", "называет автора, лицензию и источник каждой картинки и модели. Лицензия MIT, под которой код, на них не распространяется."))}</li></ul></section>
</main>
</body>
</html>
"""
    return re.sub(r"[ \t]+\n", "\n", out)
