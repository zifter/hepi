from draw import arrow, ok, piece, tx


def draw(right):
    """The same fifty pieces. Only the top choice counts."""
    out = tx(108, 24, "50 pieces", "50 обломков")
    for k in range(50):
        x, y = 16 + 19 * (k % 10), 53 + 23 * (k // 10)
        out += piece(x, y, 14, 18, cls="dk" if k == 24 else "")
        if k == 24:
            out += f'<rect class="acc" x="{x-1}" y="{y-1}" width="16" height="20" rx="2"/>'
    out += arrow(210, 108, 239, 108) + tx(294, 24, "First choice", "Первый выбор")
    out += piece(253, 65, 81, 86, ("ooo", "ooo", "ooo") if right else (), l=4, cls="dk" if right else "cp", s=15, pad=13)
    return out + ok(296, 179, right, 14)


yes, no = draw(True), draw(False)
say_yes = ("The piece in the frame belongs to this tablet and came first.", "В этом примере первым выбрали нужный обломок в рамке.")
say_no = ("The right piece is on the list, but a different piece came first.", "Нужный кусок есть в списке, но первым выбрали другой.")
