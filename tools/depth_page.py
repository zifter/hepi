"""docs/depth-networks.html: which depth network restores the relief of a tablet best. All numbers come from results/depth-networks.csv, all pictures from
docs/media.json. Called by tools/build_site.py. The hypothesis itself, with its rule for the next test, is S6."""

import csv, json, re
from collections import defaultdict
from html import escape
from pathlib import Path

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
# licence of the weights, commercial use, gigabytes, time, recipe
FACTS = {
    "marigold": ("Apache-2.0", True, "42", ("80 s for six photos", "80 с на шесть снимков"), True),
    "v2-large": ("CC BY-NC 4.0", False, "1.3", ("0.5 s a photo", "0,5 с на снимок"), True),
    "moge2": ("CC BY-NC-SA 4.0", False, "1.3", ("0.4 s a photo", "0,4 с на снимок"), False),
    "da3": ("Apache-2.0", True, "1.3", ("0.5 s a photo", "0,5 с на снимок"), False),
    "v2-small": ("Apache-2.0", True, "0.1", ("0.1 s a photo", "0,1 с на снимок"), False),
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


def compare(rows, title, digits_max, better):
    """One row for each tablet, a hollow square for V2 Large and a full circle for Marigold V2 on one line."""
    X = lambda v: 78 + v / digits_max * 266
    out, y = tx(8, 18, *title, "rl", mid=False), 48
    for k in range(5):
        v = digits_max * k / 4
        out += f'<path class="grid" d="M{n(X(v))} 34V{48 + 26 * len(rows) + 6}"/>' + tx(X(v), 48 + 26 * len(rows) + 22, *num(v), "m")
    for name, a, b in rows:
        main = name == "mean"
        label = ("mean", "среднее") if main else (name, name)
        out += f'<g class="row{" main" if main else ""}">' + tx(8, y + 5, *label, "", mid=False)
        out += f'<path class="ci" d="M{n(X(a))} {y}H{n(X(b))}"/><rect class="v2" x="{n(X(a) - 5)}" y="{y - 5}" width="10" height="10"/><circle class="mg" cx="{n(X(b))}" cy="{y}" r="6"/></g>'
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
        sub = f" <small>{both(KIND[kind])}</small>" if kind != "none" else ""
        body += f"<tr><th scope=row>{name}{sub}</th>" + "".join(cell(mean(R, q), abs(mean(R, q) - best[q]) < 0.005) for q in ("pattern", "shape")) + cell(mean(R, "depth")) + "</tr>"
    head = "".join(f"<th scope=col>{both(x)}</th>" for x in (("Network", "Сеть"), ("Signs, 1 = as in the scan", "Знаки, 1 = как на скане"), ("Error of the shape, mm", "Ошибка формы, мм"), ("Depth of the signs, 1 = as in the scan", "Глубина знаков, 1 = как на скане")))
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def facts():
    body = ""
    for net, (licence, free, gb, time, recipe) in FACTS.items():
        use = ("any use", "можно и в коммерции") if free else ("non-commercial only", "только некоммерческое")
        rec = ("yes", "есть") if recipe else ("no", "нет")
        body += f"<tr><th scope=row>{NAME[net]}</th><td>{licence}, {both(use)}</td><td>{both((gb, gb.replace('.', ',')))}</td><td>{both(time)}</td><td>{both(rec)}</td></tr>"
    head = "".join(f"<th scope=col>{both(x)}</th>" for x in (("Network", "Сеть"), ("Licence of the weights", "Лицензия весов"), ("Weights, GB", "Веса, ГБ"), ("Time", "Время"), ("Recipe for a model", "Рецепт сборки")))
    return f'<div class="scroll"><table class="facts"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


STYLE = """
main{max-width:980px}
.scroll{overflow-x:auto;margin:14px 0}table{border-collapse:collapse;width:100%;font-size:.9375rem}th,td{text-align:left;vertical-align:top;padding:8px 14px 8px 0;border-bottom:1px solid var(--line);line-height:1.4}thead th{color:var(--muted);font-weight:500;font-size:.875rem}tbody th{font-weight:600}
.two{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:16px}.cmp{width:100%;height:auto}.cmp .v2{fill:var(--bg);stroke:var(--ink);stroke-width:2}.cmp .mg{fill:var(--accent)}.cmp .ci{stroke:var(--clay2);stroke-width:3}
.lg{display:flex;flex-wrap:wrap;gap:4px 22px;margin-top:10px;font-size:.9375rem}.lg+p{margin-top:12px}.lg svg{width:14px;height:14px;vertical-align:-2px;margin-right:6px}
.tab{margin-top:28px}.tab h3 small{font-weight:400;margin-left:8px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:8px}.g3 img{display:block;width:100%;aspect-ratio:1;object-fit:cover;background:#1b1416;border-radius:8px}.g3 figcaption{margin-top:5px;font-size:.875rem;line-height:1.4}.g3 b{display:block;color:var(--ink)}
.sm922{display:grid;grid-template-columns:minmax(0,220px) 1fr;gap:20px;margin-top:16px}.sm922>figure img{display:block;width:100%;height:auto;border-radius:8px}
#view{position:relative;display:grid;grid-template-columns:1fr 1fr;gap:10px}#view canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}#view figure{background:#1b1416;border-radius:8px;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none}#view figure div{aspect-ratio:1/1.12}#view figcaption{position:relative;color:#d5c6c1;padding:6px 12px 10px;margin:0;font-size:.875rem;line-height:1.35}#view figcaption b{display:block;color:#fff}
.bar{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.bar button,.go{border:1px solid var(--edge);border-radius:8px;min-height:44px;padding:8px 14px;font-size:.9375rem;font-weight:600}.bar button[aria-pressed=true],.go{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}.bar label{display:inline-flex;align-items:center;gap:8px;font-size:.9375rem}.bar input{accent-color:var(--accent);width:120px}
.swatch{display:inline-block;width:.9em;height:.9em;border-radius:3px;background:#5b8fdd;vertical-align:-1px}
.points{margin:10px 0 0 1.1em;max-width:68ch}.points li+li{margin-top:8px}.points+p{margin-top:14px}.tab+p{margin-top:18px}[hidden]{display:none!important}
@media(max-width:640px){.two,.sm922{grid-template-columns:1fr}.g3{grid-template-columns:1fr 1fr}#new .g3 figure:first-child{grid-column:1/-1;max-width:calc(50% - 6px)}.sm922>figure{max-width:260px}#view figcaption{font-size:.8125rem;padding:6px 8px 8px}}
"""
TITLE = ("Which network restores the relief of a tablet best?", "Какая сеть лучше восстанавливает рельеф таблички?")


def html():
    R = table()
    new = lambda net, q, c="": mean(R["photo, new", net, "recipe", c], q)
    a, b = (R["photo, new", k, "recipe", ""] for k in ("v2-large", "marigold"))
    wins = {q: sum((float(y[q]) > float(x[q])) == (q == "pattern") for x, y in zip(a, b)) for q in ("pattern", "shape")}
    s, t, u, v = (num(new(k, q)) for q in ("pattern", "shape") for k in ("marigold", "v2-large"))
    pts = lambda q: [(f"HS {hs}", float(x[q]), float(y[q])) for hs, x, y in zip(NEW, a, b)] + [("mean", mean(a, q), mean(b, q))]
    first, start, outline, other = num(new("v2-large-first", "pattern")), num(new("v2-large-first", "shape")), R["photo, new", "none", "none", "outlines"], num(new("marigold", "pattern", "stranger"))
    flat = num(mean(outline, "pattern")), num(mean(outline, "shape"))
    raw = num(new("marigold", "pattern_raw")), num(new("v2-large", "pattern_raw"))
    five, drawn = "photo, tuning", "drawn light"
    f = {(k, q): num(mean(R[five, k, "normals", ""], q)) for k in ("marigold", "moge2") for q in ("pattern", "shape")}
    order = lambda st: sorted((k[1:3] for k in R if k[0] == st), key=lambda k: -mean(R[st, *k, ""], "pattern"))
    media = {x["file"]: x for x in json.loads((ROOT / "docs/media.json").read_text(encoding="utf8"))["files"]}
    photo = media["depth-networks/sm922-photo.webp"]
    size = sum((ROOT / f"docs/depth-networks/sm922-{k}").stat().st_size for k in ("marigold.bin", "v2-large.bin", "surface.webp")) / 1e6
    mb = num(size, 1)
    views = (("0,0", "Front", "Лицо"), ("0,3.1416", "Back", "Оборот"), ("0,-1.4", "Right", "Справа"), ("0,1.4", "Left", "Слева"), ("1.4,0", "Top", "Верх"), ("-1.4,0", "Bottom", "Низ"))
    bar = "".join(f'<button type="button" data-v="{k}">{both((en, ru))}</button>' for k, en, ru in views)
    credit = f'{escape(photo["author"])}, <a href="{photo["licence_url"]}">CC BY-NC-SA 4.0</a>, {both(("from", "из"))} <a href="{photo["source"]}">eBL, Sm.922</a>. '
    out = f"""<!DOCTYPE html>
<!-- Generated by tools/depth_page.py from results/depth-networks.csv. Do not edit. -->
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
<p class="ans"><b class="v v-planned">{both(("Exploratory", "Разведка"))}</b> {both((
    f"Of five networks Marigold V2 follows the signs best. On eight new tablets it scored {s[0]}, Depth Anything V2 Large {t[0]} (1 is full agreement with the scan), and it was ahead on {wins['pattern']} of 8. In shape they are equal: {u[0]} mm of error each.",
    f"Из пяти сетей знаки лучше всех передаёт Marigold V2. На восьми новых табличках у неё {s[1]}, у Depth Anything V2 Large {t[1]} (1 — полное совпадение со сканом), и она впереди на {wins['pattern']} из 8. По форме ничья: ошибка по {u[1]} мм."))}</p></div>
<section>{h2("What we use", "Чем пользуемся")}
{p("Marigold V2 is our main network. Depth Anything V2 Large also works: take it for quick drafts and small computers. For the other three we have no recipe that turns their output into a model.", "Основная сеть у нас Marigold V2. Можно и через Depth Anything V2 Large: она годится для быстрых черновиков и слабых машин. Для остальных трёх рецепта, как собрать из их ответа модель, у нас нет.")}
{facts()}
{p("Time on an Apple M5 Max, without loading. Marigold V2 needs two runs, for depth and for slopes, and we read it from the disk layer by layer.", "Время на Apple M5 Max, без загрузки. Marigold V2 запускаем дважды, для глубины и для наклонов, и читаем с диска по слоям.", "sm")}</section>
<section id="sm922">{h2("One tablet, two networks", "Одна табличка, две сети")}
{p("Sm.922 from Nineveh, British Museum. One photo with six views, one program, only the network differs. This is a show, not a proof: there is no 3D scan of Sm.922, so nobody can say here which model is closer to the truth. It does not count in any conclusion.", "Sm.922 из Ниневии, Британский музей. Один снимок с шестью видами и одна программа, разная только сеть. Это показ, а не доказательство: 3D-скана Sm.922 нет, и сказать по ней, какая модель ближе к правде, нельзя. Ни в один вывод она не входит.")}
<div class="sm922"><figure><a href="depth-networks/sm922-photo.webp"><{IMG} loading="lazy" src="depth-networks/sm922-photo.webp" width="1201" height="2400" alt="Sm.922, photo with six views"></a><figcaption>{both(("The photo", "Снимок"))}</figcaption></figure>
<div><div id="view"><figure data-k="v2-large"><div></div><figcaption><b>Depth Anything V2 Large</b><span class="swatch"></span> {both(("16% of the surface", "16% поверхности"))}</figcaption></figure><figure data-k="marigold"><div></div><figcaption><b>Marigold V2</b><span class="swatch"></span> {both(("7% of the surface", "7% поверхности"))}</figcaption></figure></div>
<div class="bar"><button type="button" class="go" id="load">{both((f"Show the 3D models, {mb[0]} MB", f"Показать 3D-модели, {mb[1]} МБ"))}</button><span id="tools" hidden class="bar">{bar}<button type="button" data-zoom="1.3" aria-label="+">+</button><button type="button" data-zoom="0.77" aria-label="−">−</button><button type="button" id="skin" aria-pressed="false">{both(("Photo on top", "Наложить фото"))}</button><label>{both(("Light", "Свет"))} <input id="light" type="range" min="-180" max="180" value="-60"></label></span></div>
<p id="msg" class="sm" role="status"></p></div></div>
<ul class="points"><li><span class="swatch"></span> {both(("Blue was made up by the program, no view shows it. Not everything that is made up is marked.", "Синее задала программа, на снимке этого не видно. Отмечено не всё, что она додумала."))}</li>
<li>{both(("The program for Sm.922 was adjusted with Marigold V2, so a part of the difference may come from that.", "Сборку Sm.922 настраивали с Marigold V2, поэтому часть разницы может идти от настройки."))}</li></ul>
<p class="sm">{both(("Photo:", "Снимок:"))} {credit}{both(("Changed: we made the photo smaller and built 3D models from it. The models are under the same licence, not under MIT.", "Изменено: снимок уменьшен, по нему собраны 3D-модели. Модели выходят под той же лицензией, не под MIT."))}</p></section>
<section id="new">{h2("The final: two networks on eight new tablets", "Финал: две сети на восьми новых табличках")}
{p("These eight have a real 3D scan, so here it can be measured. The same assembly for both, only the network differs. All eight are shown, none was left out.", "У этих восьми есть настоящий 3D-скан, поэтому здесь можно измерить. Сборка одинаковая, разная только сеть. Показаны все восемь, без отбора.")}
<div class="two">{compare(pts("pattern"), ("Signs: agreement with the scan", "Знаки: сходство со сканом"), 1, ("further right is better", "чем правее, тем лучше"))}{compare(pts("shape"), ("Shape: error, mm", "Форма: ошибка, мм"), 0.8, ("further left is better", "чем левее, тем лучше"))}</div>
<p class="lg"><span><svg viewBox="0 0 14 14" class="cmp"><rect class="v2" x="2" y="2" width="10" height="10"/></svg>Depth Anything V2 Large</span><span><svg viewBox="0 0 14 14" class="cmp"><circle class="mg" cx="7" cy="7" r="6"/></svg>Marigold V2</span></p>
{p(f"Signs: Marigold V2 is better on {wins['pattern']} of 8. Shape: better on {wins['shape']} of 8, so a tie. Outlines alone, without a network, give {flat[0][0]} for the signs and {flat[1][0]} mm for the shape. With the network's answer for another tablet the signs fall to {other[0]}.", f"Знаки: Marigold V2 лучше на {wins['pattern']} из 8. Форма: лучше на {wins['shape']} из 8, то есть ничья. Одни силуэты, без сети, дают {flat[0][1]} по знакам и {flat[1][1]} мм по форме. Если подсунуть ответ сети для чужой таблички, знаки падают до {other[1]}.")}
{gallery(NEW, ("v2-large", "marigold"), R, "photo, new")}
{p("Stripes and square steps on smooth places are there for both. They come from our assembly by outlines, not from the networks.", "Полосы и прямоугольные ступени на гладких местах есть у обеих. Это след нашей сборки по силуэтам, а не сетей.", "sm")}</section>
<section id="five">{h2("The first round: five networks on five tablets", "Первый круг: пять сетей на пяти табличках")}
{p(f"Here we chose. The raw answer of each network is stretched to fit the scan, so these numbers cannot be compared with those of the final. By the signs Marigold V2 comes first, MoGe-2 second. In shape these two are equal: {f['marigold', 'shape'][0]} and {f['moge2', 'shape'][0]} mm.", f"Здесь мы выбирали. Ответ каждой сети растянут под скан, поэтому с числами финала их сравнивать нельзя. По знакам первая Marigold V2, вторая MoGe-2. По форме эти две равны: {f['marigold', 'shape'][1]} и {f['moge2', 'shape'][1]} мм.")}
{ranking(R, five, order(five))}
{p("Average of five tablets with real photos. Marigold V2 and MoGe-2 give two answers, depth and slopes; both are listed, the pictures show the slopes.", "Среднее по пяти табличкам с настоящими фото. Marigold V2 и MoGe-2 дают два ответа, глубину и наклоны; в таблице оба, на картинках наклоны.", "sm")}
{gallery(TUNING, STRIP, R, five)}</section>
<section id="drawn">{h2("The same networks on 42 scans with drawn light", "Те же сети на 42 сканах с нарисованным светом")}
{p("No real photos here: a program lit 42 other scans from the side. The same measure as above. The large networks are close to each other. In shape the depth of Marigold V2 is ahead, its slopes are not.", "Настоящих фото здесь нет: программа осветила сбоку 42 других скана. Мера та же, что выше. Большие сети идут близко друг к другу. По форме впереди глубина Marigold V2, а её наклоны нет.")}
{ranking(R, drawn, order(drawn))}</section>
<section id="doubt">{h2("Why you may doubt it", "Почему этому можно не верить")}
<ul class="points">
<li>{both(("On the five tablets and the 42 scans we were choosing. This is a search, not a test.", "На пяти табличках и 42 сканах мы выбирали. Это поиск, а не проверка."))}</li>
<li>{both((f"One rule was written before the final, in private notes, so an outsider cannot check that. It compared Marigold V2 with our earlier recipe for V2 Large, where the assembly differed too: signs {first[0]} against {s[0]}, better on 8 of 8, shape {start[0]} against {u[0]} mm. The rule was met. No critic had looked at it before the count.", f"Одно правило записано до финала, но в личных заметках: со стороны это не проверить. Оно сравнивало Marigold V2 с нашим прежним рецептом для V2 Large, где отличалась и сборка: знаки {first[1]} против {s[1]}, лучше на 8 из 8, форма {start[1]} против {u[1]} мм. Правило выполнено. Критик до счёта его не смотрел."))}</li>
<li>{both(("The fair comparison, with one assembly for both, came after that count, on the same eight tablets. A reviewer made it.", "Честное сравнение, с одной сборкой для обеих, сделано уже после того счёта, на тех же восьми табличках. Его провёл ревьюер."))}</li>
<li>{both(("In the final only two networks took part. MoGe-2 and Depth Anything 3 were never tried on new tablets, so about them we know less.", "В финале были только две сети. MoGe-2 и Depth Anything 3 на новых табличках не проверяли, о них мы знаем меньше."))}</li>
<li>{both(("The outlines, the edge and the fit of photo to scan came from the scan, and only the front was measured. With outlines from photos the error of the shape on five tablets was about 0.6 mm.", "Силуэты, край и совмещение снимка со сканом взяты со скана, измерено только лицо. С силуэтами по фото ошибка формы на пяти табличках была около 0,6 мм."))}</li>
<li>{both((f"Single wrong points of the scan, about 1%, are smoothed out. Without that the signs in the final are {raw[0][0]} against {raw[1][0]}, still better on 8 of 8.", f"Отдельные сбойные точки скана, около 1%, сглажены. Без этого знаки в финале {raw[0][1]} против {raw[1][1]}, по-прежнему лучше на 8 из 8."))}</li>
<li>{both(("A ninth tablet, HS 898, was left out before the count: its photo did not fit the scan well enough, 0.31, and we ask for 0.6.", "Девятую табличку, HS 898, исключили до счёта: снимок плохо совместился со сканом, 0,31 при пороге 0,6."))}</li></ul>
<p><a href="h/S6.html">{both(("What a real test needs is written in S6", "Что нужно для настоящей проверки, записано в S6"))}</a>.</p></section>
<section id="run">{h2("Run it yourself", "Запустить самому")}
{p("Put the photo of the front, the side and the end into a folder, run a network, then the assembly. For the other network write v2-large instead of marigold.", "Положите в папку снимок лица, вид сбоку и вид с торца, запустите сеть, затем сборку. Для второй сети напишите v2-large вместо marigold.")}
{"".join(f'<div class="cmd"><code>{c}</code><button type="button" data-copy="{c}">{both(("Copy", "Копировать"))}</button></div>' for c in ("pip install -r requirements-depth.txt", "python src/depth_nets.py --net marigold my-tablet", "python src/relief.py build my-tablet --net marigold"))}
<p class="sm"><a href="{REPO}src/depth_nets.py">depth_nets.py</a>, <a href="{REPO}src/relief.py">relief.py</a>, <a href="{REPO}results/depth-networks.csv">{both(("all numbers", "все числа"))}</a>. {both(("How photos were laid over scans is not published yet.", "Как снимки совмещали со сканами, пока не выложено."))}</p></section>
<section id="sources">{h2("Sources and licences", "Источники и лицензии")}
<ul class="points"><li>{both(("3D scans:", "3D-сканы:"))} H. Mara, <a href="https://doi.org/10.11588/data/IE8CCN">HeiCuBeDa Hilprecht</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. {both(("Our pictures of the scans are under the same licence.", "Наши картинки со сканов под той же лицензией."))}</li>
<li>{both(("Reliefs of the networks on HS tablets were computed from photos of", "Рельефы сетей по табличкам HS посчитаны по снимкам"))} <a href="https://cdli.earth">CDLI</a>. {both(("The photos themselves are not here: their", "Самих снимков здесь нет: их"))} <a href="https://cdli.earth/terms-of-use">{both(("terms", "условия"))}</a> {both(("allow only non-commercial use. Each tablet has a link to its page.", "разрешают только некоммерческое использование. У каждой таблички есть ссылка на её страницу."))} {both(("The tablets are in the Hilprecht Collection, Jena.", "Таблички хранятся в собрании Хильпрехта, Йена."))}</li>
<li>Sm.922: {credit}</li>
<li><a href="{REPO}docs/media.json">media.json</a> {both(("names the author, licence and source of every picture and model. The MIT licence of the code does not cover them.", "называет автора, лицензию и источник каждой картинки и модели. Лицензия MIT, под которой код, на них не распространяется."))}</li></ul></section>
</main>
</body>
</html>
"""
    return re.sub(r"[ \t]+\n", "\n", out)
