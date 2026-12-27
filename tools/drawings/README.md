# Drawings of the newer hypotheses

One file for each hypothesis, `<ID>.py`. The first 52 are together in [scenes.py](../scenes.py), which also loads this folder.

```python
from draw import arrow, ok, piece
from scenes import apart, join

yes = join(110, 60) + ok(180, 176)
no = apart(100, 60) + ok(180, 176, False)
say_yes = ("What we see if it is true.", "Что видно, если это верно.")
say_no = ("What we see if it is not.", "Что видно, если это неверно.")
```

A drawing is 360 x 210. It is schematic: no data, no real piece.
