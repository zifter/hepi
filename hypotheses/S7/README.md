# S7. Are tablets from one spot of a dig alike in size?

**It holds by its rule, but the link is weak, its cause is not known, and the look is not enough to name the place.**

- **Compared:** 4,352 measured tablets of Uruk with a field number, from the CDLI catalogue. A tablet of the same lot (one main field number) against tablets from other places of the dig, inside one period, genre, museum and group of publication. Score: how often the one from the same lot is closer. 0.5 is a coin toss. Halves by place: 1,615 tablets, 121 lots and 103 places for tuning, 1,670 tablets, 160 lots and 124 places held out.
- **Result (held-out):** thickness, width and height together 0.576 [0.543; 0.610]. Thickness alone, among pieces of similar area, 0.543 [0.510; 0.576].
- **Control, pieces of one tablet:** only lots of 10 or more, where such pairs are rare: 0.582 [0.549; 0.615], thickness 0.547 [0.516; 0.578]. That is 995 tablets, 35 lots and only 23 places.
- **Tuning half:** 0.602 [0.566; 0.636], thickness 0.529 [0.496; 0.563]; lots of 10 or more 0.562 [0.537; 0.588] and 0.521 [0.486; 0.561]. Thickness would not have passed the rule here, neither overall nor in large lots.
- **Use:** a weak hint. Listed by the number of finds, the right place came first for 424 of 1,314 tablets, by the look alone for 307 of 1,314, by both for 533 of 1,314. With shuffled sizes "both" gave between 371 and 406 in six runs of the code reviewer (not in the published code). These tablets come from 44 places, and the lists were short, usually 10 places.
- **Another site:** 648 tablets from 40 rooms at Nuzi: 0.534 [0.482; 0.588], thickness 0.479 [0.431; 0.526]. No link was shown; the test was too small to see a weak one, and a room is not a field lot.
- **Counted after the result was known:**
  - Without pairs whose museum numbers are at most 3 apart: 0.539 [0.499; 0.579], on the 82 places that are left. The same tablets with all their pairs: 0.551 [0.513; 0.588]. Some museum numbers are field numbers, so part of these neighbours may have been neighbours in the ground.
  - Tablets with such neighbouring numbers, but from different places: 0.547 [0.518; 0.576]. They are alike too, and nobody knows why. **This rival is not ruled out.**
  - With ten other ways to split the places, the whole rule came out in 8 of 20 halves. Three sizes alone gave at least 0.55 in all of them. The halves overlap, so these are not 20 separate tests.
  - A stricter count, asked for by the code reviewer: museum numbers that differ only by a letter are no pair (in 161 of the 419 pairs dropped this way the museum number is a field number, so these were separate finds), and the limits on the strangers hold after the choice by area too. Three sizes 0.579 [0.546; 0.612], thickness 0.537 [0.506; 0.568]; in lots of 10 or more 0.583 [0.550; 0.614] and 0.546 [0.517; 0.577]. The rule is still met, thickness only just, on 121 places for three sizes and 120 for thickness. On the tuning half thickness does not pass in this count either: 0.526, lower end 0.494.
- **Verdict: holds.**
- **Weak point:** most records are broken pieces, so width and height often describe the break. 617 of the 1,670 held-out tablets are unpublished and were compared as one group. The catalogue says neither who measured nor whether the surface is lost. Most of these tablets were ancient rubbish in a fill, not an archive.
- **Departure from our order:** no code reviewer read the code between the two halves. The critic had read it before the count, a verifier recounted everything afterwards with their own code, and a code reviewer read the published version last. That does not replace the missing step.
- **For later tests:** allow for neighbouring museum numbers wherever the claim is "alike because found together".
- **Code:** [same_lot.py](../../src/same_lot.py). Rule and reviews: [plan](../../plans/same-place.md).
