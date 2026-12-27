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
def _r5(second, place):
    return (
        photo(8, 62, 74, 86, piece(18, 72, 54, 56, ("xxx", "xxx", "xxx"), r=3, s=9))
        + arrow(86, 95, 108, 62)
        + arrow(86, 115, 108, 148)
        + tx(154, 26, "reading 1", "чтение 1", "m")
        + signs(116, 36, "xx-xo", 13, 1)
        + signs(116, 56, "-xx-x", 13, 2)
        + tx(154, 118, "reading 2", "чтение 2", "m")
        + signs(116, 128, second[0], 13, 1)
        + signs(116, 148, second[1], 13, 2)
        + arrow(202, 62, 238, 92)
        + arrow(202, 148, 238, 116)
        + ranks(266, 22, place)
    )


scene(
    "R5",
    _r5(("oxxx-", "xx-ox"), 3),
    _r5(("xx-xo", "-xx-x"), 0),
    ("The readings are wrong in different places. Together they lift the neighbour into the first ten.", "Чтения ошибаются в разных местах. Вместе они поднимают соседа в первую десятку."),
    ("The second reading adds nothing. The neighbour stays below the first ten.", "Второе чтение ничего не добавляет. Сосед остаётся ниже первой десятки."),
)


# ---------- text ----------
def _t7(good):
    """What was compared: the earlier program, and the same program with seven more groups of clues."""

    def row(y, more, en, ru, place):
        out = tx(8, y, en, ru, mid=False) + piece(8, y + 12, 52, 52, ("xx", "xx"), r=5, s=13) + arrow(66, y + 38, 86, y + 38)
        out += f'<rect class="slot cp" x="94" y="{y + 12}" width="38" height="52" rx="4"/>' + icon("text", 102, y + 27, 22)
        out += "".join(f'<rect class="slot hit" x="{140 + 24 * (k % 4)}" y="{y + 12 + 28 * (k // 4)}" width="20" height="24" rx="4"/>' for k in range(7) if more)
        return out + arrow(136 if not more else 238, y + 38, 262, y + 38) + ranks(290, y - 4, place, slots=5, w=56)

    return row(20, False, "earlier program", "прежняя программа", 0) + row(122, True, "plus seven groups of clues", "и ещё семь групп подсказок", 2 if good else 0)


scene(
    "T7",
    _t7(True),
    _t7(False),
    ("With the seven added groups of clues (filled) the neighbour moves up into the list that a person looks through.", "С семью добавленными группами подсказок (закрашены) сосед поднимается в начало списка."),
    ("The added clues change nothing: the neighbour stays far down the list.", "Добавленные подсказки ничего не меняют: сосед остаётся далеко внизу списка."),
)


# ---------- handwriting ----------
def _pairs(joins, copies, s=12, s2=17, rows=("ooo", "ooo")):
    return (
        tx(76, 18, "one tablet", "одна табличка", "m")
        + piece(14, 26, 58, 60, rows, r=3, s=s)
        + piece(78, 26, 58, 60, rows, l=3, s=s)
        + tx(264, 18, "same work, another tablet", "то же сочинение, другая", "m")
        + piece(200, 26, 58, 60, rows, r=3, s=s)
        + piece(272, 26, 72, 60, rows, l=8, s=s2, cls="cp", seed=5)
        + dots(24, 142, 310, joins, "hit")
        + dots(24, 164, 310, copies, "cp")
        + scale(16, 162, 328, ("writing alike", "почерк похож"), ("unlike", "не похож"))
    )


scene(
    "H3",
    _pairs([0.02, 0.08, 0.13, 0.2, 0.27, 0.36], [0.58, 0.66, 0.73, 0.82, 0.9, 0.97]),
    _pairs([0.05, 0.21, 0.38, 0.55, 0.7, 0.9], [0.1, 0.28, 0.45, 0.6, 0.78, 0.96], 12, 12),
    ("One hand on one tablet. The joins (filled) and the copies (hollow) stand apart, and a line between them decides.", "На одной табличке одна рука. Стыки (закрашены) и копии (пустые) стоят порознь, и граница между ними решает дело."),
    ("The groups run into each other. No line tells a join from a copy.", "Группы перемешаны. Никакая граница не отделит стык от копии."),
)


# ---------- copies ----------
def _k2(a, b, c, d, right):
    return (
        tx(82, 18, "one tablet", "одна табличка", "m")
        + piece(14, 28, 66, 98, a, r=3, s=13)
        + piece(86, 28, 66, 98, b, l=3, s=13, seed=2)
        + tx(274, 18, "two tablets", "две таблички", "m")
        + piece(200, 28, 66, 98, c, r=3, s=13)
        + piece(284, 28, 66, 98, d, l=8, s=13, cls="cp")
        + bar(14, 162, 138, 0.06 if right else 0.6, "shared text", "общий текст")
        + bar(200, 162, 150, 0.8 if right else 0.6, "shared text", "общий текст", "cp")
    )


