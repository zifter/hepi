# Old questions can be counted again with new material

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** all
- **Result against comparison:** none; tried on made-up tablets and on a small sample of the snapshot
- **Verdict:** none
- **Next step:** a person confirms the smallest number of new tablets (30 is proposed); then the first real addition

`python verify.py ID --add FOLDER --to train|test|search` counts T7, K1, K2, I1 or G1 again. How it works and what it guards: [hypotheses/README.md](../hypotheses/README.md#new-material).

**One trap closed.** `halves()` put every unknown piece into the tuning half without a word. The snapshot of 2023 has no such piece, so no published number is touched: both versions give the same half for all 23,288 pieces. Now such a piece stops the program. [splits/tuning-sha256.txt](../splits/tuning-sha256.txt) lists the tuning half in the same way as the held-out one.

**One tablet under two numbers.** The code review planted old tablets under new numbers with one sign changed, and they passed as new. Numbers alone cannot catch that, so the text is compared too: twice the common rows of three surviving signs, divided by the sum of both. The threshold was chosen on the open snapshot, **before** the planted doubles were tried (`python src/near.py`; no answer of any test is read):

| threshold | doubles missed (of 74) | records thrown out wrongly, eBL and CDLI (of 18,189) | the same by the field `signs` of eBL (of 15,572) |
| --- | --- | --- | --- |
| 0.40 | 4% | 16% | 19% |
| 0.50 | 8% | 12% | 11% |
| **0.55** | **9%** (7) | **10%** | **9%** |
| 0.60 | 16% | 9% | 7% |
| 0.70 | 31% | 8% | 4% |
| 0.90 | 80% | 6% | 0.7% |

The doubles are eBL pieces with a CDLI number of their own, against the CDLI text of that number: two teams read the same clay. "Wrongly" counts every record that looks like a record of another tablet; some of these may be doubles that nobody has noticed. The rule was the highest threshold, in steps of 0.05, that still finds nine of ten doubles; the same 74 doubles chose it and measured it, so 9% is a little too good. The price is good copies: they are thrown out as well, and such additions make a new check easier or harder in a way we did not measure. A record with fewer than 10 rows of three signs cannot be compared (7,315 of 22,887 eBL records); the program says how many of the new pieces are so short.

**What the first code review found, and what changed.** Old tablets passed as new under another number; a link between two tablets was lost when its pair was thrown out; one new tablet was enough for "holds" and "independently repeated"; a second test on other pieces of the same tablet, or for another card, passed as independent; one space in the snapshot turned a run into a trial without a record; "before" and "now" were counted on different questions; the list of tested pieces was public. Each of these has a test now. With the threshold above, all 16 planted made-up pieces (8 tablets) and all 6 planted CDLI texts are thrown out, and 14 of 16 real pieces (8 joins of the tuning half) under new numbers with one sign changed. The other two real pieces are too short to compare, but their partners are caught, so they count as pieces of the old tablets, and no planted tablet is taken for a new one. A tablet of which every piece is that short would still pass.
