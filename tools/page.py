"""One page for one hypothesis: docs/h/<ID>.html. The words and the numbers stand in the HTML itself, in English and Russian; h/page.css shows one of the
two, h/page.js only switches the language and copies a command. Called by tools/build_site.py."""

import re
from html import escape

import cards as C
from draw import both, flow, icon, n, tx, wrap
from scenes import H, SCENES, W

REPO = "https://github.com/zifter/hepi/blob/main/"
VERDICT = {
    "holds": ("Holds", "Подтвердилось"),
    "fails": ("Fails", "Не подтвердилось"),
    "not proven": ("Not proven", "Не доказано"),
    "closed": ("Closed", "Закрыто"),
    "planned": ("Planned", "Задумано"),  # not a verdict: the rule is written, nothing is counted
}
MARK = {"holds": "✓", "fails": "✕", "not proven": "?", "closed": "–", "planned": "…"}
GOAL = {
    "found_in_ten": ("Right piece near the top of the list", "Нужный кусок в начале списка"),
    "found_first": ("Right piece in first place", "Нужный кусок на первом месте"),
    "join_vs_copy": ("Telling a join from a copy", "Отличить стык от копии"),
    "own_vs_other": ("Telling the own piece from a strange one", "Отличить свой кусок от чужого"),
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
    back=("All hypotheses", "Все гипотезы"),
    goal=("What we want to improve", "Что хотим улучшить"),
    was=("before", "было"),
    now=("result", "стало"),
    aim=("goal", "цель"),
    why=("Why ask", "Зачем"),
    claim=("Hypothesis", "Гипотеза"),
    idea=("The idea in a drawing", "Идея на рисунке"),
    true=("If true", "Если верно"),
    false=("If false", "Если неверно"),
    drawing=("A schematic drawing, not data.", "Рисунок условный, не данные."),
    how=("How we tested it", "Как проверяли"),
    how_planned=("How we will test it", "Как будем проверять"),
    much=("How much data", "Сколько данных"),
    base=("Searched among", "Среди скольких искали"),
    train=("Learned from", "На чём учили"),
    tune=("Tuned on", "На чём настраивали"),
    test=("Tested on", "На чём проверяли"),
    counts=("Result in whole numbers", "Результат штуками"),
    when=("When yes, when no", "Когда да, когда нет"),
    yes=("Yes, if", "Да, если"),
    no=("No, if", "Нет, если"),
    got=("What came out", "Что вышло"),
    means=("What it means", "Что это значит"),
    doubt=("Why you may doubt it", "Почему этому можно не верить"),
    again=("Repeat the test", "Повторить проверку"),
    prev=("Previous", "Предыдущая"),
    next=("Next", "Следующая"),
    read=("The dot is the result. The bar shows where the true number may lie, with 95% confidence.", "Точка: результат. Полоса: где может лежать настоящее число, с уверенностью 95%."),
    point=("The dot is the result. No margin of error was saved for it.", "Точка: результат. Погрешность для него не сохранилась."),
)
u = lambda k, tag="span", cls="": both(UI[k], tag, cls)


def say(v, sign=False, digits=1, plain=False):
    """A number as text in English and Russian, without a useless zero at the end."""
    s = f"{abs(v):.{digits}f}"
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


