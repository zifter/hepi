# Old questions can be counted again with new material

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** all
- **Result against comparison:** none; tried on made-up tablets and on a small sample of the snapshot
- **Verdict:** none
- **Next step:** the first real addition. The smallest number of new tablets, 30, was confirmed by @zifter on 2026-12-26

`python verify.py ID --add FOLDER --to train|test|search` counts T7, K1, K2, I1 or G1 again. How it works and what it guards: [hypotheses/README.md](../hypotheses/README.md#new-material).

**One trap closed.** `halves()` put every unknown piece into the tuning half without a word. The snapshot of 2023 has no such piece, so no published number is touched: both versions give the same half for all 23,288 pieces. Now such a piece stops the program. [splits/tuning-sha256.txt](../splits/tuning-sha256.txt) lists the tuning half in the same way as the held-out one.

**One tablet under two numbers.** The code review planted old tablets under new numbers with one sign changed, and they passed as new. Numbers alone cannot catch that, so the text is compared too: twice the common rows of three surviving signs, divided by the sum of both. The threshold was chosen on the open snapshot (`python src/near.py`); no answer of any test and no planted double is read:

| threshold | missed, surviving signs (of 74) | missed, restored signs too (of 79) | lost, eBL and CDLI, surviving signs (of 18,189) | lost, eBL, field `signs` (of 15,572) |
| --- | --- | --- | --- | --- |
| 0.40 | 4% | 11% | 16% | 19% |
| 0.50 | 8% | 20% | 12% | 11% |
| **0.55** | **9%** | **27%** | **10%** | **9%** |
| 0.60 | 16% | 30% | 9% | 7% |
| 0.70 | 31% | 43% | 8% | 4% |
| 0.90 | 80% | 82% | 6% | 0.7% |

"Missed" are known doubles: 97 eBL pieces with a CDLI number of their own, against the CDLI text of that number, so two teams read the same clay. "Lost" are records that look like a record of another tablet and would be thrown out; some of these may be doubles that nobody has noticed.

- With surviving signs 23 of the 97 are too short to compare (fewer than 10 rows of three signs). Of the other 74 the threshold misses 7: 9.5%, interval 3.9% to 18.5%. **In all 30 of 97 are not caught, 31%** (22% to 41%).
- For new eBL pieces the program reads the field `signs`, which also has the signs that an editor restored. With restored signs on both sides 18 are too short and 21 of 79 are missed: 27% (17% to 38%). In all 39 of 97, 40% (30% to 51%). Two teams restore differently, so this is the harder case; a new record of eBL itself may be nearer to the old one, which we cannot measure.
- The rule was the highest threshold, in steps of 0.05, that finds nine of ten comparable doubles by their surviving signs. The same 74 doubles chose it and measured it, so its 9.5% is a little too good.
- The price is good copies: they are thrown out as well, and such additions make a new check easier or harder in a way we did not measure. 7,315 of 22,887 eBL records are too short to compare; the program says how many of the new pieces are.

**What the first code review found, and what changed.** Old tablets passed as new under another number; a link between two tablets was lost when its pair was thrown out; one new tablet was enough for "holds" and "independently repeated"; a second test on other pieces of the same tablet, or for another card, passed as independent; one space in the snapshot turned a run into a trial without a record; "before" and "now" were counted on different questions; the list of tested pieces was public. Each of these has a test now. With the threshold above, all 16 planted made-up pieces (8 tablets) and all 6 planted CDLI texts are thrown out, and 14 of 16 real pieces (8 joins of the tuning half) under new numbers with one sign changed. The other two real pieces are too short to compare, but their partners are caught, so they count as pieces of the old tablets, and no planted tablet is taken for a new one. A tablet of which every piece is that short would still pass.

**Pieces cut anew: the rule, written before the measurement.** A second review showed that a quarter of an old tablet under a new number passes: the shared rows are few against the sum of both texts. So a second likeness is tried, the common rows divided by the rows of the smaller text. Open data only, no planted piece of the review is used.

- Doubles: the known doubles from above, with the eBL text cut to its first quarter and to its first half of lines.
- Tried: thresholds from 0.50 to 1.00 in steps of 0.05; at least 10, 20 or 30 rows in the smaller text; the smaller text may be either one, or must be the new one.
- Allowed: both tests together throw out wrongly at most 10% of the comparable eBL records, by the field `signs`, which the program reads.
- Chosen: of the allowed ones, the one that misses the fewest cut doubles, quarter and half together; if equal, the higher threshold. If none finds more than the first test alone, none is added, and the README says that cut pieces pass.

**What came out.** Thrown out as well: a new text of which at least 90% of the rows lie in one old text, if both have at least 20 rows. Both tests together lose 9.9% of the comparable eBL records (8.8% before) and 11.0% of eBL and CDLI together, which the rule did not ask about. Of the known doubles cut to a quarter 76 of 97 still pass (88 before), cut to half 56 of 97 (57 before). So this helps little when two teams read the clay; it helps when somebody cuts an old record: of the review's 41 real tuning tablets, cut to a quarter and given new numbers, 2 pass now and 7 before; cut to a third 3 and 5; cut to half 1 and 1. With changed signs nothing is gained: 3 of 41 pass with one sign in ten changed, 25 with one in five, 39 with three in ten.

**What else the second review found.** Tested tablets passed as new under other numbers: their texts are now kept beside the list, on the same computer only. In K2 all joins could come from one tablet: each kind of pairs now needs 30. The CDLI number of a piece that was thrown out did not tie its tablets; now it does, and so do several museum numbers in one CDLI row. A broken character in a remark stopped the program; now it is named.
