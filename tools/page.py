"""One page for one hypothesis: docs/h/<ID>.html. The words and the numbers stand in the HTML itself, in English and Russian; h/page.css shows one of the
two, h/page.js only switches the language and copies a command. Called by tools/build_site.py."""

import re
from decimal import ROUND_HALF_UP, Decimal
from html import escape

import cards as C
from draw import both, flow, icon, interval, measure, n, tablets, tx
from scenes import EXAMPLES, H, SCENES, W

REPO = "https://github.com/zifter/hepi/blob/main/"
VERDICT = {
    "holds": ("Holds in this test", "Подтвердилось в опыте"),
    "fails": ("Fell short", "Цель не достигнута"),
    "not proven": ("Not proven", "Не доказано"),
    "closed": ("Closed", "Проверку остановили"),
    "planned": ("Planned", "Задумано"),  # not a verdict: the rule is written, nothing is counted
}
MARK = {"holds": "✓", "fails": "✕", "not proven": "?", "closed": "–", "planned": "…"}
GOAL = {
    "found_in_ten": ("Right piece near the top of the list", "Нужный кусок в начале списка"),
    "found_first": ("Right piece in first place", "Нужный кусок на первом месте"),
    "join_vs_copy": ("Telling a join from a copy", "Отличить стык от копии"),
    "own_vs_other": ("Telling a matching piece from an unrelated one", "Отличить свой кусок от чужого"),
    "copies_removed": ("Removing copies without losing joins", "Отсеять копии, не теряя стыков"),
    "pairs_right": ("Share of right pairs among those chosen", "Доля верных среди отобранных пар"),
    "place_right": ("Finding the right place in a known text", "Верно найти место куска в известном тексте"),
    "false_pairs": ("Fewer false pairs", "Меньше ложных пар"),
    "text_restored": ("Text restored correctly", "Верно восстановленный текст"),
    "piece_named": ("Naming the composition", "Узнать сочинение"),
    "signs_read": ("Signs read correctly", "Верно прочитанные знаки"),
    "shape_error": ("Precision of the shape", "Точность формы"),
    "relief": ("Precision of the relief", "Точность рельефа"),
    "new_joins": ("New confirmed joins", "Новые подтверждённые стыки"),
    "check": ("Checking data or a method", "Проверка данных или метода"),
}
UI = dict(
    back=("All questions", "Все вопросы"),
    aim=("Goal", "Цель"),
    why=("Why ask", "Зачем"),
    claim=("Hypothesis", "Гипотеза"),
    idea=("How to read the comparison", "Как устроено сравнение"),
    sketch=("Illustration", "Условный пример"),
    expected=("If the idea is right · illustration", "Если идея верна · схема"),
    false=("If the hypothesis is wrong", "Если гипотеза неверна"),
    drawing=("Illustration only. The marks are invented.", "Условная схема. Знаки придуманы для примера."),
    how=("How we tested it", "Как проверяли"),
    how_planned=("How we will test it", "Как будем проверять"),
    much=("How much data", "Сколько данных"),
    base=("Source material", "Исходные данные"),
    train=("Learned from", "На чём учили"),
    tune=("Tuned on", "На чём настраивали"),
    test=("Tested on", "На чём проверяли"),
    counts=("Counts", "Подсчёт"),
    when=("How we decided", "По какому правилу сделали вывод"),
    yes=("What would support it", "Условие успеха"),
    no=("What would rule it out", "Условие неудачи"),
    got=("What came out", "Что вышло"),
    doubt=("Limits and corrections", "Ограничения и поправки"),
    again=("Repeat the test", "Повторить проверку"),
    prev=("Previous", "Предыдущая"),
    next=("Next", "Следующая"),
    compare=("What we compared", "Что сравнивали"),
    numbers=("Results and uncertainty", "Результаты и погрешность"),
    method=("Steps and data", "Ход опыта и данные"),
    map=("Comparison at a glance", "Краткая схема опыта"),
    read=("The dot marks the estimate. The line shows its 95% confidence interval. A longer line means more uncertainty.", "Точка показывает результат. Отрезок показывает 95%-й доверительный интервал. Чем он длиннее, тем менее точна оценка."),
    point=("Only the estimate is available.", "Сохранилась только оценка."),
    unavailable=("No interval recorded", "Интервал не записан"),
    earlier=("Earlier counts", "Предыдущие подсчёты"),
)
u = lambda k, tag="span", cls="": both(UI[k], tag, cls)


