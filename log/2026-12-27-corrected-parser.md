# The parser gave some signs to the neighbouring reading

- **Date:** 2026-12-27
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** all
- **Result against comparison:** I1, gain on 249 CDLI tablets of the tuning half: 0.096 with the corrected parser, 0.112 with the old one, difference −0.016 [−0.036; 0.000]. K2, on 210 joins and 69 copies: 0.8743 against 0.8756, difference −0.0013 [−0.0030; −0.0002]
- **Verdict:** none; no verdict and no published number changed
- **Next step:** count T13 and K6 again with the corrected parser

The snapshot lists the signs of a line, but not which sign belongs to which reading. Our parser shared them out by a dictionary in which any split that had been seen once was as good as the usual one. So in `a[s-niq]` the first sign of `niq` could slip to `as`. Next to a bracket this also changes what counts as surviving: a sign that is lost was taken for a surviving one, or the other way round.

[src/parse.py](../src/parse.py) now shares the signs out by how likely each split is. It also corrects smaller errors:

- a lone `&` between columns was read as a sign;
- in `ša!(TA)` the reading and the sign in the bracket ran together; in CDLI, which gives no signs, the sign on the clay now counts, `TA`;
- in `°lu\li°` the erased `lu` and the `li` written over it were one reading;
- in `E₂!(KID#)` the damage mark now stays with the reading.

**Which parser made which number.** All published numbers were counted with the old parser. It stays as [src/parse_old.py](../src/parse_old.py). `python verify.py <ID> --full` and `--add` use it for every card that does not say `"parser": "new"` in `full`, and a full run says which one it used. By hand, set `JOINS_PARSER=old` for all steps. New work should use `src/parse.py`, the default. A text read by one parser is refused by steps that run with the other. The steps of T3 to T7, T13, K1, K2, K3, K6, I1 and G1 include the parser.

**What was compared.** Only I1 and K2 are reported here. For I1 the program was not trained again, only the reading of the text changed, and the half that gave the published number was not used. A shift is not proven, but the interval ends at zero, so a small one is possible. In K2 there is a shift, but a very small one. T13 and K6 were not counted again. This entry says nothing about the others.