scene(
    "K2",
    _k2(("xxx", "xxx", "xxx", "xxx"), ("xxx", "xxx", "xxx", "xxx"), ("xxx", "ooo", "ooo", "ooo"), ("ooo", "ooo", "ooo", "xxx"), True),
    _k2(("xxx", "ooo", "ooo", "xxx"), ("ooo", "ooo", "xxx", "xxx"), ("xxx", "xxx", "ooo", "ooo"), ("ooo", "ooo", "xxx", "xxx"), False),
    ("Two pieces of one tablet hold different places of the text. The same lines on both pieces mean two tablets.", "На двух кусках одной таблички разные места текста. Если на обоих уцелели одни и те же строки, это две таблички."),
    ("Joins share as much text as copies do. The amount says nothing.", "У стыков общего текста столько же, сколько у копий. Его количество ничего не говорит."),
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
def _t1(a, b):
    grid = "".join(mini(100 + c * 30, 20 + r * 29, c * 7 + r, "on" if (r, c) == (2, 1) else "") for r in range(5) for c in range(4))
    return piece(10, 60, 66, 74, ("xxx", "xxx", "xxx"), r=5) + label(43, 156, "lines break off", "строки оборваны", 80) + grid + ranks(242, 40, a, w=38) + ranks(304, 40, b, w=38) + tx(259, 14, "language model", "языковая модель", "m", width=8, step=15) + tx(323, 29, "program", "программа", "m")


scene(
    "T1",
    _t1(1, 4),
    _t1(3, 3),
    ("The language model reads the candidates and puts the right piece first. The simple program puts it lower.", "Языковая модель прочитывает кандидатов и ставит нужный кусок первым. Простая программа ставит его ниже."),
    ("Both put the right piece in the same place. Reading adds nothing.", "Оба ставят нужный кусок на одно и то же место. Чтение ничего не даёт."),
)


def _t2(false):
    def tray(x, has):
        return f'<rect class="ph" x="{x}" y="34" width="150" height="92" rx="6"/>' + "".join(mini(x + 12 + c * 45, 44 + r * 40, 9 if (r, c) == (0, 1) and not has else r * 5 + c, "on" if has and (r, c) == (0, 1) else "") for r in range(2) for c in range(3))

    out = tray(14, True) + tray(196, False) + tx(89, 24, "the neighbour is here", "сосед в списке", "m") + tx(271, 24, "a stranger in its place", "вместо соседа чужой кусок", "m")
    out += arrow(89, 156, 82, 74, "on") + tx(89, 176, "this one", "вот этот") + ok(89, 194, True, 9)
    if false:
        return out + arrow(271, 156, 224, 114, "on") + tx(271, 176, "this one", "вот этот") + ok(271, 194, False, 9)
    return out + tx(271, 160, "no join here", "стыка нет") + ok(271, 182, True, 9)


scene(
    "T2",
    _t2(False),
    _t2(True),
    ("With the neighbour in the list the language model names it. With a strange piece in its place it says that there is no join.", "Когда сосед в списке есть, языковая модель его называет. Когда вместо него чужой кусок, говорит, что стыка нет."),
    ("The model names a piece even when the neighbour is not there: a false alarm.", "Модель называет какой-нибудь кусок, даже когда соседа в списке нет: ложная тревога."),
)


def _t3(good):
    ys = [24 + k * 29 for k in range(6)]
    names = (("signs", "знаки"), ("words", "слова"), ("other tablets", "другие таблички"), ("network", "сеть"))
    ends = (1, 1, 1, 1) if good else (0, 2, 4, 5)
    out = piece(8, 70, 60, 70, ("xxx", "xxx", "xxx"), r=5)
    for k, (nm, e) in enumerate(zip(names, ends)):
        y = 44 + k * 38
        out += tx(142, y + 5, *nm, width=9, step=13) + link(74, 105, 98, y, "") + arrow(188, y, 246, ys[e] + 12, "on" if good and k < 3 else "")
    pos = 1 if good else 3
    return out + "".join(mini(254, y, k, "on" if k == pos else "") for k, y in enumerate(ys)) + tx(318, ys[pos] + 17, "neighbour", "сосед", "m")


scene(
    "T3",
    _t3(True),
    _t3(False),
    ("Weak hints of different kinds meet on one piece. The neighbour moves up the list.", "Слабые подсказки разного рода сходятся на одном куске. Сосед поднимается в списке."),
    ("Every hint points to another piece. Together they are no better than the signs alone.", "Каждая подсказка указывает на свой кусок. Вместе они не лучше одних знаков."),
)


def _t4(good):
    return (
        piece(20, 40, 92, 96, ("oooo", "oooo", "oooo"), r=5, s=13)
        + piece(118, 40, 126, 96, ("??oooo", "??oooo", "??oooo"), l=5, s=13)
        + '<path class="bad" d="M126 46l34 84m0 -84l-34 84"/>'
        + tx(132, 24, "added by an editor, now taken out", "дописал издатель, теперь убрано", "m")
        + "".join(link(94, 58 + 30 * k, 162, 58 + 30 * k) for k in range(3) if good)
        + ranks(292, 24, 1 if good else 6, w=54)
        + tx(132, 164, *(("the lines still meet", "строки всё равно сходятся") if good else ("nothing links the pieces", "куски ничто не связывает")))
    )


scene(
    "T4",
    _t4(True),
    _t4(False),
    ("The signs that an editor added are removed. The lines that survive still meet, and the neighbour stays first.", "Знаки, дописанные издателем, убраны. Уцелевшие строки всё равно сходятся, и сосед остаётся первым."),
    ("Without the added signs the link is gone: they had been copied from the neighbour.", "Без дописанных знаков связь пропадает: их списали как раз с соседа."),
)


def _t5(good):
    out = piece(30, 56, 56, 52, ("xx", "xx"), r=5, s=13) + piece(180, 22, 56, 52, ("xx", "xx"), l=5, s=13, cls="on") + piece(180, 126, 56, 52, ("oo", "oo"), l=9, r=2, s=13, cls="cp")
    out += tx(58, 128, "A", "А") + tx(208, 92, "B, neighbour", "Б, сосед") + tx(208, 198, "C, stock phrases", "В, ходовые фразы")
    out += arrow(94, 72, 174, 44, "on") + arrow(174, 60, 94, 88, "on") + arrow(94, 100, 174, 144) + arrow(140, 178, 174, 164) + arrow(268, 124, 242, 140) + arrow(272, 150, 242, 154)
    return out + ranks(306, 24, 2 if good else 7, w=44, other=(8,) if good else (2,))


scene(
    "T5",
    _t5(True),
    _t5(False),
    ("Real neighbours choose each other. A piece full of stock phrases is chosen by all and chooses nobody back, so it drops.", "Настоящие соседи выбирают друг друга. Кусок с ходовыми фразами выбирают все, а он в ответ никого, поэтому он опускается."),
    ("Asking back changes nothing: the piece with the stock phrases stays above the neighbour.", "Встречный вопрос ничего не меняет: кусок с ходовыми фразами стоит выше соседа."),
)


def _t6(good):
    yb = 128 if good else 34
    out = strip(150, 12, 164, [(0.12, 0.36, "sp q"), (0.68, 0.92, "sp hit") if good else (0.12, 0.36, "sp hit")], w=56, en="other tablets with the same text", ru="другие таблички с тем же текстом")
    out += piece(26, 28, 66, 50, ("xxx", "xxx"), b=5, s=12) + piece(268, yb, 66, 50, ("ooo", "ooo"), t=5, s=12) + arrow(98, 52, 142, 52) + arrow(262, yb + 24, 214, yb + 18)
    if good:
        return out + '<path class="ar on" d="M222 52h12M228 52V122M222 122h12"/>' + tx(300, 92, "the gap is right", "промежуток верен", "m", width=11)
    return out + tx(300, 116, "the right place is far below", "верное место намного ниже", "m", width=14) + ok(238, 34, False)


scene(
    "T6",
    _t6(True),
    _t6(False),
    ("Both pieces find their place in the text, as other tablets hold it. The number of lines between them comes out right.", "Оба куска находят своё место в тексте, который уцелел на других табличках. Число строк между ними выходит верным."),
    ("One piece lands on a similar phrase elsewhere. The number of lines between them is wrong.", "Один кусок садится на похожую фразу в другом месте. Число строк между ними неверно."),
)


def _t8(good):
    def knob(y, en, ru, art):
        return f'<rect class="ph" x="19" y="{y}" width="82" height="62" rx="6"/>{art}' + tx(60, y + 78, en, ru, "m", width=20)

    pairs = "".join(mini(27 + 14 * k, 20 + 5 * k, k) for k in range(4))
    tree = '<g transform="translate(-123 70)"><path class="acc" d="M182 42v14M182 56l-22 14M182 56l22 14M160 70l-10 12M160 70l10 12M204 70l-10 12M204 70l10 12"/></g>'
    bars = [(0.5, "", "before", "раньше"), (0.78 if good else 0.5, "hit", "examples only", "только примеры"), (0.9, "", "both", "обе сразу")]
    return knob(12, "more examples", "больше примеров", pairs) + knob(108, "another build", "другое устройство", tree) + cols(146, 44, bars, w=34, gap=40) + tx(236, 24, "right piece in the first ten", "нужный кусок в первой десятке", "m")


scene(
    "T8",
    _t8(True),
    _t8(False),
    ("New examples alone already raise the result: collecting more of them pays.", "Результат растёт уже от одних новых примеров: значит, их стоит собирать дальше."),
    ("New examples alone change nothing. The result rises only when the build of the program is changed as well.", "От одних новых примеров ничего не меняется. Результат растёт, только когда меняют и устройство программы."),
)


def _t9(good):
    out = heap(14, 20, 12, w=110, h=70) + '<path class="acc" d="M14 104h112l-34 30H48z"/>' + arrow(70, 138, 70, 158) + mini(44, 166, 2) + mini(74, 166, 2) + arrow(130, 176, 172, 110)
    for k in range(3):
        new = good and k == 1
        y = 24 + k * 62
        out += mini(180, y, k, "on" if new else "") + mini(208, y, k + 4, "on" if new else "")
        out += tx(300, y + 10, *(("not in the books", "в книгах нет") if new else ("already known", "уже известна")), "" if new else "m", width=11, step=15)
    return out


scene(
    "T9",
    _t9(True),
    _t9(False),
    ("Among the pairs that are confirmed there is one that nobody had written down.", "Среди подтверждённых пар есть такая, которую никто раньше не записал."),
    ("Every confirmed pair was already known. The search repeats what scholars have found.", "Все подтверждённые пары уже были известны. Поиск повторяет то, что нашли учёные."),
)


def _t10(good):
    out = heap(6, 60, 8, w=70, h=80)
    names = (("A: lines", "А: строки"), ("B: whole", "Б: целая"), ("C: mutual", "В: взаимно"), ("D: a gap", "Г: пробел"), ("at random", "наугад"))
    for r, nm in enumerate(names):
        y = 24 + r * 37
        hits = (3, 2, 4, 2, 0)[r] if good else int(r == 2)
        out += link(80, 104, 96, y + 6, "") + tx(102, y + 11, *nm, "" if r < 4 else "m", mid=False)
        out += "".join(f'<circle class="{"pt hit" if (k * 7) % 20 < hits else "pt cp"}" cx="{194 + (k % 10) * 16}" cy="{y + 12 * (k // 10)}" r="4"/>' for k in range(20))
    return out


scene(
    "T10",
    _t10(True),
    _t10(False),
    ("The four ways together bring clearly more confirmed pairs (filled) than 5 in 100. Pairs drawn at random bring almost none.", "Четыре способа вместе дают заметно больше подтверждённых пар (закрашены), чем 5 на 100. Выбор наугад почти ничего не даёт."),
    ("All four ways together come back almost empty, like drawing at random.", "Все четыре способа вместе почти пусты, как и выбор наугад."),
)


def _new(good, en, ru, dark):
    out = '<path class="acc" d="M10 96v64h84V96"/>' + heap(16, 84, 6, w=74, h=68, seed=4) + tx(52, 180, en, ru, "m") + arrow(102, 110, 140, 90)
    c = "q" if dark else ""
    if good:
        return out + join(150, 48, 74, 84, 4, ("xxxx", "xxxx", "xxxx"), ("oooo", "oooo", "oooo"), cls=c, s=12) + ok(226, 158) + tx(226, 192, "the lines run on", "строки продолжаются")
    return out + apart(150, 48, 74, 84, 34, ("xxxx", "oooo", "oooo"), ("oooo", "oooo", "xxxx"), cls=c, s=12) + ok(242, 158, False) + tx(242, 192, "the same lines twice", "одни строки дважды")


scene(
    "T11",
    _new(True, "new pieces", "новые куски", True),
    _new(False, "new pieces", "новые куски", True),
    ("A new piece (light) continues the lines of an old one (dark): one tablet.", "Новый кусок (светлый) продолжает строки старого (тёмного): это одна табличка."),
    ("The same lines stand on both pieces. It is a copy, another tablet with the same text.", "На обоих кусках одни и те же строки. Это копия, другая табличка с тем же текстом."),
)
scene(
    "T12",
    _new(True, "new pieces", "новые обломки", False),
    _new(False, "new pieces", "новые обломки", False),
    ("Among the pairs in our lists there is one whose lines run on: one tablet, and nobody has recorded it.", "Среди пар в наших списках есть такая, где строки продолжаются: это одна табличка, и никто её не записал."),
    ("Our lists hold only pairs like this one: the same place of a text on two tablets.", "В наших списках только такие пары: одно и то же место текста на двух разных табличках."),
)


def _t13(good):
    out = tx(92, 20, "it learned here", "училась здесь", "m") + tx(270, 20, "it searches here", "ищет здесь", "m")
    out += join(26, 32, 60, 62, 5, ("xxx", "xxx")) + tx(92, 116, "Babylonian", "вавилонские") + arrow(160, 66, 192, 66, "on")
    out += piece(204, 32, 60, 62, ("ooo", "ooo"), r=3, seed=8, cls="q") + piece(269, 32, 60, 62, ("ooo", "ooo"), l=3, seed=9, cls="q") + tx(270, 116, "Hittite", "хеттские")
    a, b = (0.75, 0.45) if good else (0.5, 0.5)
    return out + bar(40, 148, 280, a, "the trained program", "обученная программа") + bar(40, 186, 280, b, "the simple search", "простой поиск", "cp")


scene(
    "T13",
    _t13(True),
    _t13(False),
    ("What the program learned on one language helps with another: it finds more neighbours than the simple search.", "То, чему программа научилась на одном языке, помогает и на другом: соседей она находит больше, чем простой поиск."),
    ("On another language the trained program is no better than the simple search.", "На другом языке обученная программа не лучше простого поиска."),
)


# ---------- reading photos, the rest ----------
def _r1(good):
    out = photo(8, 20, 76, 76, piece(18, 28, 54, 48, ("xxx", "xxx"), r=3, s=11)) + arrow(90, 58, 112, 58) + signs(120, 40, "x-?x-", 13, 1) + signs(120, 60, "-o-?x", 13, 2)
    out += tx(160, 26, "its own reading", "своё чтение", "m") + arrow(206, 58, 236, 58) + ranks(262, 16, 4 if good else 0, slots=5, w=70)
    return out + signs(120, 146, "-x?-x", 13, 5) + signs(120, 166, "x-x?-", 13, 6) + tx(160, 132, "of another tablet", "чужое чтение", "m") + arrow(206, 160, 236, 160) + ranks(262, 118, 0, slots=5, w=70)


scene(
    "R1",
    _r1(True),
    _r1(False),
    ("Even a poor reading of its own photo brings the neighbour into the list. The reading of another tablet does not.", "Даже плохое чтение своего фото приводит соседа в список. Чтение чужой таблички не приводит."),
    ("With its own reading the neighbour is found no more often than with a foreign one.", "По своему чтению сосед находится не чаще, чем по чужому."),
)


def _r2(good):
    def row(y, a, b, en, ru, hit):
        out = piece(10, y, 62, 46, a, s=11) + piece(18, y + 8, 62, 46, b, s=11) + tx(8, y + 74, en, ru, "m", mid=False)
        return out + arrow(92, y + 30, 122, y + 30) + piece(130, y + 5, 78, 50, ("x-?x", "-xo-"), r=3, s=12) + arrow(216, y + 30, 246, y + 30) + ranks(272, y - 4, hit, slots=5, w=66)

    return row(16, ("xxx", "xxx"), ("xxx", "xxx"), "learned on clean text", "училась на чистом тексте", 0) + row(120, ("x-?", "?x-"), ("-x?", "x?x"), "learned on bad readings", "училась на чтениях с ошибками", 3 if good else 0)


scene(
    "R2",
    _r2(True),
    _r2(False),
    ("A program that has practised on bad readings, most often with a table of common mistakes as well, copes with them and finds the neighbour.", "Программа, которая училась на чтениях с ошибками, чаще всего ещё и с таблицей частых ошибок, справляется с ними и находит соседа."),
    ("Neither the practice nor the table changes anything: both miss the neighbour equally often.", "Ни такая учёба, ни таблица ничего не меняют: обе промахиваются одинаково часто."),
)


def _r3(good):
    out = photo(8, 62, 72, 82, piece(16, 70, 54, 52, ("xxo", "xxx"), r=3, s=11)) + arrow(84, 88, 98, 60) + arrow(84, 118, 98, 142)
    better = "xxox-x" if good else "xx-x-x"
    for y, first, second, en, ru, hit in ((16, "x---x-", "-x--x-", "old reading", "старое чтение", 0), (118, better, "xx-xxx", "better reading", "чтение точнее", 3 if good else 0)):
        out += tx(150, y + 4, en, ru, "m") + signs(104, y + 14, first, 13, 1) + signs(104, y + 34, second, 13, 2) + arrow(206, y + 32, 240, y + 32) + ranks(266, y - 4, hit, slots=5, w=70)
    return out


scene(
    "R3",
    _r3(True),
    _r3(False),
    ("Fewer mistakes in the reading, and the neighbour comes into the list.", "Ошибок в чтении меньше, и сосед попадает в список."),
    ("Fewer mistakes, but the same list. Perhaps the rare sign, by which a neighbour is known, is still missing.", "Ошибок меньше, а список тот же. Возможно, редкий знак, по которому узнают соседа, так и не прочитан."),
)


def _r4(good):
    out = tx(80, 24, "a reading with a mistake", "чтение с ошибкой", "m") + signs(22, 38, "xxx-xxx", 15, 1) + arrow(82, 62, 82, 104, "on") + tx(94, 78, "what usually stands between such signs", "что обычно стоит между такими знаками", "m", mid=False, width=21, step=14)
    out += signs(22, 114, "xxxoxxx" if good else "xxxxxxx", 15, 1 if good else 3) + tx(84, 156, "the photo is not used", "фото не используют", "m")
    return out + ranks(290, 12, 0, slots=5, w=56) + ranks(290, 114, 3 if good else 0, slots=5, w=56) + arrow(160, 46, 262, 46) + arrow(160, 122, 262, 146)


scene(
    "R4",
    _r4(True),
    _r4(False),
    ("Counts of sign sequences put the right rare sign back (in colour), and the neighbour comes into the list.", "Подсчёт цепочек знаков возвращает верный редкий знак (цветной), и сосед попадает в список."),
    ("The list stays the same. Perhaps the counts put in a common sign where a rare one stood.", "Список остаётся прежним. Возможно, подсчёт подставляет частый знак вместо редкого."),
)


def _r6(good):
    out = piece(8, 60, 78, 70, ("xxxx", "xoxx", "xxxx"), r=3, s=13) + label(47, 152, "one rare sign", "один редкий знак", 90) + arrow(92, 94, 116, 94)
    out += "".join(piece(126, 12 + k * 64, 84, 54, ("xxxx", "xoxx" if k == 1 else "xxxx"), s=14, seed=k + 4, cls="on" if k == 1 else "") for k in range(3))
    return out + arrow(218, 100, 246, 100) + ranks(274, 24, 2 if good else 0, w=62)


scene(
    "R6",
    _r6(True),
    _r6(False),
    ("When the signs are read more correctly, the other tablet with the same text rises into the first ten.", "Когда знаки прочитаны вернее, другая табличка с тем же текстом поднимается в первую десятку."),
    ("The more correct reading does not move the copy.", "Более верное чтение не сдвигает копию с места."),
)


def _r7(good):
    out = photo(10, 14, 156, 92, join(22, 24, 62, 54, 0, ("xxx", "xxx"), ("ooo", "ooo"), s=12)) + photo(194, 14, 156, 92, piece(206, 24, 62, 54, ("xxx", "xxx"), r=3, s=12) + '<rect class="lost" x="276" y="24" width="60" height="54" rx="4"/>')
    out += tx(88, 126, "neighbour glued on", "сосед приклеен", "m") + tx(272, 126, "alone", "кусок один", "m")
    return out + bar(26, 160, 124, 0.85, "gain", "прибавка") + bar(210, 160, 124, 0.8 if good else 0.03, "gain", "прибавка")


scene(
    "R7",
    _r7(True),
    _r7(False),
    ("The better reading finds more neighbours on both kinds of photos.", "Лучшее чтение находит больше соседей на снимках обоих видов."),
    ("The gain is there only where the neighbour is already glued on and can be read from the same photo.", "Прибавка есть только там, где сосед уже приклеен и прочитан с того же снимка."),
)


def _r8(good):
    out = heap(8, 40, 14, w=110, h=100) + label(62, 168, "pieces without text", "куски без текста", 110) + arrow(124, 92, 180, 92, "on") + label(152, 122, "the surest", "самые уверенные", 74)
    hit = 60 if good else 7
    return out + "".join(f'<rect class="slot {"hit" if (r * 37 + c * 53) % 100 < hit else ""}" x="{200 + c * 15}" y="{26 + r * 15}" width="12" height="12" rx="2"/>' for r in range(10) for c in range(10)) + tx(274, 196, "filled: right", "закрашены верные", "m")


scene(
    "R8",
    _r8(True),
    _r8(False),
    ("At least half of the surest answers are right (filled). Such a list is worth checking.", "Среди самых уверенных ответов верна хотя бы половина (закрашены). Такой список стоит проверять."),
    ("Almost all of them are false. A person would drown in the list.", "Почти все они ложные. Человек утонет в таком списке."),
)


# ---------- handwriting and wedges, the rest ----------
def _h1(good):
    """The same sign, equally large on all three: only its shape differs. What the size gives was not shown."""

    def big(x, kind, cls="", **k):
        return piece(x, 40, 84, 84, cls=cls, **k) + f'<path class="sg on" d="{wedge(x + 24, 62, 38, kind)}"/>'

    out = big(12, 2, r=3) + big(100, 2, l=3) + big(240, 0 if good else 2, "cp", l=8) + tx(98, 26, "one tablet", "одна табличка", "m") + tx(282, 26, "a copy", "копия", "m")
    if good:
        return out + tx(98, 152, "shaped alike", "начерчены одинаково") + tx(282, 152, "shaped otherwise", "начерчен иначе", width=12)
    rulers = "".join(f'<rect class="{"rk" if k % 2 else "rw"}" x="{x + k * 9}" y="140" width="9" height="6"/>' for x in (32, 120) for k in range(5))
    return out + rulers + tx(98, 170, "only the photos are alike", "похожи только снимки") + tx(282, 152, "shaped the same", "начерчен так же", width=12)


scene(
    "H1",
    _h1(True),
    _h1(False),
    ("The writing on two pieces of one tablet is shaped alike, on the copy it is shaped otherwise.", "На двух кусках одной таблички письмо начерчено одинаково, на копии иначе."),
    ("The writing on the copy is no less alike. Only the way of taking the photo gives the join away.", "На копии письмо похоже не меньше. Стык выдаёт только съёмка."),
)


def _h2(good):
    def row(y, w1, w2, l, en, ru):
        out = tx(12, y + 34, en, ru, mid=False, width=9) + piece(84, y, 88, 74, ("x",), r=3, s=w1, pad=10, seed=3)
        return out + piece(180, y, 88, 74, ("x",), l=l, s=w2, pad=10, seed=5, cls="cp" if l == 8 else "") + size(94, y + 84, w1) + size(190, y + 84, w2)

    out = row(8, 36, 38 if good else 54, 3, "a join", "стык") + row(112, 36, 54, 8, "a copy", "копия")
    return out + ok(310, 40, good) + tx(310, 70, *(("kept", "оставлен") if good else ("lost", "потерян")), "m") + ok(310, 144, False) + tx(310, 174, "thrown out", "отброшена", "m")


scene(
    "H2",
    _h2(True),
    _h2(False),
    ("On the two pieces of a join the signs are about equally wide, even if they are different signs. A ban on large differences removes copies only.", "На двух кусках стыка знаки примерно одной ширины, даже если сами знаки разные. Запрет на большую разницу убирает только копии."),
    ("On a real join too the signs of one piece can be much wider. The ban throws it out by mistake.", "И у настоящего стыка на одном куске знаки бывают намного шире. Запрет выбрасывает его по ошибке."),
)


def _h4(good):
    def row(y, mix, share, en, ru):
        out = tx(12, y + 4, en, ru, "m", mid=False)
        for k in range(4):
            x = 12 + 27 * k
            out += f'<rect class="ph" x="{x}" y="{y + 14}" width="25" height="38" rx="3"/><path class="sg" d="{wedge(x + 4, y + 18, 17, 0 if k < 2 else 2)}"/><rect class="slot {"hit" if k in mix else "cp"}" x="{x + 3}" y="{y + 42}" width="19" height="6"/>'
        out += link(122, y + 32, 146, y + 32, "") + f'<path class="acc" d="M156 {y + 16}l26 16-26 16M182 {y + 32}h16"/>' + "".join(f'<circle class="pt hit" cx="{a}" cy="{y + b}" r="4"/>' for a, b in ((156, 16), (156, 48), (182, 32)))
        return out + f'<rect class="slot" x="214" y="{y + 24}" width="130" height="16" rx="2"/><rect class="slot hit" x="214" y="{y + 24}" width="{130 * share:.0f}" height="16" rx="2"/>'

    return row(22, (0, 1), 0.85 if good else 0.6, "true labels", "верные подписи") + row(120, (0, 2), 0.45 if good else 0.6, "shuffled labels", "перепутанные подписи") + tx(279, 102, "success", "успех", "m")


scene(
    "H4",
    _h4(True),
    _h4(False),
    ("Told truly which signs come from one tablet, the network learns the hand and does better.", "Когда сети верно говорят, какие знаки с одной таблички, она выучивает руку и работает лучше."),
    ("It does just as well when the labels are shuffled. So it has not learned the hand.", "С перепутанными подписями она работает так же. Значит, руку она не выучила."),
)


def _h5(good):
    def row(y, w1, w2, l, passes):
        out = piece(10, y, 96, 62, ("oo",), r=3, s=w1, pad=14, seed=3) + piece(114, y, 110, 62, ("oo",), l=l, s=w2, pad=14, seed=3, cls="cp" if l == 8 else "")
        out += size(24, y + 72, 2 * w1 + 3) + size(128, y + 72, 2 * w2 + 3) + f'<path class="acc" stroke-dasharray="4 5" d="M256 {y}v62"/>'
        return out + arrow(230, y + 30, 314 if passes else 250, y + 30, "on" if passes else "") + ok(334 if passes else 284, y + 30, passes)

    return tx(256, 16, "sieve", "сито", "m") + row(22, 26, 26 if good else 38, 3, good) + row(120, 26, 38, 8, False)


scene(
    "H5",
    _h5(True),
    _h5(False),
    ("The same word is equally wide on both pieces of a join (above) and passes. On a copy (below) it is not.", "На двух кусках стыка (сверху) одно и то же слово одной ширины, и пара проходит. У копии (снизу) ширина другая."),
    ("On a real join the word can also change its width from line to line. The sieve stops it.", "И на настоящем стыке слово от строки к строке меняет ширину. Сито его задерживает."),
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
    ("Both halves of one plate have wedges of the same profile. Other plates have another one.", "У двух половин одной плитки клинья одного профиля. У чужих плиток профиль другой."),
    ("All plates have the same profile. It does not say which halves belong together.", "У всех плиток профиль одинаков. По нему не видно, какие половины свои."),
)


def _h7(good):
    out = piece(14, 34, 140, 112, ("oo-.oo-", "o.ooo.o", "oo.o-oo", "o-oo.oo"), l=4, t=6, b=9, s=14, step=26) + '<path class="hair" stroke-dasharray="4 4" d="M84 30v122"/>' + tx(84, 172, "ancient, worn", "древняя, потёртая", "m")
    return out + cols(196, 34, [(0.9, "hit", "clear wedges", "чёткие клинья"), (0.4 if good else 0.84, "", "rejected marks", "отбракованные отметины")], w=52, gap=34)


scene(
    "H7",
    _h7(True),
    _h7(False),
    ("The clear wedges recognise the tablet far better than the marks that the program rejected: blurred wedges, chips and ruled lines.", "Чёткие клинья узнают табличку намного лучше, чем отметины, которые программа отбраковала: нечёткие клинья, сколы и линейки."),
    ("The rejected marks do almost as well. It is the state of the surface that gives the tablet away, not the wedges.", "Отбракованные отметины узнают почти так же. Табличку выдаёт состояние поверхности, а не клинья."),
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
    ("Pieces of one tablet have one colour, a copy has another.", "Куски одной таблички одного цвета, копия другого."),
    ("The pieces of one tablet differ in colour; perhaps they lay in different soil. A copy may be closer in colour than the neighbour.", "Куски одной таблички разного цвета: возможно, они лежали в разной земле. Копия может оказаться ближе по цвету, чем сосед."),
)


def _c2(good):
    def block(x, seed, cls="", **k):
        return solid(x, 34, 74, 64, ("xxx", "xxx"), s=13, cls=cls, **k) + lens(x + 40, 140, 26, grain(x + 40, 140, seed))

    return tx(92, 22, "one tablet", "одна табличка", "m") + block(10, 7, r=3) + block(100, 7, l=3) + tx(284, 22, "a copy", "копия", "m") + block(244, 11 if good else 7, "cp", l=8) + tx(150, 200, "grain on the break", "зерно на изломе", "m")


scene(
    "C2",
    _c2(True),
    _c2(False),
    ("Inside, the clay of one tablet has the same grain. The copy has another one.", "Внутри у глины одной таблички одинаковое зерно. У копии другое."),
    ("The grain of the copy looks the same. The break tells nothing new.", "У копии зерно такое же. Излом не говорит ничего нового."),
)


def _c3(good):
    def one(x, seed, own, cls=""):
        wave = "".join(f'<path class="acc" d="M{x - 18} {128 + 9 * k}q6 -6 12 0t12 0t12 0"/>' for k in range(-1, 3)) if own and not good else ""
        return photo(x - 38, 18, 76, 74, piece(x - 26, 26, 52, 46, ("xx", "xx"), l=seed, r=3, s=13, cls=cls)) + lens(x, 134, 27, grain(x, 134, seed, cls="sg on" if good and own else "sg") + wave)

    return one(52, 7, True) + one(150, 7 if good else 8, True) + one(300, 9, False, "cp") + tx(101, 196, "two sides of one piece", "две стороны одного куска", "m") + tx(300, 196, "a stranger", "чужой", "m")


scene(
    "C3",
    _c3(True),
    _c3(False),
    ("Under the lens both sides of a piece have the same grain, and a strange piece has another.", "Под лупой у двух сторон куска одно зерно, а у чужого другое."),
    ("The grain does not help. What matches is the ripple that the camera leaves on photos taken together.", "Зерно не помогает. Совпадает рябь, которую оставляет камера на снимках, сделанных подряд."),
)


def _c4(good):
    out = piece(12, 40, 84, 100, ("xxx", "xxx", "xxx"), s=15) + tx(54, 28, "front", "лицо", "m") + lens(66, 116, 24, grain(66, 116, 7, 17)) + arrow(108, 94, 134, 94)
    for k, (seed, own) in enumerate(((7, 1), (9, 0), (12, 0)) if good else ((9, 0), (12, 0), (5, 1))):
        x = 146 + k * 72
        out += piece(x, 40, 62, 100, ("xxx",), s=11, cls="on" if own else "") + lens(x + 32, 108, 20, grain(x + 32, 108, seed, 14, "sg on" if own else "sg"))
        out += tx(x + 31, 166, *(("its own", "свой") if own else ("strange", "чужой")), "" if own else "m")
    return out + tx(250, 28, "backs, closest first", "обороты, ближний первым", "m") + tx(180, 196, "whole 3D models, not separate pieces", "целые 3D-модели, не отдельные куски", "m")


scene(
    "C4",
    _c4(True),
    _c4(False),
    ("The fine bumps between the wedges are alike on both sides, so the own back comes first.", "Мелкие бугорки между клиньями на обеих сторонах похожи, и свой оборот стоит первым."),
    ("The bumps of the own back are no closer than those of strange ones.", "Бугорки своего оборота не ближе, чем у чужих."),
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

    return pair(8, 3, (24,) * 5 if good else (16, 40, 20, 34, 24), "a join", "стык") + pair(202, 8, (18, 42, 14, 36, 22), "strangers", "чужая пара", "cp") + tx(180, 202, "gap between the signs of one line", "просвет между знаками одной строки", "m")


scene(
    "S1",
    _s1(True),
    _s1(False),
    ("Laid out by their lines, the writing on the two pieces of a join leaves an even gap. Strangers leave a ragged one.", "Если совместить строки, у стыка просвет между письмом на двух кусках ровный. У чужой пары он рваный."),
    ("The gap of a join is as ragged as that of strangers, so it does not tell them apart.", "У стыка просвет такой же рваный, как у чужой пары, и отличить их по нему нельзя."),
)


def _s2(good):
    out = solid(62, 66, 60, 66, ("xx", "xx"), r=3, s=14)
    for x, y in ((78, 12), (78, 166), (10, 76), (146, 76), (10, 14), (146, 14)):
        out += f'<rect class="ph" x="{x}" y="{y}" width="34" height="32" rx="2"/>' + piece(x + 7, y + 7, 20, 18, l=x, r=y)
    out += tx(34, 156, "six views of a scan", "шесть видов скана", "m", width=9, step=15) + arrow(188, 98, 218, 98) + _edge(268, 40, 3, 110, 14, "zero")
    out += _edge(272, 40, 3, 110, 13) if good else '<path class="acc" d="M268 40Q288 95 268 150"/>'
    return out + tx(274, 28, "the break", "излом", "m") + tx(274, 176, "dark: the scan", "тёмная: скан", "m") + tx(274, 194, "colour: six views", "цветная: шесть видов", "m")


scene(
    "S2",
    _s2(True),
    _s2(False),
    ("The computer draws six views of a scan and builds the shape back from them. It follows the break closely.", "Компьютер рисует по скану шесть видов и собирает форму обратно. Она близко повторяет излом."),
    ("The shape built back smooths the pits away. It misses the break by more than a fit allows.", "Собранная форма сглаживает ямки. Она промахивается мимо излома больше, чем позволяет подгонка."),
)


def _s3(good):
    def two(x, own, en, ru):
        def half(X, s, left):
            pts = [(X + o, 44 + k) for k, o in crack(s, 100, 8, 10)] if good else [(X, 44), (X, 144)]
            far, line = X - 50 if left else X + 50, "L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
            return f'<path class="cl{"" if own or left else " cp"}" d="M{far} 44L{line}L{far} 144Z"/><path class="acc" d="M{line}"/>'

        return half(x + 52, 3, True) + half(x + 64, 3 if own else 8, False) + tx(x + 58, 168, en, ru)

    return tx(180, 24, *(("an exact scan", "точный скан") if good else ("a rough scan", "грубый скан")), "m") + two(28, True, "own half", "своя половина") + two(216, False, "a strange half", "чужая половина") + tx(180, 200, "breaks made in the computer", "изломы сделаны в компьютере", "m")


scene(
    "S3",
    _s3(True),
    _s3(False),
    ("If the scan is exact enough, the bumps of one half go into the pits of its own half only.", "Если скан достаточно точен, бугорки одной половины входят в ямки только своей."),
    ("If the scan is rough, everything is smooth, and a strange half fits just as well.", "Если скан груб, всё сглажено, и чужая половина подходит не хуже."),
)


def _s4(good):
    def two(x, gap, own, en, ru):
        fill = f'<rect class="hit" opacity=".5" x="{x + 64}" y="52" width="{gap}" height="70"/>' if gap else ""
        return solid(x, 48, 62, 76, r=3, d=10) + fill + solid(x + 64 + gap, 48, 62, 76, l=3 if own else 8, d=10, cls="" if own else "cp") + tx(x + 68, 164, en, ru)

    return two(14, 0 if good else 16, True, "a join", "стык") + two(200, 16, False, "a copy", "копия") + tx(180, 196, "rough models made from photos", "грубые модели по фото", "m")


scene(
    "S4",
    _s4(True),
    _s4(False),
    ("Pushed together on the screen, the models of a join close up. A copy leaves a gap (in colour).", "На экране модели стыка сходятся без просвета. У копии просвет остаётся (цветной)."),
    ("The models are too rough: both pairs leave the same gap.", "Модели слишком грубы: просвет одинаков у обеих пар."),
)


def _s5(good):
    out = '<path class="cl" d="M20 44h112L76 150z"/><path class="hair" d="M76 72L20 44M76 72l56 -28M76 72V150"/>'
    out += "".join(f'<path class="acc" d="M{26 + 6 * k} {54 + 12 * k}L74 {82 + 9 * k}"/>' for k in range(6))
    out += tx(46, 32, "left face", "левая грань", "m") + tx(76, 178, "a wedge, close up", "клин крупно", "m")
    for x, s, en, ru in ((182, (4, 10, 13, 24, 30), "front", "лицо"), (240, (4, 10, 13, 24, 30) if good else (6, 15, 19, 33, 38), "back", "оборот"), (304, (7, 17, 20, 28, 40), "stranger", "чужая")):
        out += f'<rect class="cl" x="{x - 2}" y="54" width="52" height="46"/>' + "".join(f'<path class="acc" d="M{x} {54 + k}h48"/>' for k in s) + tx(x + 24, 122, en, ru, "m")
    return out


scene(
    "S5",
    _s5(True),
    _s5(False),
    ("Where the reed leaves its fibres, on the left face, the grooves on the front and the back of one tablet are alike.", "На левой грани, где ждут следы волокон тростника, бороздки на лице и обороте одной таблички одинаковы."),
    ("The left face finds the other side of its tablet no better than the right face, where no fibres are expected.", "По левой грани другая сторона таблички находится не лучше, чем по правой, где волокон не ждут."),
)


def _s6(good):
    out = photo(14, 60, 78, 92, piece(24, 68, 58, 58, ("xxx", "xxx", "xxx"), s=11, seed=6)) + tx(53, 176, "one photo", "один снимок", "m")
    for y, name, rows in ((24, ("network A", "сеть А"), ("xxx", "xxx", "xxx")), (118, ("network B", "сеть Б"), ("-x.", ".-x", "x.-") if good else ("xxx", "xxx", "xxx"))):
        out += arrow(98, 106, 136, y + 34) + solid(146, y, 58, 58, rows, s=11, seed=6) + tx(180, y + 86, *name, "m")
        out += ok(232, y + 30, rows[0] == "xxx")
    return out + solid(270, 72, 58, 58, ("xxx", "xxx", "xxx"), s=11, seed=6) + tx(304, 158, "3D scan", "3D-скан", "m")


scene(
    "S6",
    _s6(True),
    _s6(False),
    ("One network gives back the signs of the scan, the others lose some or put in wrong ones.", "Одна сеть возвращает знаки со скана, другие часть теряют или ставят неверные."),
    ("Several networks do it equally well, and the choice does not matter.", "Несколько сетей справляются одинаково, и выбор не важен."),
)


def _s7(good):
    """Two spots of a dig, each with four tablets: alike within a spot, or mixed."""
    big, small = (52, 42), (30, 24)
    left, right = ([big] * 4, [small] * 4) if good else ([big, small, small, big], [small, big, big, small])
    out = ""
    for x, sizes, en, ru in ((8, left, "one spot", "одно место"), (188, right, "another spot", "другое место")):
        out += f'<ellipse class="hair" fill="none" cx="{x + 82}" cy="104" rx="82" ry="82"/>' + tx(x + 82, 204, en, ru, "m")
        for k, (w, h) in enumerate(sizes):
            cx, cy = x + 48 + 66 * (k % 2), 74 + 58 * (k // 2)
            out += solid(cx - w / 2, cy - h / 2, w, h, ("xxx", "xxx") if w > 40 else ("xx",), d=7 if w > 40 else 4, s=9 if w > 40 else 7, pad=8 if w > 40 else 7)
    return out


scene(
    "S7",
    _s7(True),
    _s7(False),
    ("Each spot has tablets of its own size and thickness. A stray tablet could be brought back to its set.", "В каждом месте таблички своего размера и своей толщины. Отбившуюся можно вернуть в её комплект."),
    ("Each spot holds large and small, thick and thin. The look says nothing about the spot.", "В каждом месте вперемешку большие и малые, толстые и тонкие. Вид ничего не говорит о месте."),
)


def _s8(good):
    """A tablet in four pieces; from one of them the outline of the whole is guessed (broken line). Below, the piece from the side: it thins towards its old edges."""
    x, y, w, h = 14, 30, 58, 58
    out = tx(x + 60, 18, "the tablet, in pieces", "табличка в кусках", "m")
    out += piece(x, y, w, h, ("xxx", "xxx"), r=3, b=5) + piece(x + w + 5, y, w, h, ("xxx", "xxx"), l=3, b=6, seed=2, cls="cp")
    out += piece(x, y + h + 5, w, h, ("xxx", "xxx"), r=4, t=5, seed=3, cls="cp") + piece(x + w + 5, y + h + 5, w, h, ("xxx", "xxx"), l=4, t=6, seed=4, cls="cp")
    out += arrow(144, 88, 176, 88)
    X, Y, W2, H2 = (196, 30, 121, 121) if good else (178, 26, 176, 98)
    out += tx(266, 18, "the guessed whole", "угаданное целое", "m")
    out += piece(196, 30, w, h, ("xxx", "xxx"), r=3, b=5)
    out += f'<rect class="hair" fill="none" stroke-dasharray="6 5" x="{X}" y="{Y}" width="{W2}" height="{H2}" rx="7"/>'
    out += '<path class="cl" d="M14 184q4 -13 26 -15l32 -2l-4 8l5 9l-4 8l3 7l-32 -2q-22 -2 -26 -13z"/>' + tx(84, 178, "the piece from the side:", "кусок сбоку:", "m", mid=False)
    return out + tx(84, 195, "thinner towards its old edge", "к старому краю он тоньше", "m", mid=False)


scene(
    "S8",
    _s8(True),
    _s8(False),
    ("One piece is enough: the guessed outline (broken line) has the right size, and the piece sits in its own corner.", "Хватает одного куска: угаданный контур (пунктир) верного размера, и кусок стоит в своём углу."),
    ("The guessed outline has the wrong size and the wrong shape, and the piece is not in its corner.", "Угаданный контур не того размера и не той формы, и кусок стоит не в своём углу."),
)


# ---------- copies, the rest ----------
def _k1(good):
    out = piece(14, 58, 80, 84, ("xxxx", "xxxx", "xxxx"), r=5, s=12) + label(54, 164, "we look for its neighbour", "ищем её соседа", 110) + arrow(104, 100, 142, 100)
    words = {1: ("join", "стык"), 2: ("copy", "копия"), 0: ("other", "другой")}
    for k, c in enumerate((1, 0, 2, 0, 0) if good else (2, 0, 1, 0, 0)):
        y = 16 + k * 37
        out += f'<rect class="ph" x="160" y="{y}" width="180" height="32" rx="4"/>' + piece(170, y + 4, 40, 24, ("xx",) if c else (), l=5 if c == 1 else 9, cls={1: "on", 2: "cp", 0: ""}[c], s=10, pad=7) + tx(224, y + 21, *words[c], "" if c else "m", mid=False)
    return out


scene(
    "K1",
    _k1(True),
    _k1(False),
    ("In the list of answers the join stands above the copy.", "В списке ответов стык стоит выше копии."),
    ("The copy stands above the join at least as often: the search does not tell them apart.", "Копия стоит выше стыка не реже: поиск их не различает."),
)


def _k3(good):
    l, r = (("xxxo", "xxxo", "xxxo"), ("oxxx", "oxxx", "oxxx")) if good else (("xx..", "xxx.", "xx.."), ("..xx", ".xxx", "..xx"))
    out = piece(56, 36, 92, 104, l, r=3, s=14) + piece(186, 36, 92, 104, r, l=3, s=14) + "".join(link(136, 53 + 29 * k, 194, 53 + 29 * k) for k in range(3) if good)
    return out + ok(167, 172, good) + tx(167, 202, *(("the rule passes", "правило пропускает") if good else ("the rule rejects a real join", "правило отвергает настоящий стык")))


scene(
    "K3",
    _k3(True),
    _k3(False),
    ("A line breaks off on one piece and goes on at the other. The program sees it and keeps the join.", "Строка обрывается на одном куске и продолжается на другом. Программа это видит и оставляет стык."),
    ("The signs at the break are worn away. There is nothing to continue, and a real join is thrown out.", "Знаки у излома стёрты. Продолжать нечего, и настоящий стык выброшен."),
)


def _balance(x, tilt, en, ru, mark):
    return f'<path class="ar" d="M{x} 92v66M{x - 22} 158h44M{x - 58} {92 + tilt}L{x + 58} {92 - tilt}"/>' + mini(x - 72, 66 + tilt, 3, "on") + mini(x + 46, 66 - tilt, 8, "cp") + mark + tx(x, 188, en, ru)


def _k4(good):
    out = _balance(92, 22 if good else 6, "our tools", "наши средства", icon("text", 52, 14, 22) + icon("measure", 81, 14, 22) + icon("photo", 110, 14, 22))
    return out + _balance(268, 6, "difference in size", "разница в размере", icon("measure", 256, 14, 24))


scene(
    "K4",
    _k4(True),
    _k4(False),
    ("All our tools together lean to the real join (filled) much more clearly than the mere difference in size of the two pieces does.", "Все наши средства вместе склоняются к настоящему стыку (закрашен) куда увереннее, чем простая разница в размере двух кусков."),
    ("Our tools do no better than a ruler that only compares the sizes of the two pieces.", "Наши средства не лучше линейки, которая просто сравнивает размеры двух кусков."),
)


def _k5(good):
    words = (("text", "текст"), ("writing", "почерк"), ("clay", "глина"), ("shape", "форма"))
    out = "".join(icon(k, 92 + 62 * j, 12, 26) + tx(105 + 62 * j, 54, *words[j], "m") for j, k in enumerate(("text", "measure", "pieces", "scan3d")))
    for r in range(4):
        y, real = 68 + r * 34, r < 2
        out += mini(12, y, 3) + mini(38, y, 7 if real else 12, "" if real else "cp")
        out += "".join(ok(105 + 62 * j, y + 12, real if good or j == 0 else (r + j) % 2 == 0, 9) for j in range(4))
    return out + tx(334, 100, "join", "стык", "m") + tx(334, 168, "copy", "копия", "m")


scene(
    "K5",
    _k5(True),
    _k5(False),
    ("The writing alone already speaks for most of the joins and for none of the copies.", "Уже один почерк говорит за большинство стыков и ни за одну копию."),
    ("The writing speaks for joins and for copies alike and does not tell them apart.", "Почерк говорит то за стык, то за копию и не различает их."),
)


def _k6(good):
    out = "".join(f'<rect class="slot {"hit" if k == 4 else "cp" if k == 3 else ""}" x="{20 + 32 * k}" y="22" width="29" height="15" rx="2"/>' for k in range(10)) + tx(180, 14, "one composition, ten parts", "одно сочинение, десять частей", "m")
    out += piece(14, 78, 74, 70, ("xxx", "xxx"), r=5, s=15) + tx(51, 172, "our piece", "наш кусок", "m") + arrow(96, 112, 122, 112)
    words = {1: ("same tablet", "та же табличка"), 2: ("a copy of this part", "копия этой части"), 0: ("another part", "другая часть")}
    for k, c in enumerate((1, 0, 0, 2, 0) if good else (0, 2, 0, 1, 0)):
        y = 50 + k * 31
        out += piece(138, y, 40, 25, ("xx",), l=5 if c == 1 else 9, cls={1: "on", 2: "cp", 0: ""}[c], s=10, pad=7) + tx(190, y + 18, *words[c], "" if c == 1 else "m", mid=False)
    return out


scene(
    "K6",
    _k6(True),
    _k6(False),
    ("The piece of the same tablet stands above a rival from another tablet at least 80 times out of 100.", "Кусок той же таблички стоит выше соперника с другой таблички не меньше 80 раз из 100."),
    ("It often stands below pieces that hold other parts of the same work.", "Он часто оказывается ниже кусков с другими частями того же сочинения."),
)


# ---------- checked pairs ----------
def _p1(good):
    out = photo(10, 30, 160, 120, piece(22, 42, 66, 70, ("xxx",), r=3, s=12) + piece(88, 42, 66, 70, ("xxx",), l=3, s=12, cls="on") + tx(54, 98, "No. 111", "№ 111") + tx(122, 98, "No. 222", "№ 222"))
    out += arrow(178, 90, 206, 90) + tx(90, 174, "invented numbers", "номера вымышлены", "m")
    if good:
        return out + book(218, 20, "CDLI", "CDLI", ("no such link", "связи нет")) + book(262, 106, "eBL", "eBL", ("no such link", "связи нет"))
    return out + book(218, 20, "CDLI", "CDLI", ("111 + 222 is there", "111 + 222 уже есть")) + lens(292, 140, 34, tx(292, 146, "227")) + tx(292, 204, "or misread", "или ошибка чтения", "m")


scene(
    "P1",
    _p1(True),
    _p1(False),
    ("The number on the second piece is right, and no catalogue links the two: a join that was never written down.", "Номер на втором куске прочитан верно, и ни в одном каталоге этой связи нет: стык забыли записать."),
    ("The catalogue already links the two numbers, or a digit was misread.", "Каталог уже связывает эти номера, или цифра прочитана неверно."),
)


def _p2(good):
    out = piece(12, 50, 56, 64, ("xx", "xx"), r=3, s=14) + piece(82, 50, 56, 64, ("xx", "xx"), l=3, s=14) + tx(75, 38, "“possibly a join”", "«возможно, стык»") + tx(75, 138, "remark", "пометка", "m") + arrow(150, 82, 200, 82, "on") + tx(175, 70, "today", "сегодня", "m")
    if good:
        return out + join(220, 50, 56, 64, 0, ("xx", "xx"), s=14) + tx(276, 138, "joined today", "сегодня соединены", "m") + ok(276, 168)
    return out + piece(212, 50, 56, 64, ("xx", "xx"), r=3, s=14) + piece(292, 50, 56, 64, ("xx", "xx"), l=8, s=14, cls="cp") + tx(280, 138, "still apart", "по-прежнему порознь", "m") + ok(280, 168, False)


scene(
    "P2",
    _p2(True),
    _p2(False),
    ("Pairs with the remark “possibly” are joined today more often than those with “certainly not”.", "Пары с пометкой «возможно» сегодня соединены чаще, чем пары с пометкой «точно нет»."),
    ("The remark tells nothing: today both kinds are joined equally often.", "Пометка ничего не говорит: сегодня и те и другие соединены одинаково часто."),
)


def _p3(good):
    if good:
        return join(92, 34, 84, 116, 4, ("xxxx", "xxxx", "xxxx", "xxxx"), s=13) + ok(180, 176) + tx(180, 206, "text and clay agree", "и текст, и глина сходятся")

    def cell(x, y, art, en, ru):
        return art + tx(x + 72, y + 84, en, ru, "m") + ok(x + 146, y + 24, False, 9)

    a = piece(16, 12, 50, 54, ("oo", "xx"), r=3, s=12) + piece(82, 12, 50, 54, ("oo", "xx"), l=8, s=12, cls="cp")
    b = piece(200, 12, 66, 54, ("xx", "xx"), r=3, s=12) + piece(244, 20, 66, 44, ("xx",), l=3, s=12, cls="cp")
    c = piece(16, 112, 56, 54, ("xx",), s=12) + tx(44, 158, "4") + piece(84, 112, 50, 54, ("xx",), l=8, s=12, cls="cp") + tx(109, 158, "5")
    d = piece(236, 104, 26, 66, ("x", "x", "x", "x"), s=10, pad=7) + '<path class="ar" d="M280 104v66M275 104h10M275 170h10"/>'
    return cell(4, 0, a, "same line twice", "одна строка дважды") + cell(186, 0, b, "bodies collide", "тела сталкиваются") + cell(4, 104, c, "columns clash", "колонки не те") + cell(186, 104, d, "far too tall", "слишком высокая")


scene(
    "P3",
    _p3(True),
    _p3(False),
    ("The pieces close up into one tablet: breaks, columns and body all agree.", "Куски складываются в одну табличку: сходятся изломы, колонки и тело."),
    ("Each pair looked like a join, and each had its own contradiction.", "Каждая пара была похожа на стык, и у каждой нашлось своё противоречие."),
)


def _p4(good):
    out = ""
    for k in range(21):
        x, y = 10 + (k % 7) * 30, 34 + (k // 7) * 46
        out += f'<rect class="ph" x="{x}" y="{y}" width="26" height="38" rx="3"/>' + piece(x + 4, y + 5, 8, 14, r=k) + piece(x + 14, y + 5, 8, 14, l=k + 3)
        out += (ok(x + 13, y + 29, True, 7) if k == 9 else f'<text class="m" x="{x + 13}" y="{y + 34}" text-anchor="middle">?</text>') if good else f'<path class="bad" d="M{x + 7} {y + 24}l12 10m0 -10l-12 10"/>'
    for k, (ic, en, ru) in enumerate((("judge", "a specialist", "специалист"), ("scan3d", "or a 3D scan", "или 3D-скан"))):
        out += icon(ic, 288, 32 + 76 * k, 26) + tx(302, 76 + 76 * k, en, ru)
    return out + arrow(226, 100, 252, 100) + tx(130, 196, "the pairs are not shown on purpose", "пары не показаны намеренно", "m")


scene(
    "P4",
    _p4(True),
    _p4(False),
    ("A specialist or a 3D scan confirms at least one of the candidates.", "Хотя бы одного кандидата подтверждает специалист или 3D-скан."),
    ("Checked one by one, all of them are rejected or turn out to be recorded already.", "Все кандидаты отвергнуты или уже где-то записаны."),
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
    ("The runs of signs fall on lines that follow each other in one text. That names the text and the line.", "Цепочки знаков ложатся на строки, идущие в одном тексте подряд. Так узнаются и текст, и строка."),
    ("The runs are scattered. Text A is no better than text B, and the choice is a guess.", "Цепочки разбросаны. Текст А ничем не лучше текста Б, и выбор случаен."),
)


def _g1(good):
    out = piece(14, 30, 210, 62, ("oo???oo",), b=5, s=22, pad=20, seed=3) + tx(119, 20, "a gap", "пробел", "m") + piece(14, 126, 210, 62, ("ooxxxoo",), t=6, s=22, pad=20, cls="q", seed=3) + tx(119, 206, "a copy with the same line", "копия с той же строкой", "m")
    out += arrow(119, 122, 119, 84, "on") + tx(292, 56, "“I am sure”", "«уверена»") + ok(292, 84, good, 14)
    return out + tx(292, 124, *(("these signs were hidden", "спрятаны были эти знаки") if good else ("the tablet had other signs", "на табличке были другие знаки")), "m", width=14)


scene(
    "G1",
    _g1(True),
    _g1(False),
    ("The line survives on a copy. Its signs go into the gap, and they are the ones that we had hidden.", "Строка уцелела на копии. Её знаки встают в пробел, и это те самые, которые мы спрятали."),
    ("The copy has another wording. The program is sure and yet wrong.", "В копии другая форма слова. Программа уверена и всё же ошибается."),
)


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