def say(v, sign=False, digits=1, plain=False):
    """A number as text in English and Russian, without a useless zero at the end."""
    s = str(Decimal(str(round(abs(v), 9))).quantize(Decimal(1).scaleb(-digits), ROUND_HALF_UP))  # 0.725 is 0.73, as in the text
    s = s.rstrip("0").rstrip(".") if "." in s else s
    s = ("−" if v < 0 and float(s) else "+" if sign and float(s) else "") + s
    return s, s.replace(".", ",")


def comma(p):
    """The same text with a Russian decimal comma. The cards hold some numbers with a point; versions like 1.2.3 stay."""
    return {"en": p["en"], "ru": re.sub(r"(?<![\d.])(\d+)\.(\d+)(?!\d|\.\d)", r"\1,\2", p["ru"])}


def unit(card, names, chart):
    """(factor, zero, signed): numbers up to 1 are shown out of 100, millimetres and counts as they are."""
    M = [card["metrics"][k] for k in names]
    raw = bool(re.search(r"\bmm\b", chart["axis"]["en"])) or any(abs(m["value"]) > 1 for m in M)
    signed = all("gain" in ((m.get("compute") or {}).get("kind") or ("gain" if re.search("gain|difference|minus|loss from|adds", m["label"]["en"], re.I) else "")) for m in M)
    coin = not signed and not raw and re.search(r"\b50\b|\b0[.,]5\b", chart["zero"]["en"])
    return (1 if raw else 100), (50 if coin else 0), signed


def chart(card, page):
    """Keep the original units and precision. Put the labels and endpoints in the text."""
    c = page["chart"]
    names = c["metrics"]
    if not names:
        return ""
    factor, zero, signed = unit(card, names, c)
    digits = 2 if factor == 1 else 1
    limit = c.get("threshold")
    applies = set(c.get("threshold_for", ())) or {
        r["metric"] for part in card["rule"].values() for r in part if r["value"] == limit
    } & set(names)
    if limit is not None:
        limit *= factor
    rows = []
    values = [zero] + ([limit] if limit is not None else [])
    for k in names:
        m = card["metrics"][k]
        v, low, high = (m[z] * factor if m.get(z) is not None else None for z in ("value", "low", "high"))
        values.extend(x for x in (v, low, high) if x is not None)
        rows.append((k, v, low, high))
    start, end = min(values), max(values)
    if end == start:
        end = start + 1
    body = ""
    for k, v, low, high in rows:
        label = c.get("labels", {}).get(k, card["metrics"][k]["label"])
        bound = limit if not applies or k in applies else None
        name = " primary" if k == card["plan"]["measure"] else ""
        if low is None or high is None:
            span = u("unavailable")
        else:
            a, b = say(low, signed, digits), say(high, signed, digits)
            span = both((f"{a[0]} to {b[0]}", f"от {a[1]} до {b[1]}"))
        body += (
            f'<div class="estimate-row{name}"><div class="reading">{both(comma(label))}'
            f'<strong>{both(say(v, signed, digits))}</strong></div>'
            + interval(v, low, high, start, end, zero, bound)
            + f'<small>{span}</small></div>'
        )
    note = [u("read" if any(r[2] is not None for r in rows) else "point")]
    base = {l: re.sub(r"^0[.,]5\b", "50", x) if zero == 50 else x for l, x in c["zero"].items()}
    note.append(both({l: x[:1].upper() + x[1:].rstrip(".") + "." for l, x in base.items()}))
    if limit is not None:
        a, b = say(limit, signed, digits)
        if limit != zero:
            note.append(both((f"The dashed mark shows the threshold of {a} where it applies.", f"Пунктир отмечает порог {b} в тех строках, где он действует.")))
        else:
            note.append(both((f"The solid mark shows the threshold of {a}.", f"Сплошная черта отмечает порог {b}.")))
    return (f'<figure class="fig estimates"><h3>{both(c["axis"])}</h3>{body}'
            f'<figcaption id="chart-cap">{" ".join(note)}</figcaption></figure>')


