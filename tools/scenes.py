"""The idea of each hypothesis as a drawing: what we would see if it is true, and if it is not. One entry per ID: two drawings of 360 x 210 with a
sentence under each, in English and Russian. The parts are in tools/draw.py. The drawings are schematic and hold no data and no real piece.

A new hypothesis gets a file of its own, tools/drawings/<ID>.py, so that two pull requests never add to the same place. See tools/drawings/README.md."""

import importlib.util
from pathlib import Path

from draw import arrow, ask, bar, crack, dots, icon, ok, photo, piece, ranks, rnd, scale, signs, solid, strip, tx, wedge

W, H = 360, 210
SCENES = {}


def scene(i, yes, no, say_yes, say_no):
    SCENES[i] = (yes, no, say_yes, say_no)


def join(x, y, w=62, h=74, gap=5, rows=("xxx", "xxx", "xxx"), rows2=None, seed=3, cls="", cls2="", **k):
    """Two pieces of one tablet: the broken sides fit."""
    return piece(x, y, w, h, rows, r=seed, cls=cls, seed=1, **k) + piece(x + w + gap, y, w, h, rows2 or rows, l=seed, cls=cls2, seed=2, **k)


def apart(x, y, w=62, h=74, gap=26, rows=("xxx", "xxx", "xxx"), rows2=None, cls="", cls2="cp", **k):
    """Two pieces of different tablets: the broken sides do not fit."""
    return piece(x, y, w, h, rows, r=3, cls=cls, seed=1, **k) + piece(x + w + gap, y, w, h, rows2 or rows, l=8, cls=cls2, seed=2, **k)


# ---------- reading photos ----------
def _r5(good):
    out = tx(116, 22, "Two search lists", "Два списка") + tx(291, 22, "Combined", "Общий")
    out += ranks(30, 40, 0, w=60, h=12) + ranks(136, 40, 3 if good else 0, w=60, h=12)
    out += tx(60, 204, "eBL") + tx(166, 204, "New reading", "Новое чтение")
    return out + tx(104, 100, "+") + arrow(205, 96, 235, 96) + ranks(262, 40, 8 if good else 0, w=60, h=12)


scene(
    "R5",
    _r5(True),
    _r5(False),
    ("The second list helps bring the right piece into the first ten of the combined list.", "Благодаря второму списку нужный обломок попал в десятку общего списка."),
    ("The piece stays below the first ten even after combining the lists.", "После объединения списков нужный кусок всё ещё ниже десятого места."),
)


# ---------- text ----------
def _t7(found):
    # A full row is five places. A border and tick mark the hit without relying on colour.
    out = tx(180, 24, "First ten results", "Первые десять мест")
    for k in range(10):
        x, y = 28 + k % 5 * 62, 44 + k // 5 * 60
        hit = found and k == 7
        out += piece(x, y, 52, 48, ("oo", "oo") if hit else (), l=k, seed=k, pad=10)
        if hit:
            out += f'<rect class="acc" x="{x-3}" y="{y-3}" width="58" height="54" rx="5"/>' + ok(x+50, y+1)
    if found:
        return out + tx(180, 190, "A match in the list", "Нужный кусок в десятке")
    return out + tx(180, 190, "No match in the list", "Нужного куска в десятке нет")


scene(
    "T7",
    _t7(True),
    _t7(False),
    ("The marked piece counts anywhere in the first ten.", "Отмеченный обломок засчитывается на любом месте в десятке."),
    ("A match further down the list does not count.", "Если нужный кусок ниже десятого места, попадания нет."),
)

# ---------- handwriting ----------
def _pairs(good):
    """H3 compares two pairs at a time. Either can look more alike."""
    out = ""
    for k in range(2):
        x = 14 + k * 178
        out += tx(x + 75, 26, *(("One tablet", "Одна табличка") if not k else ("Two tablets", "Две таблички")))
        out += piece(x, 42, 66, 82, ("xxx", "xx.", ".xx"), r=3, s=12, seed=k)
        out += piece(x + 78, 42, 66, 82, ("xx.", ".xx", "xxx"), l=8 if k else 3, s=12, seed=k+2, cls="cp" if k else "")
    x = 88 if good else 266
    return out + arrow(x, 164, x, 134, "on") + tx(x, 188, "Chosen pair", "Выбор программы")


scene(
    "H3",
    _pairs(True),
    _pairs(False),
    ("The program prefers the pair from one tablet. The target was to do this in at least 80% of comparisons.", "Программа выбрала пару с одной таблички. Цель — сделать такой выбор хотя бы в 80% сравнений."),
    ("The copy looks more like a match. Too many choices like this put the target out of reach.", "Программа сочла более похожими куски с разных табличек. Если так бывает слишком часто, цель не достигнута."),
)


# ---------- copies ----------
def _k2(repeated):
    # Only the underlined sequence can repeat across the two pieces.
    out = ""
    for k in range(2):
        x = 12 + k * 180
        out += tx(x + 78, 25, *(("One tablet", "Одна табличка") if not k else ("Two tablets", "Две таблички")))
        out += piece(x, 40, 70, 105, r=3) + piece(x + 84, 40, 70, 105, l=8 if k else 3, cls="cp" if k else "")
        for j in range(2):
            left = x + 9 + j * 84
            for y, row in ((51, (0, 1, 1) if not j else (2, 2, 0)), (123, (1, 0, 2) if not j else (0, 2, 1))):
                out += "".join(f'<path class="sg" d="{wedge(left + 18 * i, y, 14, t)}"/>' for i, t in enumerate(row))
            seq = (2, 0, 1) if not j or (k and repeated) else (1, 2, 0)
            out += "".join(f'<path class="sg on" d="{wedge(left + 18 * i, 87, 15, t)}"/>' for i, t in enumerate(seq))
            out += f'<path class="acc" d="M{left} 108h50"/>'
        words = ("Repeat", "Повтор") if k and repeated else ("Different passages", "Разные отрывки")
        out += tx(x + 78, 177, *words)
    return out


scene(
    "K2",
    _k2(True),
    _k2(False),
    ("The underlined sequence appears twice in the pair on the right. Repetition points to a copy.", "В правой паре подчёркнутая цепочка повторяется. Это довод в пользу копии."),
    ("The two copies preserve different passages. The lack of a repeat cannot tell the pairs apart.", "На копиях уцелели разные отрывки. По отсутствию повтора эти пары не различить."),
)


# ---------- small helpers for the rest ----------
def cols(x, y, items, w=44, h=110, gap=26):
    """Columns that say more or less. items: [(share, class, en, ru)]"""
    out = f'<path class="hair" d="M{x - 6} {y + h}h{len(items) * (w + gap) - gap + 12}"/>'
    for k, (v, c, en, ru) in enumerate(items):
        X = x + k * (w + gap)
        out += f'<rect class="slot {c}" x="{X}" y="{y + h - v * h:.0f}" width="{w}" height="{v * h:.0f}" rx="2"/>' + tx(X + w / 2, y + h + 17, en, ru, "m", width=12, step=14)
    return out


def lens(x, y, r=26, inner=""):
    return f'<circle class="ph" cx="{x}" cy="{y}" r="{r}"/>{inner}<circle class="acc" cx="{x}" cy="{y}" r="{r}"/><path class="acc" d="M{x + r * 0.7:.0f} {y + r * 0.7:.0f}l12 12"/>'


def grain(x, y, seed, r=20, cls="sg on", k=11):
    """Grains in the clay: the same seed gives the same pattern."""
    pts = [((rnd(seed, 31 * i, 7) - 0.5) * 1.4 * r, (rnd(seed + 50, 17 * i, 3) - 0.5) * 1.4 * r, 1.5 + 2 * rnd(seed + 90, 5 * i, 1)) for i in range(k)]
    return "".join(f'<circle class="{cls}" cx="{x + a:.1f}" cy="{y + b:.1f}" r="{c:.1f}"/>' for a, b, c in pts)


def size(x, y, w, cls="on"):
    """A measuring line."""
    return f'<path class="ar {cls}" d="M{x} {y - 5}v10M{x} {y}h{w}M{x + w} {y - 5}v10"/>'


def link(x1, y1, x2, y2, cls="on"):
    return f'<path class="ar {cls}" stroke-dasharray="3 4" d="M{x1} {y1}L{x2} {y2}"/>'


def book(x, y, en, ru, lines=("", ""), w=84, h=70):
    return f'<rect class="ph" x="{x}" y="{y}" width="{w}" height="{h}" rx="4"/><path class="hair" d="M{x + 8} {y}v{h}"/>{tx(x + w / 2 + 4, y + 20, en, ru)}{tx(x + w / 2 + 4, y + 44, *lines, "m", width=11, step=15)}'


