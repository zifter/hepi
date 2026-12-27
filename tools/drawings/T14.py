from draw import arrow, piece, ranks, tx
from scenes import label, mini


def draw(model, program):
    """A query, its candidates, and where the right one stands in two lists."""
    grid = "".join(mini(100 + c * 30, 20 + r * 29, c * 7 + r, "on" if (r, c) == (3, 2) else "") for r in range(5) for c in range(4))
    out = piece(10, 60, 66, 74, ("xxx", "oxx", "xxo"), b=4) + label(43, 156, "a Hittite piece", "хеттский кусок", 80) + arrow(80, 97, 96, 97) + grid
    out += tx(158, 184, "50 that a program found", "50 найдены программой", "m") + ranks(242, 40, model, w=38) + ranks(304, 40, program, w=38)
    return out + tx(259, 14, "language model", "языковая модель", "m", width=8, step=15) + tx(323, 29, "program", "программа", "m")


yes, no = draw(1, 3), draw(2, 2)
say_yes = ("The model reads all the texts and sees where each piece belongs. It puts the piece of the same tablet first; the program puts it lower.", "Модель прочитывает все тексты и видит, где чьё место. Кусок той же таблички она ставит первым, программа ставит его ниже.")
say_no = ("Both put it in the same place. Reading adds nothing to counting signs.", "Оба ставят его на одно место. Чтение ничего не добавляет к подсчёту знаков.")