def ticks(lo, hi, zero):
    span = hi - lo
    step = next(s for s in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200) if span / s <= 6)
    k = int((lo - zero) // step)
    out = []
    while zero + k * step <= hi + 1e-9:
        if zero + k * step >= lo - 1e-9:
            out.append(round(zero + k * step, 6))
        k += 1
    return out


def chart(card, page, size):
    """Results with their margins of error, on an axis with a zero line and the limit of the rule."""
    c = page["chart"]
    f, zero, signed = unit(card, c["metrics"], c)
    R = [(k, card["metrics"][k]) for k in c["metrics"]]
    val = lambda m, z: None if m.get(z) is None else m[z] * f
    limit = None if c.get("threshold") is None else c["threshold"] * f
    every = [v for _, m in R for z in ("value", "low", "high") if (v := val(m, z)) is not None] + [zero] + ([limit] if limit is not None else [])
    lo, hi = min(every), max(every)
    pad = (hi - lo or 1) * 0.07
    lo, hi = lo - (pad if lo < zero or zero == 50 else 0), hi + pad
    if f == 100 and not signed:
        hi = min(hi, 100)
    of_limit = set(c.get("threshold_for", ())) or {r["metric"] for part in card["rule"].values() for r in part if r["value"] == c.get("threshold")} & set(c["metrics"]) or set(c["metrics"])
    span = []  # from where to where the limit is drawn: only at the rows that it speaks of
    left, right, edge = 14, size - 70, size - 14  # the numbers stand in their own column
    X = lambda v: left + (v - lo) / (hi - lo) * (right - left)
    chars = int((size - 90) / 7.4)
    y, rows, bands = 34, "", []
    drawn = limit is not None and limit != zero
    last = [k for k, _ in R if k in of_limit][-1] if drawn else None  # the word stands under this row
    for k, m in R:
        lines = max(len(wrap(m["label"][l], chars)) for l in ("en", "ru"))
        v, a, b = val(m, "value"), val(m, "low"), val(m, "high")
        main = " main" if k == card["plan"]["measure"] else ""
        rows += f'<g class="row{main}">' + tx(left, y, *comma(m["label"]).values(), "rl", mid=False, width=chars)
        rows += f'<g text-anchor="end">{tx(edge, y, *say(v, signed, 2 if f == 1 else 1), "rv", mid=False)}</g>'
        y += lines * 16 + 6
        if a is not None and b is not None:
            rows += f'<path class="ci" d="M{n(X(a))} {y}H{n(X(b))}M{n(X(a))} {y - 6}v12M{n(X(b))} {y - 6}v12"/>'
        rows += f'<circle class="dot" cx="{n(X(v))}" cy="{y}" r="6.500"/></g>'
        if k in of_limit:
            span.append((y - 13, y + 13))
        bands.append([y - 13, y + 13])
        y += 50 if k == last else 34  # room for the word at the limit
    end = bands[-1][1]
    upright = lambda x: "".join(f"M{n(x)} {a}V{b}" for a, b in bands)  # only beside the bars, never through the words
    T = ticks(lo, hi, zero)
    grid = "".join(f'<path class="grid" d="{upright(X(t))}"/>{tx(X(t), y - 12 + 17, *say(t, signed, 2 if f == 1 else 1), "m")}' for t in T)
    lines = f'<path class="zero" d="{upright(X(zero))}"/>'
    if drawn:
        side = X(limit) > size * 0.7
        lines += "".join(f'<path class="limit" d="M{n(X(limit))} {a}V{b}"/>' for a, b in span)
        lines += f'<g text-anchor="{"end" if side else "start"}">{tx(X(limit), span[-1][1] + 13, "limit", "порог", "lm", mid=False)}</g>'
    axis = tx(size / 2, y - 12 + 38, c["axis"]["en"], c["axis"]["ru"], "ax", width=int(size / 7.2))
    more = max(len(wrap(c["axis"][l], int(size / 7.2))) for l in ("en", "ru"))
    return f'<svg class="chart {"wide" if size > 400 else "tall"}" viewBox="0 0 {size} {y + 20 + more * 16}" role="img" aria-labelledby="chart-cap">{grid}{lines}{rows}{axis}</svg>'


def chart_caption(card, page):
    c = page["chart"]
    has = any(card["metrics"][k].get("low") is not None for k in c["metrics"])
    f, zero, signed = unit(card, c["metrics"], c)
    first = {l: re.sub(r"^0[.,]5\b", "50", c["zero"][l]) if zero == 50 else c["zero"][l] for l in ("en", "ru")}  # the axis counts out of 100
    first = {l: x if re.search(r"\d|\b(zero|ноль|half|половина)\b", x, re.I) else f"{zero}: {x}" for l, x in first.items()}  # say which line it is
    out = [u("read" if has else "point"), both({l: x[:1].upper() + x[1:].rstrip(".") + "." for l, x in first.items()})]
    if c.get("threshold") is not None and c["threshold"] * f == zero:
        out.append(both(("The limit from the rule is this same line.", "Порог из правила проходит по этой же линии.")))
    elif c.get("threshold") is not None:
        s = say(c["threshold"] * f, signed, 2 if f == 1 else 1)
        some = set(c.get("threshold_for", ())) or {r["metric"] for part in card["rule"].values() for r in part if r["value"] == c["threshold"]} & set(c["metrics"])
        part = (" It belongs only to the rows where it is drawn.", " Он относится только к тем строкам, где проведён.") if 0 < len(some) < len(c["metrics"]) else ("", "")
        out.append(both((f"The dashed line is the limit from the rule: {s[0]}.{part[0]}", f"Пунктир: порог из правила, {s[1]}.{part[1]}")))
    return " ".join(out)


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
                f'<p>{both((f"The program: {sure[0]} chances in 100 for", f"Программа: {sure[1]} шансов из 100 за"))} <b lang="akk">{escape(x["answer"])}</b>. <strong>{both(word)}</strong></p>'
                f'<small>{both(("It relies on", "Она опирается на"))} {escape(x["copy"])}</small><p lang="akk">{escape(x["copy_before"])}<b>{escape(x["copy_mark"])}</b>{escape(x["copy_after"])}</p></div>'
            )
        out += f'<figure class="fig"><h3>{both(("Two answers of the program", "Два ответа программы"))}</h3>{body}<figcaption>{both(e["caption"])} <a href="{e["source"]["url"]}">{escape(e["source"]["text"])}</a></figcaption></figure>'
    return out