# ---------- the pairs themselves, from the saved table ----------
def heaps(p, size):
    h, top = 74, max(max(b) for b in p["bars"])
    X = lambda v: 8 + (v - p["lo"]) / (p["hi"] - p["lo"]) * (size - 16)
    out, y = "", 0
    for k, b in enumerate(p["bars"]):
        w = (size - 16) / len(b)
        out += f'<text class="m" x="8" y="{y + 16}">{both(p["names"][k], "tspan")}<tspan>, {p["n"][k]}</tspan></text>'
        y += 24
        out += "".join(f'<rect class="b{k}" x="{n(8 + i * w)}" y="{n(y + h - v / top * h)}" width="{n(w - 2)}" height="{n(v / top * h)}"/>' for i, v in enumerate(b) if v)
        out += f'<path class="zero" d="M8 {y + h}H{size - 8}"/>'
        y += h + 14
    if p["line"] is not None:
        out += f'<path class="limit" d="M{n(X(p["line"]))} 4V{y - 14}"/>'
    nice = lambda v: say(v, digits=2)
    out += f'{tx(8, y + 6, *nice(p["lo"]), "m", mid=False)}<g text-anchor="end">{tx(size - 8, y + 6, *nice(p["hi"]), "m", mid=False)}</g>'
    return f'<svg class="hist {"wide" if size > 400 else "tall"}" viewBox="0 0 {size} {y + 14}" role="img" aria-labelledby="hist-cap">{out}</svg>'


def hist(p):
    """How the pairs of each group lie. Where the groups overlap, the method cannot tell them apart."""
    cap = both(("How the pairs themselves lie. Across: ", "Как лежат сами пары. По горизонтали: ")) + both(comma(p["xlabel"]) if isinstance(p["xlabel"], dict) else comma(dict(zip(("en", "ru"), p["xlabel"])))) + both((". Where the groups overlap, the method cannot tell them apart.", ". Где группы перекрываются, метод их не различает."))
    if p["left"]:
        cap += both((f" Not drawn: {p['left']} more pairs of the table that are in none of these groups or have no such number.", f" Не показаны ещё {p['left']} пар из таблицы: они вне этих групп или без такого числа."))
    return f'<figure class="fig">{heaps(p, 640)}{heaps(p, 340)}<figcaption id="hist-cap">{cap}</figcaption></figure>'


def extra(p):
    """A second picture from the table, if the card has one that shows something else than the chart."""
    out = hist(p) if p and p["type"] == "dist" else ""
    if p and p.get("example"):
        e = p["example"]
        rows = lambda ls: "".join(f"<div>{escape(str(k))}. <strong>{escape(a)}</strong><s>[{escape(b)}]</s><strong>{escape(c)}</strong></div>" for k, a, b, c in ls)
        body = "".join(f'<div class="pc" lang="akk"><small>{escape(name)}</small>{rows(ls)}</div>' for name, ls in e["text"])
        out += f'<figure class="fig"><h3>{both(("A real example", "Настоящий пример"))}</h3>{body}<figcaption>{both(e["caption"])} <a href="{e["source"]["url"]}">{escape(e["source"]["text"])}</a></figcaption></figure>'
    if p and p.get("gap"):
        e, body = p["gap"], ""
        for x in e["items"]:
            sure = say(100 * x["sure"], digits=0)
            word = (("Right", "Верно") if x["right"] else ("Wrong", "Неверно"))
            body += (
                f'<div class="pc"><small>{escape(x["piece"])}, {escape(str(x["line"]))}. {both(("We hid the signs in brackets.", "Мы спрятали знаки в скобках."))}</small>'
                f'<p lang="akk">{escape(x["before"])}<b class="slot">[{escape(x["hidden"])}]</b>{escape(x["after"])}</p>'
                f'<p>{both(("Proposed restoration", "Предложенное восстановление"))} <b lang="akk">[{escape(x["answer"])}]</b> '
                f'{both((f"({sure[0]}% confidence)", f"(уверенность {sure[1]}%)"))}. <strong>{both(word)}</strong></p>'
                f'<small>{both(("Based on copy", "По копии"))} {escape(x["copy"])}</small><p lang="akk">{escape(x["copy_before"])}<b>{escape(x["copy_mark"])}</b>{escape(x["copy_after"])}</p></div>'
            )
        out += f'<figure class="fig"><h3>{both(("Two answers of the program", "Два ответа программы"))}</h3>{body}<figcaption>{both(e["caption"])} <a href="{e["source"]["url"]}">{escape(e["source"]["text"])}</a></figcaption></figure>'
    return out


# ---------- the parts of the page ----------
SIZES = ("base", "train", "tune", "test", "counts")


def sizes(page):
    """How many pieces, tablets or pairs stand behind the numbers."""
    rows = "".join(f'<div class="{k}"><dt>{u(k)}</dt><dd>{both(page["sizes"][k]["text"])}</dd></div>' for k in SIZES)
    return f'<section class="sizes"><h2>{u("much")}</h2><dl>{rows}</dl></section>'