def heap(x, y, k=9, cls="", w=100, h=80, seed=1):
    return "".join(piece(round(x + rnd(seed, 31 * i, 7) * (w - 24)), round(y + rnd(seed + 50, 17 * i, 3) * (h - 20)), 24, 20, l=i, r=i + 3, t=i + 5, cls=cls) for i in range(k))


def label(x, y, en, ru, w=90):
    return tx(x, y, en, ru, "m", width=max(6, int(w / 7.2)), step=15)


def mini(x, y, k, cls=""):
    return piece(x, y, 26, 24, ("xx",), l=k, r=k + 4, cls=cls, s=7, pad=6)


# ---------- text, the rest ----------
def _t1(model_first):
    out = tx(101, 28, "Same 50 pieces", "Те же 50 кусков") + tx(277, 28, "First choice", "Первый выбор")
    for k in range(50):
        x, y = 11 + 18 * (k % 10), 57 + 24 * (k // 10)
        out += piece(x, y, 14, 18, cls="dk" if k == 24 else "")
        if k == 24:
            out += f'<rect class="acc" x="{x-1}" y="{y-1}" width="16" height="20" rx="3"/>'
    for y, right, en, ru in [(78, model_first, "Model", "Модель"), (150, not model_first, "Program", "Программа")]:
        out += arrow(194, y, 220, y) + tx(280, y - 24, en, ru)
        out += piece(252, y - 14, 40, 36, cls="dk" if right else "cp")
        if right:
            out += f'<rect class="acc" x="250" y="{y-16}" width="44" height="40" rx="4"/>'
        out += ok(316, y + 4, right)
    return out


scene(
    "T1",
    _t1(True),
    _t1(False),
    ("Only the model puts the outlined piece first. We count a win for the model.", "Кусок в рамке первым выбрала только модель. Ей засчитываем победу."),
    ("Only the simple program puts it first. If both get it right or both miss, they tie.", "Нужный кусок первым выбрала только программа. Если обе угадали или обе ошиблись, это ничья."),
)


def _t2(mistakes):
    out = ""
    for x, has, en, ru in [(12, True, "Answer present", "Ответ есть"), (192, False, "Answer absent", "Ответа нет")]:
        out += tx(x + 78, 26, en, ru) + f'<rect class="ph" x="{x}" y="38" width="156" height="88" rx="6"/>'
        for k in range(6):
            pos = x + 20 + 45 * (k % 3)
            if k == 4 and not has:
                out += piece(pos, 89, 26, 24, ("xx",), cls="cp", s=7, pad=6)
            else:
                out += mini(pos, 50 + 39 * (k // 3), k)
        if has:
            out += f'<rect class="acc" x="{x+59}" y="84" width="38" height="34" rx="4"/>'
        if mistakes or has:
            out += arrow(x + 78, 150, x + (33 if mistakes else 78), 119, "on")
        out += ok(x + 78, 190, not mistakes)
    if mistakes:
        return out + tx(90, 170, "Wrong piece", "Не тот кусок") + tx(270, 170, "False alarm", "Ложная тревога")
    return out + tx(90, 170, "Right piece", "Верный выбор") + tx(270, 170, "No choice", "Отказ от выбора")


scene(
    "T2",
    _t2(False),
    _t2(True),
    ("The model picks the outlined piece when it is present and passes when it is absent. Only part of each list is shown.", "Модель выбирает обломок в рамке, а без него воздерживается от выбора. Показана часть каждого списка."),
    ("On the left the model overlooks the right piece. On the right there is no right piece to choose.", "Слева модель упускает нужный кусок. Справа ошибкой будет любой выбор."),
)


def _t3(gain):
    out = tx(180, 26, "Right piece among the first 50?", "Нужный кусок в первых 50?")
    for k, (en, ru) in enumerate([("Signs alone", "Общие знаки"), ("Several clues", "Несколько признаков"), ("Same clues plus a network", "Те же признаки и нейросеть")]):
        y = 64 + k * 54
        found = gain and k > 0
        out += tx(12, y + 5, en, ru, mid=False)
        out += f'<g transform="translate(246 {y-18})">'
        out += piece(0, 0, 49, 36, ("oo",) if found else (), r=4, cls="" if found else "cp") + "</g>"
        out += ok(326, y, found)
    return out


scene(
    "T3",
    _t3(True),
    _t3(False),
    ("In this example both searches using several clues include the piece. Adding the network makes no difference here.", "В этом примере оба способа с несколькими признаками находят обломок. Добавление сети здесь ничего не меняет."),
    ("In this example all three searches miss the piece. We count hits across all lists.", "Здесь все три способа упустили нужный кусок. Для сравнения считаем попадания по всем спискам."),
)


def _t4(good):
    out = tx(180, 24, "With an editor’s addition", "С дополнением издателя")
    for y, keep in [(40, True), (144, False)]:
        out += piece(25, y, 132, 43, r=5) + piece(177, y, 153, 43, l=5)
        out += f'<g transform="translate(0 {y+13})">' + signs(39, 0, "xxx", 15) + signs(96, 0, "oo", 15)
        if keep:
            out += '<path class="hair" d="M197 -7h-6v31h6M239 -7h6v31h-6"/>'
            out += signs(201, 0, "xx" if good else "oo", 15, seed=4 if good else 0)
        else:
            out += signs(201, 0, "??", 15)
        out += signs(262, 0, "oo" if good else "xx", 15, seed=0 if good else 6) + "</g>"
        if keep or good:
            end = 296 if good else 235
            out += f'<path class="acc" d="M96 {y+34}h34M{end-34} {y+34}h34"/>'
    return out + tx(180, 124, "Surviving signs only", "Только уцелевшие знаки")


scene(
    "T4",
    _t4(True),
    _t4(False),
    ("The underlined word survives on both pieces. We can still compare the lines without the signs in brackets.", "Подчёркнутое слово уцелело на обоих кусках. Строки можно сопоставить и без знаков в скобках."),
    ("On the second piece the matching word is in brackets. With the editor’s suggestion removed, the match disappears.", "На втором куске общее слово стоит в скобках. Если убрать догадку издателя, совпадение исчезнет."),
)


def _t5(good):
    out = piece(30, 56, 56, 52, ("xx", "xx"), r=5, s=13) + piece(180, 22, 56, 52, ("xx", "xx"), l=5, s=13) + piece(180, 126, 56, 52, ("oo", "oo"), l=9, r=2, s=13, cls="cp")
    out += tx(58, 128, "A", "А") + tx(208, 94, "B, same tablet", "Б, та же табличка") + tx(208, 198, "C, common phrase", "В, частая фраза")
    out += arrow(94, 72, 174, 44, "on") + arrow(174, 60, 94, 88, "on") + arrow(94, 100, 174, 144) + arrow(140, 178, 174, 164) + arrow(268, 124, 242, 140) + arrow(272, 150, 242, 154)
    out += tx(317, 24, "Order", "Порядок")
    for y, own in [(47, good), (105, not good)]:
        out += piece(297, y, 40, 38, cls="" if own else "cp") + tx(317, y + 24, *(("B", "Б") if own else ("C", "В")))
    return out


scene(
    "T5",
    _t5(True),
    _t5(False),
    ("A and B rank each other highly. In this example B moves ahead of C, a piece that matches many others.", "А и Б высоко в списках друг друга. Здесь Б обгоняет В, который подходит ко многим кускам."),
    ("Even with both clues, the piece with a common phrase stays ahead of the piece from the same tablet.", "Даже с обеими подсказками кусок с частой фразой остаётся выше куска той же таблички."),
)


def _t6(good):
    y = 128 if good else 66
    out = strip(148, 14, 158, [(0.08, 0.28, "sp q")], w=64)
    out += piece(26, 19, 66, 50, ("xxx", "xxx"), b=5, s=12) + arrow(98, 43, 139, 43)
    out += f'<g transform="translate(266 {y-19})">' + piece(0, 0, 66, 50, ("ooo", "ooo"), t=5, s=12) + "</g>"
    out += arrow(261, y + 5, 219, y + 5, "on")
    out += '<path class="ar on" d="M108 27h15M116 27V117M108 117h15"/>'
    out += '<rect class="acc" x="145" y="117" width="70" height="32" rx="3"/>'
    out += tx(56, 111, "Correct", "Верный") + tx(56, 130, "shift", "сдвиг")
    return out + ok(240, y + 24, good) + tx(180, 198, "Copy on another tablet", "Копия на другой табличке")


scene(
    "T6",
    _t6(True),
    _t6(False),
    ("The arrow from the second piece points to the correct lines, marked by the box.", "Стрелка от второго куска указывает на нужные строки. Они обведены рамкой."),
    ("A similar phrase higher up could lead the program to place the second piece too high.", "Из-за похожей фразы выше по тексту программа может поставить второй кусок слишком высоко."),
)


def _t8(good):
    out = tx(88, 24, "Examples", "Примеры") + tx(202, 24, "Program", "Программа") + tx(308, 24, "Top ten", "В десятке")
    for k, (more, larger) in enumerate([(False, False), (True, False), (True, True), (False, True)]):
        y = 52 + k * 42
        a = ("More", "Больше") if more else ("Original", "Прежние")
        b = ("New", "Новая") if larger else ("Original", "Прежняя")
        if k == 1:
            out += f'<rect class="acc" x="14" y="{y-19}" width="332" height="38" rx="6"/>'
        out += tx(88, y + 5, *a) + tx(202, y + 5, *b)
        out += ask(308, y) if k == 3 else ok(308, y, k == 2 or (k == 1 and good))
    return out


scene(
    "T8",
    _t8(True),
    _t8(False),
    ("Example of one search. The extra examples alone put the right piece in the first ten. The question mark shows the version we never tried.", "Пример одного поиска. Уже с новыми примерами нужный кусок входит в десятку. Знак вопроса отмечает вариант, который не испытывали."),
    ("Here the right piece reaches the first ten only with both changes. We cannot tell what the larger program would do on the old examples.", "Здесь кусок попал в десятку только после обоих изменений. Как справилась бы новая программа на прежних примерах, неизвестно."),
)


def _t9(new):
    out = ""
    for x, en, ru in [(91, "60 main pairs", "60 основных пар"), (269, "30 more pairs", "Ещё 30 пар")]:
        out += f'<rect class="ph" x="{x-81}" y="14" width="162" height="44" rx="6"/>' + tx(x, 41, en, ru)
        out += arrow(x, 64, 158 if x < 180 else 202, 88)
    out += join(132, 92, 45, 50, 6, ("xx", "xx"), s=10)
    if new:
        return out + tx(180, 168, "No earlier record", "Прежней записи нет") + tx(180, 192, "A specialist confirms the pair", "Специалист подтверждает пару")
    return out + tx(180, 168, "Already in the catalogue", "Уже есть в каталоге") + tx(180, 192, "Already known", "Пара уже известна")


scene(
    "T9",
    _t9(True),
    _t9(False),
    ("A previously unrecorded pair from either list would need a specialist’s confirmation.", "Чтобы засчитать ранее не записанную пару из любого списка, нужно подтверждение специалиста."),
    ("A match in the catalogue establishes that the pair was known. Without a record, the question stays open.", "Запись в каталоге означает, что о паре уже знали. Если записи нет, вопрос остаётся открытым."),
)


def _t10(good):
    out = ""
    for k, name in enumerate([("Lines on a copy", "Строки на копии"), ("Part of a tablet", "Часть таблички"), ("Both rank first", "Оба на первом месте"), ("Gap in a text", "Пробел в тексте")]):
        y = 29 + k * 50
        out += f'<rect class="ph" x="6" y="{y-18}" width="172" height="37" rx="5"/>'
        out += tx(92, y + 5, *name) + arrow(184, y, 222, 84 + 14 * k)
    out += tx(286, 67, "All lists", "Все списки")
    out += '<rect class="acc" x="228" y="78" width="116" height="54" rx="6"/>'
    return out + tx(286, 110, *(("Over 5%", "Выше 5%") if good else ("Under 5%", "Ниже 5%")))


scene(
    "T10",
    _t10(True),
    _t10(False),
    ("The entire range for the four lists together would have to be above 5%.", "Для успеха весь диапазон по четырём спискам вместе должен быть выше 5%."),
    ("If the entire range is below 5%, the combined result falls short. Each list on its own is much smaller.", "Если весь диапазон ниже 5%, общая цель не достигнута. В каждом списке по отдельности пар гораздо меньше."),
)


def _t11(passes):
    out = tx(180, 24, "An earlier and a later record", "Прежняя и более поздняя записи")
    out += join(120, 40, 56, 48, 8, ("xx", "xx"), cls="q")
    out += arrow(180, 96, 180, 116)
    out += '<path class="hair" stroke-dasharray="5 4" d="M12 130h111M237 130h111"/>'
    out += tx(180, 135, "Cutoff", "Порог")
    label = ("Read the pair", "Разобрать пару") if passes else ("Pair left out", "Пара отсеяна")
    return out + ok(180, 161, passes) + tx(180, 196, *label)


scene(
    "T11",
    _t11(True),
    _t11(False),
    ("If a pair passes, someone can check whether both pieces belong to the same tablet.", "Если пара прошла отбор, можно проверить, от одной ли таблички оба куска."),
    ("Even a correct pair can fall below the cutoff and never reach a reader.", "Даже верная пара может не пройти отбор. Тогда её тексты не попадут на проверку."),
)


def _t12(keep):
    out = tx(180, 24, "A known pair in a trial search", "Известная пара в пробном поиске")
    out += join(17, 53, 49, 56, 6, ("xx", "xx")) + arrow(128, 80, 161, 80)
    out += '<rect class="ph" x="170" y="39" width="172" height="80" rx="6"/>'
    out += tx(256, 69, "First ten", "Первая десятка") + ok(256, 94)
    out += arrow(256, 125, 256, 150)
    return out + tx(137, 180, "In the review queue?", "В очереди на проверку?") + ok(256, 174, keep)


scene(
    "T12",
    _t12(True),
    _t12(False),
    ("A pair can reach the first ten and stay on the list for review. It still needs checking.", "Пара может попасть в десятку и пройти отбор в очередь. Её ещё предстоит проверить."),
    ("A pair can reach the first ten and drop out before anyone checks it. Such losses make it hard to tell how many pairs belong together.", "Пара может попасть в десятку и выбыть до проверки. Из-за таких потерь трудно судить о том, сколько стыков есть на самом деле."),
)


def _t13(passes):
    out = tx(180, 24, "Check with shuffled signs", "Проверка с перемешанными знаками")
    for k, name in enumerate([("Starting pieces only", "Только исходные куски"), ("Every piece", "Все куски")]):
        y = 64 + k * 60
        out += tx(108, y + 5, *name)
        for j in range(3):
            x = 216 + j * 46
            mixed = k == 1 or j == 0
            out += piece(x, y - 22, 38, 44, cls="q" if mixed else "")
            if mixed:
                out += arrow(x + 7, y - 10, x + 31, y + 10, "on", 5) + arrow(x + 7, y + 10, x + 31, y - 10, "on", 5)
            else:
                out += signs(x + 7, y - 5, "xx", 10)
    label = ("At most 10 per 100", "Не больше 10 на 100") if passes else ("Over 10 per 100", "Больше 10 на 100")
    return out + tx(180, 187, *label)


scene(
    "T13",
    _t13(True),
    _t13(False),
    ("Crossed arrows mark shuffled pieces. Each version of the check allows at most 10 top-ten hits per 100 after shuffling.", "Скрещённые стрелки отмечают куски с перемешанными знаками. В каждом варианте проверки после перемешивания допускается до 10 попаданий в десятку на 100 поисков."),
    ("Too many hits after shuffling leave the gain unproven under that rule. The limit does not apply to ordinary searches.", "Если после перемешивания попаданий слишком много, по этому правилу выигрыш не доказан. На обычный поиск порог не распространяется."),
)


# ---------- reading photos, the rest ----------
def _r1(good):
    def row(y, en, ru, seed, hit):
        art = photo(8, y, 80, 80, piece(20, y + 9, 54, 46, ("xxx", "xxx"), r=seed, seed=seed, s=10))
        return (
            art + tx(164, y + 16, en, ru) + arrow(94, y + 44, 117, y + 44)
            + signs(128, y + 36, "x-xx-", 13, seed) + arrow(214, y + 44, 240, y + 44)
            + ranks(268, y, hit, w=66, h=7)
        )

    return row(8, "Own photo", "Своё фото", 3, 4 if good else 0) + row(112, "Unrelated photo", "Чужое фото", 7, 0)


scene(
    "R1",
    _r1(True),
    _r1(False),
    ("Only the photo of the starting piece brings the right piece into the first ten.", "Только со снимком исходного куска второй обломок попадает в десятку."),
    ("Both readings leave the right piece outside the first ten.", "С обоими чтениями нужный обломок остаётся за пределами десятки."),
)


def _r2(good):
    def row(y, en, ru, hit):
        return (
            tx(124, y + 20, en, ru) + f'<g transform="translate(0 {y})">' + signs(56, 40, "x-xxx-x", 16, 1) + "</g>"
            + arrow(199, y + 48, 240, y + 48) + ranks(270, y, hit, w=70, h=7)
        )

    return (
        row(8, "Trained on scholars’ texts", "Учили на текстах учёных", 0)
        + row(112, "Trained on photo readings", "Учили на чтениях фото", 3 if good else 0)
        + tx(124, 198, "Often with an error table", "Часто с таблицей ошибок")
    )


scene(
    "R2",
    _r2(True),
    _r2(False),
    ("Only the search trained on photo readings puts the other piece in the first ten.", "Второй кусок попадает в десятку только у программы, которую учили на чтениях фото."),
    ("Both searches miss the other piece in this example.", "В этом примере ни один поиск не вывел второй кусок в десятку."),
)


def _r3(good):
    out = photo(8, 62, 72, 82, piece(16, 70, 54, 52, ("xxx", "xxx"), r=3, s=11))
    out += arrow(84, 88, 98, 60) + arrow(84, 118, 98, 142)
    for y, row, en, ru, hit in ((8, "x---x-", "eBL reading", "Чтение eBL", 0), (112, "xxx-xx", "Fewer errors", "Меньше ошибок", 3 if good else 0)):
        out += tx(150 if y < 50 else 160, y + 20, en, ru) + signs(104, y + 36, row, 14, 1)
        out += arrow(214, y + 44, 240, y + 44) + ranks(268, y, hit, w=70, h=7)
    return out


scene(
    "R3",
    _r3(True),
    _r3(False),
    ("With fewer reading errors, the right piece reaches the first ten.", "Ошибок чтения стало меньше, и нужный кусок попал в десятку."),
    ("The reading improves, but the right piece is still outside the first ten.", "Чтение точнее, а нужный кусок по-прежнему за пределами десятки."),
)


def _r4(good):
    # Draw both lines at the same local height so that the surrounding signs stay the same.
    def line(y, middle):
        return f'<g transform="translate(36 {y})">' + signs(0, 0, "xxx.xxx", 18, 1) + signs(63, 0, middle, 18, 3) + "</g>"

    return (
        tx(107, 22, "Before correction", "До правки") + line(34, "-")
        + arrow(195, 43, 244, 43) + ranks(275, 8, 0, w=65, h=7)
        + arrow(108, 61, 108, 128, "on")
        + tx(122, 82, "Nearby signs and common errors", "Соседние знаки и частые ошибки", mid=False, width=17, step=18)
        + line(139, "o" if good else "-") + tx(107, 188, "After correction", "После правки")
        + arrow(195, 148, 244, 148) + ranks(275, 112, 3 if good else 0, w=65, h=7)
    )


scene(
    "R4",
    _r4(True),
    _r4(False),
    ("The program corrects the middle sign and the right piece reaches the first ten.", "Программа исправляет средний знак, и нужный обломок попадает в десятку."),
    ("The middle sign is still wrong. The piece stays outside the first ten.", "Ошибка в середине строки осталась. Нужный обломок в десятку не попал."),
)


def _r6(good):
    # The repeated writing is on a different tablet, with no matching break.
    out = tx(180, 22, "The same passage on two tablets", "Один отрывок на двух табличках")
    out += photo(8, 56, 90, 100, piece(21, 64, 62, 64, ("xxx", "xox", "xxx"), r=4, s=12, step=17))
    out += arrow(102, 98, 124, 98) + piece(132, 47, 98, 110, ("xxxxx", "xxxxx", "xoxxx", "xxxxx", "xxxxx"), s=12, step=17)
    out += arrow(238, 98, 260, 98) + ranks(286, 42, 2 if good else 0, w=62)
    return out + tx(54, 186, "Fragment", "Обломок") + tx(181, 186, "Copy", "Копия")


scene(
    "R6",
    _r6(True),
    _r6(False),
    ("Reading the signs helps the search put the other tablet near the top.", "Распознавание знаков помогает поднять другую табличку в начало списка."),
    ("The copy stays below the first ten even with the extra reader.", "Даже с дополнительным распознаванием копия остаётся за пределами десятки."),
)


def _r7(separate):
    # The photo check is distinct from the test for shared triples in the readings.
    out = piece(64, 34, 112, 108, ("xxxx", "xxxx", "xxxx"), r=3, s=17, pad=17)
    if separate:
        out += '<path class="lost" d="M194 34H296V142H194Z"/>' + ask(245, 88, 17)
    else:
        out += piece(176, 34, 120, 108, ("oooo", "oooo", "oooo"), l=3, s=17, pad=17)
    return photo(34, 14, 292, 156, out) + tx(180, 198, *(("One piece in the photo", "В кадре один обломок") if separate else ("Both pieces in the photo", "В кадре оба обломка")))


scene(
    "R7",
    _r7(True),
    _r7(False),
    ("The search has to find the other piece from the writing on this one.", "Второй кусок нужно найти по тексту первого."),
    ("The program can read signs on the very piece it needs to find.", "Программа может прочесть знаки на том самом куске, который ищет."),
)

def _r8(good):
    # Show the two sides of the decision threshold, without inventing a sample of answers.
    out = tx(180, 32, "Estimated share correct", "Оценка доли верных ответов")
    out += tx(180, 58, "Top 1% by confidence", "1% самых уверенных ответов")
    out += scale(34, 106, 292, ("None", "Ни одного"), ("All", "Все"))
    out += '<path class="ar" d="M180 94v32"/>' + tx(180, 148, "Half", "Половина")
    out += arrow(188 if good else 172, 106, 320 if good else 40, 106, "on", head=10)
    return out + tx(180, 190, *(("Above half", "Больше половины") if good else ("Below half", "Меньше половины")))


scene(
    "R8",
    _r8(True),
    _r8(False),
    ("Even the low end of the estimate would put the share above half.", "Даже по нижней границе прогноза верна больше чем половина ответов."),
    ("Even the high end of the estimate would leave the share below half.", "Даже по верхней границе прогноза верна меньше чем половина ответов."),
)


# ---------- handwriting and wedges, the rest ----------
def _h1(good):
    out = tx(180, 22, "Clues in the photos", "Что видно на снимках")
    for x, en, ru in ((14, "Photo setup", "Съёмка"), (128, "Writing and clay", "Письмо и глина"), (242, "Both", "Вместе")):
        inside = icon("photo", x + 31, 58, 40) if x == 14 else piece(x + 16, 51, 72, 55, ("xxx", "xxx"), r=7, s=13)
        out += photo(x, 40, 102, 88, inside) if x != 128 else inside
        out += tx(x + 51, 148, en, ru)
    if good:
        return out + tx(180, 189, "Together they help more", "Вместе точнее, чем по одной съёмке")
    return out + tx(180, 189, "No clear gain from adding clues", "Явной прибавки нет")


scene(
    "H1",
    _h1(True),
    _h1(False),
    ("Adding details of the signs and surface helps the program pick the pair from one tablet more often.", "Если добавить сведения о знаках и глине, программа чаще выбирает пару с одной таблички."),
    ("Knowing how the photos were taken already gives much the same result.", "Уже по одним условиям съёмки получается почти тот же результат."),
)


def _h2(good):
    def row(y, join_pair, keep):
        words = ("Join", "Стык") if join_pair else ("Copy", "Копия")
        out = tx(40, y + 42, *words) + piece(80, y, 80, 74, r=3)
        out += piece(174, y, 80, 74, l=3 if join_pair else 8, cls="" if join_pair else "cp")
        for x, w in ((120, 36), (214, 38 if keep else 54)):
            out += f'<path class="sg" d="{wedge(x - w/2, y + 37 - w/2, w, 2)}"/>'
            out += size(x - w/2, y + 84, w)
        words = ("Keep", "Оставить") if keep else ("Discard", "Отсеять")
        return out + ok(305, y + 26, keep) + tx(305, y + 58, *words)

    return row(8, True, good) + row(112, False, False)


scene(
    "H2",
    _h2(True),
    _h2(False),
    ("In this example the rule keeps the pair from one tablet and removes a copy.", "В этом примере правило сохраняет пару с одной таблички и отсеивает копию."),
    ("A large difference also occurs on a single tablet. Here the rule loses a known join.", "Большая разница встречается и на одной табличке. Здесь правило отсеивает известный стык."),
)


def _h4(good):
    def row(y, labels, en, ru):
        out = tx(14, y + 32, en, ru, mid=False, width=14, step=18)
        for k, letter in enumerate(labels):
            x = 138 + k * 53
            out += piece(x, y, 44, 44, r=k, cls="cp" if k >= 2 else "")
            out += f'<path class="sg" d="{wedge(x + 11, y + 10, 22, 2)}"/>'
            out += tx(x + 22, y + 63, letter)
        return out

    out = row(8, "AABB", "Correct labels", "Верные подписи")
    out += row(88, "ABAB", "Shuffled labels", "Перемешанные подписи")
    if good:
        return out + tx(180, 191, "Correct labels help", "С верными подписями точнее")
    return out + tx(180, 191, "Similar results", "Результаты близки")


scene(
    "H4",
    _h4(True),
    _h4(False),
    ("A and B stand for two tablets. Correct labels help the program distinguish joins from copies.", "Буквы A и B обозначают две таблички. С верными подписями программа чаще отличает стык от копии."),
    ("The choices are about as good after shuffling. It is unclear whether correct labels help.", "После перемешивания результат почти тот же. Польза верных подписей остаётся под вопросом."),
)


def _h5(good):
    def row(y, join_pair, keep):
        out = piece(12, y, 104, 64, r=3)
        out += piece(128, y, 104, 64, l=3 if join_pair else 8, cls="" if join_pair else "cp")
        for x, w in ((64, 24), (180, 24 if keep else 36)):
            out += f'<path class="sg on" d="{wedge(x - w - 3, y + 31 - w/2, w, 2)}{wedge(x + 3, y + 31 - w/2, w, 2)}"/>'
            out += size(x - w - 3, y + 76, 2*w + 6)
        words = ("Keep", "Оставить") if keep else ("Discard", "Отсеять")
        return out + ok(294, y + 22, keep) + tx(294, y + 56, *words)

    return row(13, True, good) + row(115, False, False)


scene(
    "H5",
    _h5(True),
    _h5(False),
    ("Here the group is equally wide on both pieces of one tablet. The rule keeps this join and removes the copy.", "В этом примере ширина группы знаков на обоих кусках одной таблички совпадает. Стык остался, копию отсеяли."),
    ("The same group can take up more space even on one tablet. The rule discards a real join.", "Даже на одной табличке та же группа может занять больше места. Правило отсеивает настоящий стык."),
)


def _cut(x, y, a, d, cls="acc"):
    """The profile of a wedge pressed into clay."""
    return f'<path class="{cls}" d="M{x} {y}h{30 - a}l{a} {d}l{a // 2} {-d}h{30 - a // 2}"/>'


def _h6(good):
    out = '<rect class="cl" x="12" y="22" width="128" height="76" rx="8"/><path class="hair" stroke-dasharray="4 4" d="M76 22v76"/>' + signs(22, 36, "oo.oo", 18, 2) + signs(22, 66, "oo.oo", 18, 3)
    out += tx(76, 118, "modern clay", "современная глина", "m") + _cut(46, 140, 12, 34) + _cut(46, 146, 12, 34, "ar") + tx(76, 202, "the two halves", "две половины", "m") + arrow(150, 160, 186, 160)
    for k, (a, d) in enumerate(((22, 18), (6, 26)) if good else ((12, 34), (12, 34))):
        x = 200 + k * 80
        out += f'<rect class="cl cp" x="{x}" y="22" width="66" height="76" rx="8"/>' + signs(x + 8, 36, "xxx", 14, 5 + k) + signs(x + 8, 66, "xxx", 14, 7 + k) + _cut(x + 2, 143, a, d, "ar")
    return out + tx(272, 118, "other plates", "чужие плитки", "m")


scene(
    "H6",
    _h6(True),
    _h6(False),
    ("The lines show the shape of the wedge impressions from the side.", "Линии показывают отпечатки клиньев сбоку."),
    ("All plates have the same profile. It does not say which halves belong together.", "У всех плиток профиль одинаков. По нему не видно, какие половины свои."),
)


def _h7(good):
    out = ""
    for k in range(2):
        x = 14 + k * 176
        out += piece(x, 12, 150, 114, l=4, t=6, b=9)
        out += f'<path class="hair" stroke-dasharray="4 4" d="M{x+75} 7v125"/>'
        for dx in (14, 90):
            out += signs(x + dx, 28, "oo" if not k else "xx", 19, 3)
            out += signs(x + dx, 81, "oo" if not k else "xx", 19, 7)
        out += f'<path class="{"acc" if k else "hair"}" d="M{x+8} 64h132M{x+56} 101l8 -13 8 11zM{x+91} 48l9 8 7 -6"/>'
        words = ("Other marks", "Другие следы") if k else ("Clear wedges", "Чёткие клинья")
        out += tx(x + 75, 151, *words)
    if good:
        return out + tx(180, 190, "Clear wedges help more", "По клиньям заметно точнее")
    return out + tx(180, 190, "No clear advantage", "Явного преимущества нет")


scene(
    "H7",
    _h7(True),
    _h7(False),
    ("The same scan is shown twice. Comparing clear wedges gives a reliable advantage over using other marks.", "Здесь дважды показан один скан. По чётким клиньям половины удаётся узнавать заметно чаще, чем по другим следам."),
    ("Chips, ruled lines and faint impressions can also help match the halves. The advantage of clear wedges is uncertain.", "Сколы, линии разметки и слабые оттиски тоже помогают узнать половинки. Преимущество чётких клиньев неясно."),
)


# ---------- clay ----------
def _c1(a, b, c):
    def one(x, k, **s):
        return piece(x, 40, 70, 84, ("xxx", "xxx", "xxx"), cls=k, s=13, **s) + f'<circle class="cl {k}" cx="{x + 35}" cy="150" r="13"/>'

    return tx(92, 26, "one tablet", "одна табличка", "m") + one(20, a, r=3) + one(95, b, l=3) + tx(284, 26, "a copy", "копия", "m") + one(248, c, l=8) + tx(180, 190, "colour of the clay", "цвет глины", "m")


scene(
    "C1",
    _c1("k1", "k1", "k2"),
    _c1("k2", "k1", "k1"),
    ("Two pieces of one tablet have the same colour. The copy has a different one.", "Два куска одной таблички одного цвета, а копия другого."),
    ("The pieces of one tablet differ in colour; perhaps they lay in different soil. A copy may be closer in colour than the neighbour.", "Куски одной таблички разного цвета: возможно, они лежали в разной земле. Копия может оказаться ближе по цвету, чем сосед."),
)


def _c2(good):
    def crop(x, seed):
        body = solid(x + 10, 36, 54, 51, ("xx", "xx"), d=19, r=3, s=12)
        frame = f'<rect class="acc" x="{x + 67}" y="57" width="13" height="28"/>'
        detail = f'<rect class="cl" x="{x + 17}" y="127" width="61" height="50" rx="3"/>'
        return photo(x, 27, 96, 96, body + frame) + link(x + 73, 85, x + 47, 127) + detail + grain(x + 47, 151, seed, 24)

    return (tx(111, 18, "same tablet", "одна табличка") + tx(300, 18, "copy", "копия")
            + crop(10, 7) + crop(118, 7) + crop(252, 11 if good else 7)
            + tx(180, 201, "patches from the breaks", "вырезки с изломов"))


scene(
    "C2",
    _c2(True),
    _c2(False),
    ("The patches help distinguish the matching pieces from the copy.", "По вырезкам с изломов легче отличить куски одной таблички от копии."),
    ("The clay in the copy looks just as similar. The patches give no extra clue.", "У копии глина выглядит так же. Вырезки не дают дополнительной подсказки."),
)


def _c3(good):
    def view(x, y, seed, wave):
        marks = grain(x, y, seed, 19, "sg", 8)
        if wave:
            marks += "".join(f'<path class="acc" d="M{x - 19} {y + dy}q5 -5 10 0t10 0t10 0t10 0"/>' for dy in (-9, 0, 9))
        return piece(x - 28, y - 20, 56, 40, l=seed, r=3) + marks

    views = view(59, 57, 7, not good) + view(153, 57, 7 if good else 8, not good)
    return (tx(106, 19, "two sides, one photo", "две стороны на одном фото") + tx(284, 19, "other piece", "чужой кусок")
            + photo(12, 27, 188, 70, views) + photo(237, 27, 95, 70, view(284, 57, 9, False))
            + tx(180, 126, "separate check with two photos", "отдельная проверка по двум снимкам")
            + photo(72, 134, 95, 70, view(119, 164, 8, False)) + photo(190, 134, 95, 70, view(237, 164, 9, False)))


scene(
    "C3",
    _c3(True),
    _c3(False),
    ("In the top row, the dots show how clay grain might link the two views. The lower row asks a separate question.", "Вверху на зерно глины указывают точки. По ним можно узнать вторую сторону куска. Нижний ряд показывает другую проверку."),
    ("In the top row the shared ripple in the image is a better clue. This tells us little about pieces in separate photos.", "Вверху вторая сторона лучше узнаётся по ряби на снимке. Для кусков на разных фото из этого мало что следует."),
)


def _c4(good):
    def side(x, seed, en, ru, cls=""):
        return (piece(x - 38, 59, 76, 85, ("xxx",), s=15, cls=cls)
                + lens(x, 123, 24, grain(x, 123, seed, 17)) + tx(x, 183, en, ru))

    return (tx(116, 23, "one scan", "один скан") + tx(298, 23, "other scan", "другой скан")
            + '<rect class="hair" x="5" y="34" width="222" height="167" rx="12"/>'
            + side(52, 7, "front", "лицо") + arrow(97, 103, 134, 103)
            + side(177, 7 if good else 9, "its back", "свой оборот") + side(298, 9 if good else 7, "other back", "чужой оборот", "cp"))


scene(
    "C4",
    _c4(True),
    _c4(False),
    ("The front is more like its own back than the other back.", "По неровностям на глине лицевая сторона больше похожа на свой оборот."),
    ("In this comparison the back of the other tablet looks more similar.", "В этом сравнении больше похож оборот другой таблички."),
)


# ---------- shape ----------
def _edge(x, y, seed, h=108, deep=9, cls="acc"):
    return f'<path class="{cls}" d="M' + "L".join(f"{x + o:.1f} {y + k:.1f}" for k, o in crack(seed, h, 9, deep)) + '"/>'


def _s1(good):
    """What was measured is the gap between the last sign of a line on one piece and its first sign on the other, not the clay."""

    def pair(x, seed, gaps, en, ru, cls=""):
        out = piece(x, 26, 70, 128, r=3) + piece(x + 78, 26, 66, 128, l=seed, cls=cls)
        for k, g in enumerate(gaps):
            y, a = 38 + 23 * k, x + 74 - g / 2
            out += signs(a - 28, y, "xx", 11, k) + signs(a + g + 2, y, "xx", 11, k + 9) + size(a, y + 6, g)
        return out + tx(x + 72, 178, en, ru)

    return pair(8, 3, (24,) * 5 if good else (16, 40, 20, 34, 24), "a join", "стык") + pair(202, 8, (18, 42, 14, 36, 22), "unrelated pair", "чужая пара", "cp") + tx(180, 202, "gap between the signs of one line", "просвет между знаками одной строки", "m")


scene(
    "S1",
    _s1(True),
    _s1(False),
    ("The short lines measure the gap between signs across the break.", "Короткие отрезки показывают расстояние между знаками по обе стороны излома."),
    ("The gap of a join is as ragged as that of an unrelated pair, so it does not tell them apart.", "У стыка просвет такой же рваный, как у чужой пары, и отличить их по нему нельзя."),
)


def _s2(good):
    out = solid(62, 66, 60, 66, ("xx", "xx"), r=3, s=14)
    for x, y in ((78, 12), (78, 166), (10, 76), (146, 76), (10, 14), (146, 14)):
        out += f'<rect class="ph" x="{x}" y="{y}" width="34" height="32" rx="2"/>' + piece(x + 7, y + 7, 20, 18, l=x, r=y)
    out += tx(34, 156, "six views of a scan", "шесть видов скана", "m", width=9, step=15) + arrow(188, 98, 218, 98) + _edge(268, 40, 3, 110, 14, "zero")
    rebuilt = _edge(272, 40, 3, 110, 13) if good else '<path class="acc" d="M268 40Q298 95 268 150"/>'
    out += f'<g stroke-dasharray="6 3">{rebuilt}</g>' + tx(274, 28, "the break", "излом")
    return (out + '<path class="zero" d="M178 169h28"/><path class="acc" stroke-dasharray="6 3" d="M178 191h28"/>'
            + tx(216, 174, "scan", "скан", mid=False) + tx(216, 196, "from six views", "по шести видам", mid=False))


scene(
    "S2",
    _s2(True),
    _s2(False),
    ("The reconstructed edge follows the small hollows in the scan.", "На модели видны даже мелкие впадины излома."),
    ("The reconstruction smooths over the hollows. The error is too large to check the fit.", "На модели впадины сгладились. Ошибка слишком велика для примерки."),
)


def _s3(good):
    def two(x, own, en, ru):
        def half(X, s, left):
            pts = [(X + o, 44 + k) for k, o in crack(s, 100, 8, 10)] if good else [(X, 44), (X, 144)]
            far, line = X - 50 if left else X + 50, "L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
            return f'<path class="cl{"" if own or left else " cp"}" d="M{far} 44L{line}L{far} 144Z"/><path class="acc" d="M{line}"/>'

        return half(x + 52, 3, True) + half(x + 64, 3 if own else 8, False) + tx(x + 58, 168, en, ru)

    return tx(180, 24, *(("an exact scan", "точный скан") if good else ("a rough scan", "грубый скан")), "m") + two(28, True, "matching half", "своя половина") + two(216, False, "unrelated half", "чужая половина") + tx(180, 200, "breaks made in the computer", "изломы сделаны в компьютере", "m")


scene(
    "S3",
    _s3(True),
    _s3(False),
    ("Only the matching half should fit the simulated break closely.", "К искусственному излому должна плотно прилегать только своя половина."),
    ("If the scan is rough, everything is smooth, and an unrelated half fits just as well.", "Если скан груб, всё сглажено, и чужая половина подходит не хуже."),
)


def _s4(good):
    def two(x, close, en, ru):
        left = "M0 0L6 21L-5 40L3 63L-4 82L0 100"
        right = "M0 0L8 21L-2 40L5 63L-2 82L2 100" if close else "M12 0L6 21L18 40L14 63L20 82L12 100"
        return (f'<g transform="translate({x} 39)"><rect class="hit" opacity=".45" x="-6" width="27" height="100"/>'
                + f'<path class="cl" d="{left}H-72V0Z"/><path class="cl" d="{right}H72V0Z"/>'
                + signs(-60, 16, "xxx", 12) + signs(24, 16, "xxx", 12, 3)
                + signs(-60, 70, "xxx", 12) + signs(24, 70, "xxx", 12, 3)
                + size(-3, 40, 2 if close else 20) + '</g>' + tx(x, 165, en, ru))

    return (tx(180, 22, "front edges in the models", "края лицевых сторон на моделях")
            + two(88, good, "one tablet", "одна табличка") + two(272, False, "with a copy", "с копией")
            + tx(180, 198, "compare the gaps", "сравниваем просветы", "m"))


scene(
    "S4",
    _s4(True),
    _s4(False),
    ("The pieces that belong together leave a narrower gap.", "У соседних кусков одной таблички просвет уже."),
    ("The two gaps look much the same even though only one pair belongs together.", "Просветы похожи, хотя только слева оба куска от одной таблички."),
)


def _s5(good):
    out = tx(66, 22, "wedge", "клин") + tx(211, 22, "front", "лицо") + tx(304, 22, "back", "оборот")
    out += '<path class="cl" d="M8 62h116L66 169z"/><path class="hair" d="M66 90L8 62M66 90l58 -28M66 90V169"/>'
    out += "".join(f'<path class="acc" d="M{18 + 7 * k} {75 + 13 * k}L63 {97 + 9 * k}"/>' for k in range(5))
    out += link(39, 101, 156, 47) + link(93, 102, 156, 143)
    out += tx(251, 48, "left face", "левая грань") + tx(251, 143, "right face", "правая грань")
    for x, y, grooves in ((176, 57, (6, 12, 26, 34)), (269, 57, (6, 12, 26, 34) if good else (9, 21, 28, 40)),
                          (176, 152, (8, 24, 30)), (269, 152, (12, 20, 36))):
        out += f'<rect class="cl" x="{x}" y="{y}" width="70" height="47" rx="4"/>'
        cls = "acc" if y == 57 else "zero"
        out += "".join(f'<path class="{cls}" d="M{x + 4} {y + k}h62"/>' for k in grooves)
    return out


scene(
    "S5",
    _s5(True),
    _s5(False),
    ("The pattern repeats more clearly on the left faces, where we expect marks from the reed fibres.", "На левых гранях, где ждали следов волокон, рисунок повторяется точнее."),
    ("The patterns on the left faces match no better than those on the right.", "Рисунки на левых гранях совпадают не лучше, чем на правых."),
)


def _s6(good):
    def profile(y, close):
        line = "M161 0h44l27 40l49 -40h59" if close else "M161 0h44q30 29 76 0h59"
        return (f'<g transform="translate(0 {y})"><path class="zero" d="M161 0h44l27 45l49 -45h59"/>'
                + f'<path class="acc" stroke-dasharray="7 4" d="{line}" transform="translate(0 -3)"/></g>')

    return (tx(66, 30, "one wedge", "один клин") + piece(17, 42, 100, 103)
            + '<path class="sg" d="M33 62h68L67 124z"/><path class="acc" d="M13 85h110"/>'
            + arrow(123, 85, 151, 60) + arrow(123, 85, 151, 132)
            + tx(246, 21, "Marigold V2") + profile(38, True)
            + tx(246, 109, "another program", "другая программа") + profile(125, not good)
            + '<path class="zero" d="M42 193h34"/><path class="acc" stroke-dasharray="7 4" d="M167 193h34"/>'
            + tx(84, 198, "scan", "скан", mid=False) + tx(209, 198, "from the photo", "по снимку", mid=False))


scene(
    "S6",
    _s6(True),
    _s6(False),
    ("The profile from Marigold V2 follows the scan more closely.", "У Marigold V2 профиль углубления ближе к скану."),
    ("Both programs reproduce the impression equally well.", "Обе программы одинаково точно передают форму оттиска."),
)


def _s7(good):
    """Compare a reference find with one from its field lot and one from another spot."""
    def find(x, large):
        if large:
            return solid(x - 34, 68, 61, 76, ("xxx", "xxx", "xxx"), d=10, s=10)
        return solid(x - 21, 86, 38, 42, ("xx", "xx"), d=5, s=8, pad=7)

    return (tx(111, 23, "same field number", "общий полевой номер") + tx(291, 23, "other spot", "другое место")
            + '<rect class="hair" x="6" y="38" width="211" height="132" rx="35"/>'
            + '<rect class="hair" x="232" y="38" width="122" height="132" rx="35" stroke-dasharray="5 3"/>'
            + find(59, True) + find(163, good) + find(292, not good)
            + tx(59, 194, "start here", "образец") + tx(163, 194, "same group", "своя группа") + tx(292, 194, "other group", "чужая группа"))


scene(
    "S7",
    _s7(True),
    _s7(False),
    ("The middle tablet is closer in size to the first one.", "К первой табличке по размеру ближе та, что в середине."),
    ("Here the closer match comes from another spot.", "Здесь по размеру ближе находка из другого места."),
)


def _s8(good):
    """A tablet in four pieces; from one of them the outline of the whole is guessed (broken line). Below, the piece from the side: it thins towards its old edges."""
    x, y, w, h = 14, 30, 58, 58
    out = tx(x + 60, 18, "the tablet, in pieces", "табличка в кусках", "m")
    out += piece(x, y, w, h, ("xxx", "xxx"), r=3, b=5) + piece(x + w + 5, y, w, h, ("xxx", "xxx"), l=3, b=6, seed=2, cls="cp")
    out += piece(x, y + h + 5, w, h, ("xxx", "xxx"), r=4, t=5, seed=3, cls="cp") + piece(x + w + 5, y + h + 5, w, h, ("xxx", "xxx"), l=4, t=6, seed=4, cls="cp")
    out += arrow(144, 88, 176, 88)
    X, Y, W2, H2 = (196, 30, 121, 121) if good else (178, 26, 176, 98)
    out += tx(266, 18, "estimated outline", "оценка контура", "m")
    out += piece(196, 30, w, h, ("xxx", "xxx"), r=3, b=5)
    out += f'<rect class="hair" fill="none" stroke-dasharray="6 5" x="{X}" y="{Y}" width="{W2}" height="{H2}" rx="7"/>'
    out += '<path class="acc" d="M196 83V35l5 -5h48"/>'
    out += '<path class="cl" d="M14 184q4 -13 26 -15l32 -2l-4 8l5 9l-4 8l3 7l-32 -2q-22 -2 -26 -13z"/>' + tx(84, 178, "side view", "вид сбоку", "m", mid=False)
    return out + tx(84, 195, "thinner at the original edge", "тоньше у края таблички", "m", mid=False)


scene(
    "S8",
    _s8(True),
    _s8(False),
    ("The estimated outline fits the tablet. The piece sits in its correct corner, at the upper left.", "Контур совпал с размером таблички. Кусок на своём месте, в левом верхнем углу."),
    ("The outline is too wide and the piece sits too far from the left edge.", "Контур слишком широк, а кусок слишком далеко от левого края."),
)


# ---------- copies, the rest ----------
def _k1(same_first):
    out = arrow(25, 30, 25, 180, "on")
    for k, same in enumerate((same_first, not same_first)):
        y = 20 + k * 94
        out += piece(52, y, 88, 74, ("xxx", "xxx"), l=3 if same else 9, cls="" if same else "cp", s=16, pad=16)
        out += tx(158, y+42, *(("Same tablet", "Та же табличка") if same else ("Copy", "Копия")), mid=False)
    return out


scene(
    "K1",
    _k1(True),
    _k1(False),
    ("The first piece from this tablet comes before every known copy.", "Кусок этой таблички опередил все известные копии."),
    ("We counted searches where a copy appeared above the first piece from this tablet.", "Считали случаи, когда копия в списке выше первого обломка той же таблички."),
)

def _k3(good):
    l, r = (("xxxo", "xxxo", "xxxo"), ("oxxx", "oxxx", "oxxx")) if good else (("xx..", "xxx.", "xx.."), ("..xx", ".xxx", "..xx"))
    out = piece(56, 36, 92, 104, l, r=3, s=14) + piece(186, 36, 92, 104, r, l=3, s=14) + "".join(link(136, 53 + 29 * k, 194, 53 + 29 * k) for k in range(3) if good)
    words = ("Strict rule keeps the pair", "Строгое правило оставит пару") if good else ("Strict rule loses the pair", "Строгое правило отсеет пару")
    return out + ok(167, 162, good) + tx(167, 196, *words)


scene(
    "K3",
    _k3(True),
    _k3(False),
    ("Here the surviving lines fit together and both rules keep the pair.", "Здесь уцелевшие строки продолжают друг друга. Пара проходит обе проверки."),
    ("Here the signs near the break are gone. The strict rule discards the join. The looser one may still keep it.", "У излома знаки стёрлись. Строгое правило отсеивает стык, а по мягкому пара ещё может пройти."),
)


def _balance(x, tilt, en, ru, mark):
    return f'<path class="ar" d="M{x} 92v66M{x - 22} 158h44M{x - 58} {92 + tilt}L{x + 58} {92 - tilt}"/>' + mini(x - 72, 66 + tilt, 3, "on") + mini(x + 46, 66 - tilt, 8, "cp") + mark + tx(x, 188, en, ru)


def _k4(good):
    out = _balance(92, 22 if good else 6, "Text and photos", "Текст и снимки", icon("text", 60, 14, 24) + icon("photo", 98, 14, 24))
    return out + _balance(268, 6, "Area alone", "Разница площадей", icon("measure", 256, 14, 24))


scene(
    "K4",
    _k4(True),
    _k4(False),
    ("The solid piece stands for the known join. With text and photos the scales tip its way more often.", "Сплошной контур обозначает известный стык. По тексту и снимкам весы чаще склоняются в его пользу."),
    ("Both approaches favour the known join about as often. The dashed outline stands for the rejected pair.", "Оба способа примерно одинаково часто выбирают стык. Пунктиром обозначена отвергнутая пара."),
)


def _k5(good):
    # The boxes show the two sets of four, without assigning results to individual pairs.
    out = ""
    for k in range(2):
        y = 12 + k * 72
        words = ("Joins", "Стыки") if not k else ("Copies", "Копии")
        out += tx(12, y + 32, *words, mid=False)
        for j in range(4):
            x = 82 + 68*j
            out += f'<rect class="book" x="{x}" y="{y}" width="61" height="54" rx="4"/>'
            out += piece(x + 6, y + 9, 22, 36, ("x", "x"), r=2, s=9, pad=6)
            out += piece(x + 33, y + 9, 22, 36, ("x", "x"), l=8 if k else 2, s=9, pad=6, cls="cp" if k else "")
    if good:
        return out + tx(180, 184, "More than half the joins", "Больше половины стыков")
    return out + tx(180, 184, "Fewer than half the joins", "Меньше половины стыков")


scene(
    "K5",
    _k5(True),
    _k5(False),
    ("For the idea to hold, handwriting must support more than half of the joins in the top row even with the answers hidden.", "Для успеха почерк должен говорить в пользу большинства стыков в верхнем ряду и при скрытых ответах."),
    ("Support for fewer than half would count against the idea. The lower row helps us look for false matches.", "Если почерк говорит за меньшинство стыков, это довод против гипотезы. На нижнем ряду проверяем, бывают ли ложные совпадения."),
)


def _k6(good):
    out = piece(16, 62, 76, 80, ("xxx", "xxx", "xxx"), r=5, s=14)
    out += tx(54, 166, "Start", "Наш кусок") + arrow(100, 101, 129, 101)
    for k, same in enumerate((good, not good)):
        y = 20 + k * 95
        candidate = piece(145, 0, 62, 66, ("xx", "xx"), l=5 if same else 9, cls="" if same else "cp", seed=int(same), s=15)
        out += f'<g transform="translate(0 {y})">{candidate}</g>'
        words = ("Same tablet", "Та же табличка") if same else ("Other tablet", "Другая табличка")
        out += tx(220, y + 39, *words, mid=False)
    return out


scene(
    "K6",
    _k6(True),
    _k6(False),
    ("The program ranks the piece of the same tablet higher. This is one win.", "Кусок той же таблички оказался выше. Это одна победа."),
    ("A piece of another tablet ranks higher. It may repeat the passage or carry a different part of the work.", "Выше оказался кусок другой таблички. На нём может быть и тот же отрывок, и другая часть произведения."),
)


# ---------- checked pairs ----------
def _p1(good):
    art = piece(22, 42, 66, 70, ("xxx",), r=3, s=12) + piece(88, 42, 66, 70, ("xxx",), l=3, s=12)
    out = photo(10, 30, 160, 120, art + tx(54, 98, "K.111") + tx(122, 98, "K.222"))
    out += arrow(178, 90, 206, 90) + tx(90, 176, "Invented numbers", "Условные номера")
    if good:
        return out + book(218, 12, "CDLI", "CDLI", ("No link", "Связи нет"), w=122) + book(218, 96, "eBL", "eBL", ("No link", "Связи нет"), w=122) + ask(279, 190)
    return out + book(218, 12, "CDLI", "CDLI", ("111 + 222", "111 + 222"), w=122) + lens(279, 134, 34, tx(279, 140, "K.227")) + tx(279, 202, "Or a misread digit", "Или ошибка в цифре")


scene(
    "P1",
    _p1(True),
    _p1(False),
    ("If the digits are right and the link is missing, a specialist still needs to confirm the pair.", "Если цифры верны, а записи о связи нет, пару ещё должен подтвердить специалист."),
    ("A catalogue already links the numbers, or the program misread a digit.", "Связь уже указана в каталоге или программа ошиблась в цифре."),
)


def _p2(good):
    out = tx(180, 25, "Pairs listed together in eBL", "Доля пар, связанных в eBL")
    out += tx(180, 49, "24 December 2026", "24 декабря 2026 года", "m")
    out += tx(88, 94, "“Possibly”", "«Возможно»") + tx(272, 94, "“Certainly not”", "«Точно нет»")
    out += tx(180, 94, ">" if good else "=")
    out += icon("judge", 164, 119, 32)
    return out + tx(180, 179, "Who recorded the link?", "Кто записал стык?")


scene(
    "P2",
    _p2(True),
    _p2(False),
    ("The share is higher for “possibly”, even when someone else recorded the link.", "У «возможно» доля выше, даже если связь записал другой человек."),
    ("The shares could be equal. Or the person who made the note could have entered the link too.", "Доли могут совпасть. Или тот, кто оставил пометку, сам записал и стык."),
)


def _p3(good):
    if good:
        return join(92, 24, 84, 116, 4, ("xxxx", "xxxx", "xxxx", "xxxx"), s=13) + ask(180, 164) + tx(180, 198, "A possible fit", "Такое расположение возможно")

    def cell(x, y, art, en, ru):
        return art + tx(x + 72, y + 84, en, ru, "m") + ok(x + 146, y + 24, False, 9)

    a = piece(16, 12, 50, 54, ("oo", "xx"), r=3, s=12) + piece(82, 12, 50, 54, ("oo", "xx"), l=8, s=12, cls="cp")
    b = piece(200, 12, 66, 54, ("xx", "xx"), r=3, s=12) + piece(244, 20, 66, 44, ("xx",), l=3, s=12, cls="cp")
    c = piece(16, 112, 56, 54, ("xx",), s=12) + tx(44, 158, "4") + piece(84, 112, 50, 54, ("xx",), l=8, s=12, cls="cp") + tx(109, 158, "5")
    d = piece(236, 104, 26, 66, ("x", "x", "x", "x"), s=10, pad=7) + '<path class="ar" d="M280 104v66M275 104h10M275 170h10"/>'
    return (
        cell(4, 0, a, "Repeated line", "Повтор строки")
        + cell(186, 0, b, "Pieces overlap", "Куски наложились")
        + cell(4, 104, c, "Wrong column order", "Порядок колонок")
        + cell(186, 104, d, "Column too tall", "Колонка высока")
    )


scene(
    "P3",
    _p3(True),
    _p3(False),
    ("If the clay and the writing fit, a specialist can check the pair.", "Если форма и текст согласуются, пару можно передать специалисту для проверки."),
    ("Each of the four proposed arrangements met a different objection.", "Для каждой из четырёх пар нашлась своя причина для отказа."),
)


def _p4(good):
    out = icon("list", 20, 32, 40) + tx(76, 57, "Original list", "Исходный список", mid=False)
    out += icon("search", 20, 92, 40) + tx(76, 118, "Check earlier records", "Проверка прежних записей", mid=False)
    if good:
        return out + ok(40, 174, True, 15) + tx(76, 179, "A specialist confirms a pair", "Специалист подтвердил пару", mid=False)
    return out + icon("lock", 20, 154, 40) + tx(76, 179, "No cases left open", "Открытых случаев нет", mid=False)


scene(
    "P4",
    _p4(True),
    _p4(False),
    ("A specialist confirms that two pieces belong together and no earlier record of the link is found.", "Специалист подтверждает, что куски от одной таблички. Прежних записей о связи не нашли."),
    ("All pairs are ruled out or already on record. As long as any remain open, this outcome is undecided.", "Все пары отклонены или уже известны. Пока остаются открытые случаи, такой вывод делать рано."),
)


# ---------- naming and restoring a text ----------
def _i1(good):
    out = piece(10, 48, 72, 112, ("oox", "xoo", "ooo", "oox", "xoo"), l=2, r=5, t=7, b=4, s=13, seed=4) + label(48, 184, "small piece", "мелкий обломок", 70)
    A = [68 + 16 * k for k in range(5)] if good else [36, 126, 52, 152, 90]
    out += strip(154, 26, 140, [(0.26, 0.8, "sp hit")] if good else [], w=52, en="text A", ru="текст А") + strip(272, 26, 140, [], w=52, en="text B", ru="текст Б")
    out += "".join(link(88, 64 + 20 * k, 148, a, "on" if good else "") for k, a in enumerate(A))
    return out + (ok(180, 12, True, 9) if good else ask(180, 12, 9) + ask(298, 12, 9))


scene(
    "I1",
    _i1(True),
    _i1(False),
    ("Several lines in a row could identify the work and the passage.", "Несколько строк подряд могут указать на произведение и место в нём."),
    ("The runs are scattered. Text A is no better than text B, and the choice is a guess.", "Цепочки разбросаны. Текст А ничем не лучше текста Б, и выбор случаен."),
)


def _line(x, y, middle, scale=1):
    """Repeat the flanking signs exactly. The centre is hidden, supplied or checked."""
    out = piece(0, 0, 190, 46)
    for k, kind in enumerate((1, 0, middle, 1, 2)):
        left = 14 + k * 34
        if k == 2:
            out += f'<rect class="{"lost" if kind is None else "acc"}" x="{left-4}" y="7" width="31" height="31" rx="3"/>'
        if kind is not None:
            out += f'<path class="sg" d="{wedge(left, 12, 22, kind)}"/>'
    return f'<g transform="translate({x} {y}) scale({scale})">{out}</g>'


def _g1(good):
    out = ""
    for k, (en, ru, middle) in enumerate((
        ("Hidden sign", "Скрыли знак", None),
        ("Copy", "Копия", 2),
        ("Original", "Открыли знак", 2 if good else 0),
    )):
        y = 12 + k * 68
        out += tx(8, y+28, en, ru, mid=False) + _line(118, y, middle)
    return out + ok(335, 170, good, 14)


scene(
    "G1",
    _g1(True),
    _g1(False),
    ("We uncover the hidden sign to check the reading suggested by the copy.", "Открываем спрятанный знак и сверяем его с подсказкой из копии."),
    ("The copy uses a different sign. A confident suggestion can be wrong.", "В копии стоит другой знак. Даже уверенный ответ бывает ошибочным."),
)


# These panels illustrate two cases, not alternative verdicts about a whole experiment.
EXAMPLES = {
    "K1": (("Piece of the same tablet first", "Выше кусок той же таблички"), ("Copy first", "Выше копия")),
    "T7": (("Hit", "Попадание"), ("Miss", "Промах")),
    "T14": (("Correct first choice", "Первый выбор верный"), ("Wrong first choice", "Первый выбор ошибочен")),
    "R7": (("Separate piece", "Отдельный кусок"), ("Answer in the photo", "Подсказка на снимке")),
    "G1": (("Exact match", "Совпадение"), ("Different reading", "Расхождение")),
}

# ---------- one file for each newer hypothesis ----------
def load(folder=Path(__file__).resolve().parent / "drawings"):
    """Each <ID>.py there defines yes, no, say_yes and say_no, and may borrow the parts above."""
    for p in sorted(folder.glob("*.py")):
        if p.stem in SCENES:
            raise ValueError(f"{p.name}: {p.stem} is drawn already")
        spec = importlib.util.spec_from_file_location(f"drawing_{p.stem}", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        scene(p.stem, m.yes, m.no, m.say_yes, m.say_no)


load()