# ---------- the parts of the page ----------
SIZES = ("base", "train", "tune", "test", "counts")


def sizes(page):
    """How many pieces, tablets or pairs stand behind the numbers."""
    rows = "".join(f'<div class="{k}"><dt>{u(k)}</dt><dd>{both(page["sizes"][k]["text"])}</dd></div>' for k in SIZES)
    return f'<section class="sizes"><h2>{u("much")}</h2><dl>{rows}</dl></section>'


def goal(g, counts):
    arrow = {"up": ("↑", "higher is better", "чем больше, тем лучше"), "down": ("↓", "lower is better", "чем меньше, тем лучше")}[g["direction"]]
    cells = "".join(f'<div class="{k}"><dt>{u(w)}</dt><dd>{both(g[k]["say"])}</dd></div>' for k, w in (("before", "was"), ("after", "now"), ("target", "aim")) if g.get(k))
    if g["kind"] == "check":
        head = both(g["label"])
    else:
        head = f'<span class="dir" aria-hidden="true">{arrow[0]}</span> {both(g["label"])} <small>{both(arrow[1:])}</small>'
    return f'<section class="goal"><h2>{u("goal")}</h2><p class="metric">{head}</p>{f"<dl>{cells}</dl>" if cells else ""}<p class="count">{both(counts["text"])}</p></section>'


def scene(i, page):
    if i not in SCENES:
        return ""
    yes, no, a, b = SCENES[i]
    one = lambda art, k, cap, mark: (
        f'<div class="pan {k}"><h3><i aria-hidden="true">{mark}</i> {u(k)}</h3><svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="scene-{k}">{art}</svg><p id="scene-{k}">{both(cap)}</p></div>'
    )
    return f'<section><h2>{u("idea")}</h2><p>{both(page["scene"]["idea"])}</p><div class="pans">{one(yes, "true", a, "✓")}{one(no, "false", b, "✕")}</div><p class="sm">{u("drawing")}</p></section>'


def how(page, planned=False):
    steps = "".join(
        f'<li><svg class="si" viewBox="0 0 24 24" aria-hidden="true">{icon(s["icon"])}</svg><div><h3>{both(s["title"])}</h3><p>{both(s["text"])}</p></div></li>' for s in page["steps"]
    )
    return f'<section><h2 id="how-h">{u("how_planned" if planned else "how")}</h2>{flow(page["flow"], False)}{flow(page["flow"], True)}<ol class="steps">{steps}</ol></section>'