def comparison(card):
    """Compare like with like. A count uses the actual denominator, never a rounded percentage."""
    page = card["page"]
    g, plot = page["goal"], page.get("comparison")
    rows = ""
    note = ""
    if plot:
        total = plot.get("total")
        for item in plot["bars"]:
            key = item.get("metric")
            value = card["metrics"][key]["value"] if key else None
            if total:
                hits = item["count"]
                if key and abs(hits / total - value) > 0.000501:
                    raise ValueError(f'{card["id"]}: count disagrees with {key}')
                number = both((f"{hits} of {total}", f"{hits} из {total}"))
                value = hits / total
            else:
                number = both(tuple(x + "%" for x in say(100 * value)))
            rows += measure(item["label"], value, number=f"<strong>{number}</strong>", halfway=plot.get("halfway"))
        note = both(plot["note"])
    else:
        # Older cards already give the units, denominator and any qualifiers in 'say'.
        # Counts of discoveries have no natural maximum. Never stretch a zero into a bar.
        entries = [g[k] for k in ("after", "before") if g.get(k)]
        scale = max([1] + [e["value"] for e in entries if e.get("value") is not None])
        for e in entries:
            if g["kind"] == "new_joins" or e.get("value") is None or e["value"] < 0:
                rows += f'<p class="reading">{both(e["say"])}</p>'
            else:
                rows += measure(e["say"], e["value"], scale)
        if g.get("target"):
            note = f'<b>{u("aim")}</b> · {both(g["target"]["say"])}'
    if not rows:
        return ""
    direction = ""
    if not plot and g["kind"] != "check" and "<p class=\"reading\">" not in rows:
        hint = ("Higher is better", "Чем больше, тем лучше") if g["direction"] == "up" else ("Lower is better", "Чем меньше, тем лучше")
        direction = f'<small>{both(hint)}</small>'
    caption = f'<figcaption>{note}</figcaption>' if note else ""
    return f'<figure class="comparison"><h2>{both(g["label"])}</h2>{direction}{rows}{caption}</figure>'


def scene(i, page):
    """One example beside the result. Keep the alternative with the full explanation."""
    if i not in SCENES:
        return "", ""
    yes, no, a, b = SCENES[i]
    # K1 counts copies coming first. R7 illustrates how the answer can be in the photo.
    first = 1 if i in ("K1", "R7") else 0

    def one(index, label):
        art, caption = ((yes, a), (no, b))[index]
        key = ("true", "false")[index]
        cls = " example" if i in EXAMPLES else ""
        return (f'<figure class="idea{cls}">'
                f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="scene-{key}">{art}</svg>'
                f'<figcaption id="scene-{key}"><b>{label}</b> {both(caption)}</figcaption></figure>')

    overview = one(first, u("sketch" if i in EXAMPLES else "expected"))
    other = one(1 - first, both(EXAMPLES[i][1 - first]) if i in EXAMPLES else u("false"))
    details = (f'<section><h2>{u("idea")}</h2><p>{both(page["scene"]["idea"])}</p>'
               f'{other}<p class="sm">{u("drawing")}</p></section>')
    return overview, details


TERMS = re.compile(r"\b(?:joins?|cop(?:y|ies)|стык[а-я]*|копи[яиюйе][а-я]*)\b", re.I)


def glossary():
    return (
        '<dl class="glossary">'
        f'<div><dt>{tablets()}{both(("Join", "Стык"))}</dt><dd>{both(("Two pieces of one tablet", "Два куска одной таблички"))}</dd></div>'
        f'<div><dt>{tablets(copy=True)}{both(("Copy", "Копия"))}</dt><dd>{both(("The same text on another tablet", "Тот же текст на другой табличке"))}</dd></div>'
        '</dl>'
    )


def references(pair):
    """Link references in explanatory text to existing local hypothesis pages."""
    def link(m):
        code = m[0]
        return f'<a href="{code}.html">{code}</a>' if code in SCENES else code

    return re.sub(r"\b[A-Z]\d+\b", link, both(pair))


def how(page, planned=False):
    steps = "".join(
        f'<li><svg class="si" viewBox="0 0 24 24" aria-hidden="true">{icon(s["icon"])}</svg><div><h3>{both(s["title"])}</h3><p>{references(s["text"])}</p></div></li>' for s in page["steps"]
    )
    return (f'<section><h2 id="how-h">{u("how_planned" if planned else "how")}</h2>'
            f'<ol class="steps">{steps}</ol></section>'
            f'<details><summary>{u("map")}</summary>{flow(page["flow"])}</details>')


