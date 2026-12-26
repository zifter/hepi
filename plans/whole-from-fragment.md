# The whole tablet from one piece

Status: done

This plan was written before the count in private notes. A critic read the first draft; then it was corrected and frozen. From outside that cannot be checked. Here it is in English, shortened, in the form of this repository.

## Rule, written before counting

- **Card:** `hypotheses/S8/card.json`
- **Hypothesis:** on exact 3D scans, thickness, size of the piece, old edges and volume together give a smaller error of the tablet's size and of the piece's place than thickness and size of the piece alone, by at least 10%; and the volume alone takes at least 10% off what is left once the old edges are known. **H0:** the volume adds nothing to the edges.
- **Track:** joins.
- **Question:** can one piece tell how large its tablet was, and where on it the piece sat?
- **Closest earlier test:** S2 to S4 ask whether two breaks fit. This one looks at the body of a single piece.
- **Data:** open 3D scans, part C of HeiCuBeDa, the 14 archives of 20 that we have: 1,057 scans in the parts we may open, 602 candidates by outline and side views, 445 judged nearly whole. One scan for each tablet. The agent chose them by eye before any count. A nearly whole tablet: a closed outline, no break across the body, small chips allowed.
- **The numbers that decide:** by what share the average error falls. Size: the mean of the errors of the logarithms of width and height. Place: the distance from the true middle of the piece, in widths and heights of the tablet.
- **What differs:** only the clues given to the program. R0: nothing. R1: thickness and size of the piece. R2: also the old edges. F: also the volume.
- **Sizes:** tuning 269 tablets, held out 176, 12 pieces for each tablet. The split is by tablets and older than this idea. The held-out scans had served other tests (S5, spread of the thickness), but nobody had counted size or place on them. The agent saw their pictures when it chose the whole tablets, without a mark which half they belong to.
- **Success if:** F against R1: the lower end of the interval is at least 10% for size and for place. F against R2: the number is at least 10% and the lower end is above 0, for size and for place.
- **Failure if:** the upper end of any of the four is below 10%. Anything else is not proven.
- **Who counts:** the wished area of a piece is 3 to 40 cm² and at most 60% of the tablet; the real one can differ (held out: 1.8 to 46.2 cm², 59 of 2,112 pieces above 60%). At least 150 mm² on each face. Twelve random cuts for each tablet, fixed by the name of the scan. Intervals by whole tablets.
- **What this test can detect:** worked out on the tuning tablets, for the two conditions on the volume together. True gain 5%: failure in 0.99 of the cases. 10%: success in 0.38. 15%: success almost always.
- **Controls:** shuffled answers; tablets of similar size or of one period kept apart. Without tablets over 100 mm. No threshold was set for them.
- **Wrong edges:** the same count with each side named wrongly in 10% of the cases. It does not decide.
- **Added errors:** the same rule is applied to scans with errors like those of models made from photos, mild and strict. It decides whether the tool can be used there, not whether the idea holds.
- **Leaks:** a straight computer cut or the share of the tablet gives the size away: the breaks are uneven, the pieces are chosen by area. The direction of the scan: every piece is turned at random, and the program is not told which side is the front.
- **Variants:** three models by two ways to state the answer, and one more for F. The best on the tuning tablets is frozen for each set of clues.

## Changes to the rule

After the critic and before the count: the smallest useful gain of the volume rose from 5% to 10%; the strict errors, the ridge model, the seventh variant for F and the row with wrong edges were added; the size is predicted as a ratio to the piece, not in millimetres; the test with two pieces got the old edges as a rival and strangers with as many old edges; the power was worked out again on the tuning tablets. The old edges as a rival (R2) and pieces chosen by area were in the first draft. None after the count.

## Counted and not published here

Rows with mild errors fixed at 0.3 and at 0.6 mm, strict errors with the curve fully replaced, and a learning curve on the tuning tablets. The control with mixed-up answers is a repeat with another random order; the private one gave about 0 for both.

## Done after the result was known

The other model in `data.csv` ("exact, other model"), and this English version of the code. It gives the same errors for every tablet to four decimals.

## Reviewers

A critic, a code reviewer and a verifier worked on the private version. Who has read the published version: `reviewers` in the card.

- **Critic**, before the count: ten objections to the first draft, go after fixes. The main ones: with a limit of 5% the claim about the volume could hardly be refuted, and the errors of photo models were too mild. The critic did not read the corrected plan before the count.
- **Code reviewer**, before the held-out tablets were counted: go. The height of the rim is taken as the middle of the tablet; it hardly matters.
- **Verifier**, after the count: all numbers met with their own code. On their own cuts the volume took 14.6% [12.5; 16.7] off the size with the same model, and 5.9% with extra trees. On our pieces their extra trees took 7.7% [5.9; 9.5] off, which the rule calls fails; both were counted after the result.

## Result

- See [S8](../HYPOTHESES.md#s8). Verdict by the rule: holds, on exact scans and pieces cut by a computer.
- To repeat from the saved tables: `python verify.py S8`. From the scans (169 GB): `python src/whole_size.py surfaces FOLDER`, then `python src/whole_size.py count`, about 5 minutes.

## Sources used

Mara, Hubert, 2019, "HeiCuBeDa Hilprecht - Heidelberg Cuneiform Benchmark Dataset for the Hilprecht Collection", [https://doi.org/10.11588/data/IE8CCN](https://doi.org/10.11588/data/IE8CCN), heiDATA, V2. Licence: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The scans are not copied here. The tables of S8 are derived from them and are published under the same licence.
