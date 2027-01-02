from draw import arrow, ok, piece, tx


def row(y, rows, right):
    """A worn piece, the series whose tablets look like it, and the name the program says it is sure of."""
    out = piece(14, y, 74, 66, rows, l=2, r=5, t=7, b=4, s=12, seed=4)
    for k, on in enumerate((True, not right)):  # two series; the same lines stand in both, or only in one
        x = 138 + 66 * k
        out += piece(x + 6, y - 5, 46, 62, cls="dk") + piece(x, y, 46, 62, ("oo", "oo", "xo") if on else ("xx", "xx", "xx"), s=10, pad=9, seed=4 if on else 9)
    out += arrow(96, y + 32, 126, y + 32) + arrow(262, y + 32, 288, y + 32)
    return out


def draw(right):
    out = tx(51, 24, "Piece", "Обломок") + tx(164, 24, "Series A", "Серия А") + tx(230, 24, "Series B", "Серия Б")
    out += row(62, ("oo", "xoo", "ox"), right)
    out += f'<rect class="acc" x="294" y="78" width="58" height="32" rx="5"/>' + tx(323, 99, "A", "А")
    out += tx(323, 66, "“Sure”", "«Уверена»", "m")
    return out + ok(323, 136, right, 13) + (tx(180, 186, "The signs fit one series", "Знаки подходят к одной серии") if right else tx(180, 186, "Alike lines in two series", "Похожие строки в двух сериях"))


yes, no = draw(True), draw(False)
say_yes = ("Surviving signs match tablets of one series only. The program is sure, and the name is right.", "Уцелевшие знаки совпали с табличками только одной серии. Программа уверена, и имя верное.")
say_no = ("The piece belongs to series B, but the same kind of lines stands in A. The program is sure of the wrong name.", "Обломок из серии Б, но похожие строки есть и в А. Программа уверенно называет не ту серию.")