def result(i, card, page, pic):
    c = chart(card, page)
    see = f'<p><a href="{escape(page["see"]["url"])}">{both(page["see"]["text"])}</a></p>' if page.get("see") else ""
    return f'<section><h2>{u("got")}</h2><p class="big">{references(page["result"])}</p>{see}{c}{extra(pic)}</section>'


def recount(card, page):
    """Numbers of an earlier count and warnings that a person wrote into the card."""
    out, m = [], card["plan"]["measure"]
    f, _, signed = unit(card, [m], page["chart"]) if card.get("before") else (1, 0, False)
    for b in card.get("before", []):
        was, now = b["numbers"].get(m), card["metrics"][m]["value"]
        text = {l: b["why"][l] for l in ("en", "ru")}
        if was and was[0] != now:
            x, y = say(was[0] * f, signed), say(now * f, signed)
            text = {"en": f"{text['en']} We counted again: the main number was {x[0]} and is now {y[0]}.", "ru": f"{text['ru']} Посчитали заново: главное число было {x[1]}, стало {y[1]}."}
        out.append(text)
    out += [comma(r["note"]) for r in card.get("review", [])]
    seen = []
    for t in out:  # the same warning can stand in both lists of a card
        if t not in seen:
            seen.append(t)
    return f'<ul class="care">{"".join(f"<li>{both(t)}</li>" for t in seen)}</ul>' if seen else ""


ROLE = {"judge": ("judged the pieces", "судила о кусках"), "reads photos": ("read photos", "читала фото"), "reads texts": ("read texts", "читала тексты"), "parses": ("parsed text", "разбирала текст")}
known = lambda x: x not in (None, "", C.NOT_RECORDED, "not published")


def models(card):
    """[(en, ru)] what is known of the language models. What was not recorded is in the sentence about what is lost."""
    out = []
    for m in card["made_with"]["llm"]:
        if m["used"] != "yes":
            continue
        en, ru = [], []
        if known(m["model"]):
            en.append(m["model"]), ru.append(m["model"])
        elif known(m["asked_as"]):
            en.append(f"asked for as “{m['asked_as']}”"), ru.append(f"запрошена как «{m['asked_as']}»")
        for k, a, b in (("effort", "effort", "effort"), ("program", "program", "программа"), ("calls", "calls", "вызовов"), ("date", "date", "дата")):
            if known(m[k]):
                v = f"{m[k]} {m['program_version']}" if k == "program" and known(m["program_version"]) else m[k]
                en.append(f"{a}: {v}"), ru.append(f"{b}: {v}")
        a, b = ROLE[m["role"]]
        out.append((f"Language model {a}" + (": " + ", ".join(en) if en else "") + ".", f"Языковая модель {b}" + (": " + ", ".join(ru) if ru else "") + "."))
    return out