def result(i, card, page, pic):
    c = f'<figure class="fig">{chart(card, page, 720)}{chart(card, page, 340)}<figcaption id="chart-cap">{chart_caption(card, page)}</figcaption></figure>' if page["chart"]["metrics"] else ""
    see = f'<p><a href="{escape(page["see"]["url"])}">{both(page["see"]["text"])}</a></p>' if page.get("see") else ""
    return f'<section><h2>{u("got")}</h2><p class="big">{both(page["result"])}</p>{see}{c}{extra(pic)}</section>'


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
    links = f'<a href="{REPO}hypotheses/{i}/card.json">card.json</a> {both(("holds the rule, all numbers, checksums and seeds.", "хранит правило, все числа, контрольные суммы и зёрна случайности."))} <a href="{REPO}HYPOTHESES.md#{i.lower()}">{both(("The full record", "Полная запись"))}</a>.'
    src = "".join(f'<li><a href="{escape(s["url"])}">{escape(s["text"])}</a></li>' for s in card["sources"])
    return f'<details><summary>{u("again")}</summary><div>{out}<ul>{"".join(f"<li>{x}</li>" for x in items)}</ul><p>{links}</p>{f"<ul class=src>{src}</ul>" if src else ""}</div></details>'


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
<script src="page.js"></script>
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
    differs = f"<p>{both(card['verdict_differs'])}</p>" if card.get("verdict_differs") and not re.search(r"\bclosed\b", p["result"]["en"], re.I) else ""  # the author has said it already
    second = f"<p>{both(('By the corrected rule the verdict would be', 'По исправленному правилу вывод был бы'))} «{both(VERDICT[card['second_rule']['verdict']])}».</p>" if card.get("second_rule") else ""
    return (
        HEAD.format(i=i, t_en=a(f"{i}. {q['en']}"), t_ru=a(f"{i}. {q['ru']}"), d_en=a(p["answer"]["en"]))
        + f'<header><a class="brand" href="../index.html">hepi</a><a class="all" href="../index.html#hypotheses">← {u("back")}</a>'
        + '<div class="seg" role="group" aria-label="Language / Язык"><button type="button" data-lang="en" lang="en">English</button><button type="button" data-lang="ru" lang="ru">Русский</button></div></header>\n<main>\n'
        + f'<div class="top"><p class="id">{i} <span class="kind">{both(GOAL[p["goal"]["kind"]])}</span></p><h1>{both(q)}</h1><p class="ans"><b class="v v-{v.replace(" ", "-")}"><i aria-hidden="true">{MARK[v]}</i> {both(VERDICT[v])}</b> {both(p["answer"])}</p></div>\n'
        + goal(p["goal"], p["sizes"]["counts"])
        + f'\n<section><h2>{u("why")}</h2><p>{both(p["why"])}</p></section>\n<section class="claim"><h2>{u("claim")}</h2><p>{both(p["claim"])}</p></section>\n'
        + scene(i, p)
        + "\n"
        + how(p, card["status"] == "planned")
        + sizes(p)
        + f'\n<section><h2>{u("when")}</h2><div class="yn"><div><h3>{u("yes")}</h3><p>{both(p["yes_if"])}</p></div><div><h3>{u("no")}</h3><p>{both(p["no_if"])}</p></div></div><p class="sm">{both(p["rule_timing"])}</p>{differs}{second}</section>\n'
        + result(i, card, p, pic)
        + f'\n<section><h2>{u("means")}</h2><p>{both(p["meaning"])}</p></section>\n<section><h2>{u("doubt")}</h2><p>{both(p["doubt"])}</p>{recount(card, p)}</section>\n'
        + again(i, card, p, last)
        + f'\n<nav class="pn">{side(k - 1, "prev", "prev")}{side(k + 1, "next", "next")}</nav>\n</main>\n</body>\n</html>\n'
    )