def again(i, card, page, last):
    w, nd = card["made_with"], card["needs"]
    runs, table = card["status"] == "runs", any(m.get("compute") for m in card["metrics"].values())
    cmds = [f"python verify.py {i}"] * table + [f"python verify.py {i} --full"] * runs
    out = ""
    if cmds:
        note = ("The first command recounts the numbers from a saved table, in seconds.", "Первая команда пересчитывает числа по сохранённой таблице, за секунды.") if runs else ("The command recounts the numbers from a saved table, in seconds.", "Команда пересчитывает числа по сохранённой таблице, за секунды.")
        if card["status"] == "planned":
            note = ("Nothing can be recounted yet. The command says what the test needs.", "Пересчитывать пока нечего. Команда скажет, что нужно для проверки.")
        copy = both(("Copy", "Копировать"))
        out += f'<p>{both(note)}{" " + both(("The second repeats the whole test.", "Вторая повторяет весь опыт.")) if runs else ""}</p>'
        out += "".join(f'<div class="cmd"><code>{c}</code><button type="button" data-copy="{c}">{copy}</button></div>' for c in cmds)
    else:
        out += f'<p>{both(("There is no command for this one yet.", "Команды для этой проверки пока нет."))}</p>'
    items = [both(comma(card["full"]["note"]))]
    gb = nd.get("download_gb")
    if gb:
        a = (f"{gb * 1000:.0f} MB", f"{gb * 1000:.0f} МБ") if gb < 1 else (f"{gb:g} GB", f"{gb:g} ГБ".replace(".", ","))
        names = ", ".join(d["name"] for d in w["data"])
        items.append(both((f"To download: {a[0]}. {names}.", f"Скачать: {a[1]}. {names}.")))
    if runs:
        items.append(both((f"Time: about {nd['minutes']} minutes. Memory: {nd['memory_gb']} GB.", f"Время: около {nd['minutes']} минут. Память: {nd['memory_gb']} ГБ.".replace(".5", ",5"))))
    if nd.get("gpu"):
        items.append(both(card["made_with"]["hardware"] or ("A graphics card is needed.", "Нужна видеокарта.")))
    P = ", ".join(f"{k} {v}" if known(v) else k for k, v in w["programs"].items() if known(k))
    if P:
        items.append(both((f"Programs: {P}.", f"Программы: {P}.")))
    items += [both(x) for x in models(card)]
    if page.get("lost"):
        L = {l: page["lost"][l] for l in ("en", "ru")}
        items.append(both((f"Not kept: {L['en'][:1].lower() + L['en'][1:]}", f"Не сохранилось: {L['ru'][:1].lower() + L['ru'][1:]}")))
    if last:
        r = {"match": ("the numbers match", "числа совпали"), "mismatch": ("one or more numbers differ", "есть расхождение в числах"), "partial": ("the numbers match in part", "числа совпали частично"), "other model": ("another model, so a new test", "другая модель, то есть новый опыт")}[last["result"]]
        why = C.parser_only(card, i, last) or {"en": "", "ru": ""}
        items.append(both((f"Last check: {last['date']}, {r[0]}. {why['en']}".strip(), f"Последняя проверка: {last['date']}, {r[1]}. {why['ru']}".strip())))
    links = f'<a href="{REPO}hypotheses/{i}/card.json">card.json</a> {both(("holds the rule, all numbers, checksums and seeds.", "хранит правило, все числа, контрольные суммы и зёрна случайности."))} <a href="{REPO}hypotheses/{i}/README.md">{both(("The full record", "Полная запись"))}</a>.'
    src = "".join(f'<li><a href="{escape(s["url"])}">{escape(s["text"])}</a></li>' for s in card["sources"])
    return f'<details><summary>{u("again")}</summary><div>{out}<ul>{"".join(f"<li>{x}</li>" for x in items)}</ul><p>{links}</p>{f"<ul class=src>{src}</ul>" if src else ""}</div></details>'


# Use the same light and dark palette as the existing pages. All chart labels are HTML.
STYLE = """
<style>
main{max-width:824px;padding-top:clamp(22px,4vw,40px);overflow-wrap:anywhere}
main p{max-width:100%}
h1{max-width:31ch;margin:9px 0 20px;letter-spacing:-.03em}
.id{display:flex;gap:.65em;align-items:baseline;line-height:1.35}
.kind{margin:0}.ans{font-size:clamp(1.13rem,2.4vw,1.31rem);line-height:1.45;font-weight:550}
.v{font-size:.94rem;vertical-align:.12em;border-width:1.5px;border-radius:6px;padding:2px 9px}
.caution{border-left:3px solid var(--edge);margin-top:14px;padding-left:14px;font-size:1rem}
.caution p+p{margin-top:8px}
.glossary{display:flex;flex-wrap:wrap;gap:6px 26px;margin:18px 0;font-size:.92rem;line-height:1.35;color:var(--muted)}
.glossary div,.glossary dt{display:flex;align-items:center;gap:8px}
.glossary dt{font-weight:680;color:var(--ink)}
.glossary svg{width:38px;flex:none}
.idea{display:grid;grid-template-columns:minmax(0,360px) minmax(0,1fr);align-items:center;gap:24px;margin:18px 0}
.idea svg{display:block;width:100%;height:auto;max-height:40vh;max-height:40svh}
.idea.example svg text{font-size:16px}
.idea figcaption{font-size:1rem;line-height:1.45;color:var(--ink);text-wrap:pretty}
.idea figcaption b{display:block;margin-bottom:4px;color:var(--accent);font-size:.9rem}
.comparison{background:var(--tint);border-radius:16px;margin:24px 0;padding:clamp(16px,3vw,26px)}
.comparison h2,.estimates h3{line-height:1.35;font-size:1.12rem;text-wrap:pretty;letter-spacing:0}
.comparison h2::first-letter,.estimates h3::first-letter,.comparison b::first-letter{text-transform:uppercase}
.reading{display:flex;align-items:baseline;justify-content:space-between;gap:6px 14px;flex-wrap:wrap;line-height:1.35}
.reading strong{font-size:1.22em;white-space:nowrap;line-height:1.15;letter-spacing:-.02em}
.measure:first-of-type .reading,.primary .reading{font-weight:680}
.measure:first-of-type strong,.primary strong{color:var(--accent)}
.measure,.estimate-row{margin-top:16px}
.track{background:var(--clay);margin-top:7px;position:relative;height:15px;border-radius:4px}
.fill{display:block;height:100%;background:var(--muted);border-radius:inherit}
.measure:first-of-type .fill{background:var(--accent)}
.half{position:absolute;height:calc(100% + 10px);top:-5px;left:50%;border-left:2px solid var(--ink);box-shadow:0 0 0 1px var(--bg)}
.comparison figcaption{font-size:1rem;line-height:1.48;border-top:1px solid var(--line);margin-top:20px;padding-top:14px}
.overview{margin-bottom:28px}
.overview>p{margin-top:14px}
.interval{position:relative;height:26px;margin:7px 8px 0}
.interval:before{content:"";position:absolute;left:0;right:0;top:12px;border-top:2px solid var(--line)}
.interval i{position:absolute}
.origin,.cut{height:100%;border-left:2px solid var(--ink)}
.cut{border-color:var(--bad);border-left-style:dashed}
.spread{background:var(--muted);height:4px;top:11px}
.estimate{height:15px;width:15px;border-radius:50%;top:50%;transform:translate(-50%,-50%);background:var(--muted);outline:2px solid var(--bg)}
.primary .spread,.primary .estimate{background:var(--accent)}
.estimates small{display:block;text-align:right;font-size:.95rem}
.estimates figcaption{margin-top:16px}
details{margin-top:0;border:0;border-top:1px solid var(--line);border-radius:0;padding:0}
summary{display:flex;align-items:center;justify-content:space-between;gap:12px;list-style:none;padding:17px 0}
summary::-webkit-details-marker{display:none}
summary:after{content:"+";font-size:1.45rem;color:var(--accent);line-height:1}
details[open]>summary:after{content:"−"}
details[open]>summary{color:var(--accent)}
details>div{padding-bottom:24px}
details>div>section{margin-top:24px}
details>div>section:first-child{margin-top:0}
details details{margin-top:12px}
details h2{font-size:1.14rem}
details p+p,.yn+p{margin-top:12px}
details li+li{margin:0}
.steps{margin-top:10px}
.steps li{grid-template-columns:38px minmax(0,1fr)}
.si{width:38px;height:38px;padding:7px}
.sizes{border:0;padding:0}
.sizes .counts dd{font-weight:500}
.branches>div{display:grid;grid-template-columns:minmax(8em,28%) 1fr;gap:2px 16px;padding:8px 0}
.branches dt{color:var(--muted)}
.branches dd{min-width:0}
.pn{margin-top:20px;border-top:1px solid var(--line)}
[id]{scroll-margin-top:88px}
@media(max-width:640px){
  header{gap:9px;padding:9px 14px}
  .brand{font-size:1.4rem}
  .seg{flex:none}
  .seg button{padding:10px 7px;font-size:.81rem}
  .all{font-size:.83rem;line-height:1.2}
  .ans{line-height:1.4}
  .v{display:block;width:fit-content;margin-bottom:9px;white-space:normal}
  .comparison{margin:18px 0}
  .reading{font-size:1rem;column-gap:8px}
  .reading strong{font-size:1.13rem}
  .comparison h2{font-size:1.06rem}
  .comparison figcaption{font-size:.96rem}
  .branches>div{grid-template-columns:1fr}
  .glossary{display:grid;gap:6px;font-size:.875rem}
  .glossary dt{flex:none;min-width:6.25em}
  .glossary svg{width:33px}
  .idea{display:flex;flex-direction:column;gap:8px;max-height:40vh;max-height:40svh}
  .idea svg{max-width:360px;min-height:0}
  .idea figcaption{flex:none;text-align:center;max-width:40ch;font-size:.95rem;text-wrap:balance}
  .idea figcaption b{display:inline;margin:0}
  .idea figcaption b::after{content:" ·"}
  .cmd code{white-space:pre-wrap;overflow-wrap:anywhere;padding:10px}
  .cmd button{padding:0 8px}
  .claim p,.big{font-size:1.06rem}
}
@media(max-height:500px) and (min-width:520px){
  .idea{display:grid;grid-template-columns:1fr 1fr;gap:16px}
  .idea figcaption{text-align:left}
}
@media(max-width:345px){header{flex-wrap:wrap}.all{order:3;flex-basis:100%}}
@media(forced-colors:active){.track,.fill,.spread,.estimate{border:2px solid CanvasText}.fill,.spread,.estimate{background:CanvasText;forced-color-adjust:none}}
</style>
"""


def fold(key, content):
    return f'<details><summary>{u(key)}</summary><div>{content}</div></details>\n'


HEAD = """<!DOCTYPE html>
<!-- Generated by tools/build_site.py from hypotheses/{i}/card.json. Do not edit. -->
<html lang="en" data-en="{t_en}" data-ru="{t_ru}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{t_en}</title>
<meta name="description" content="{d_en}">
<meta property="og:title" content="{t_en}">
<meta property="og:description" content="{d_en}">
<link rel="canonical" href="https://zifter.github.io/hepi/h/{i}.html">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M5 7Q14 11 16 29Q18 11 27 7Z' fill='%233560d8'/%3E%3C/svg%3E">
<link rel="stylesheet" href="page.css">
{style}<script src="page.js"></script>
</head>
<body>
"""


def html(i, card, order, pic, last):
    """The whole page. `order`: all IDs, for the links to the neighbours."""
    p, q = card["page"], card["page"]["title"]
    a = lambda s: escape(s, quote=True)
    k = order.index(i)
    side = lambda j, w, rel: f'<a class="{w}" rel="{rel}" href="{order[j]}.html"><small>{u(w)}</small> <b>{order[j]}</b></a>' if 0 <= j < len(order) else "<span></span>"
    v = "planned" if card["status"] == "planned" else card["verdict"]
    planned = v == "planned"
    # The five edited pages use a short practical limit and retain the longer
    # discussion with the numbers. Keep the full warning visible on older pages.
    brief = "comparison" in p
    limit = p["meaning"] if brief else p["doubt"]
    context = "" if brief else f'<p>{both(p["meaning"])}</p>'
    differs = f'<p>{both(card["verdict_differs"])}</p>' if card.get("verdict_differs") else ""
    second = f"<p>{both(('The rule revised after the count would give', 'По правилу, изменённому после подсчёта, получилось бы'))} «{both(VERDICT[card['second_rule']['verdict']])}».</p>" if card.get("second_rule") else ""
    sketch, alternative = scene(i, p)
    question = (f'<section><h2>{u("why")}</h2><p>{references(p["why"])}</p></section>'
                f'<section class="claim"><h2>{u("claim")}</h2><p>{both(p["claim"])}</p></section>'
                + alternative)
    rule = (f'<div class="yn"><div><h3>{u("yes")}</h3><p>{both(p["yes_if"])}</p></div>'
            f'<div><h3>{u("no")}</h3><p>{both(p["no_if"])}</p></div></div>'
            f'<p>{both(p["rule_timing"])}</p>')
    numbers = result(i, card, p, pic)
    if brief:
        numbers += f'<section><h2>{u("doubt")}</h2><p>{both(p["doubt"])}</p></section>'
    older = recount(card, p)
    if older:
        numbers += f'<section><h2>{u("earlier")}</h2>{older}</section>'
    heading = (f'<p class="id">{i} <span class="kind">{both(GOAL[p["goal"]["kind"]])}</span></p>'
               f'<h1>{both(q)}</h1><p class="ans"><b class="v v-{v.replace(" ", "-")}"><i aria-hidden="true">{MARK[v]}</i> {both(VERDICT[v])}</b> {both(p["answer"])}</p>')
    caution = f'<div class="caution"><p>{both(limit)}</p>{differs}{second}</div>'
    plot = "" if planned else comparison(card)
    folds = {"compare": question, "numbers": numbers, "method": how(p, planned) + sizes(p), "when": rule}
    # Put the key next to the first use, including pages that only use the terms in a fold.
    if TERMS.search(heading):
        heading += glossary()
    elif TERMS.search(caution + plot + sketch + context):
        caution += glossary()
    else:
        for key, body in folds.items():
            if TERMS.search(body):
                folds[key] = glossary() + body
                break
    return (
        HEAD.format(i=i, t_en=a(f"{i}. {q['en']}"), t_ru=a(f"{i}. {q['ru']}"), d_en=a(p["answer"]["en"]), style=STYLE)
        + f'<header><a class="brand" href="../index.html">hepi</a><a class="all" href="../index.html#questions">← {u("back")}</a>'
        + '<div class="seg" role="group" aria-label="Language / Язык"><button type="button" data-lang="en" lang="en">English</button><button type="button" data-lang="ru" lang="ru">Русский</button></div></header>\n<main>\n'
        + f'<div class="overview">{heading}{caution}{plot}{sketch}{context}</div>\n'
        + "".join(fold(key, body) for key, body in folds.items())
        + again(i, card, p, last)
        + f'\n<nav class="pn">{side(k - 1, "prev", "prev")}{side(k + 1, "next", "next")}</nav>\n</main>\n</body>\n</html>\n'
    )
