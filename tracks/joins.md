<!-- Built by tools/build_site.py from tracks/joins/. Do not edit: change the files there. -->
# Track 1. Joins

**Question:** which fragments belong to the same tablet? **No new join is proven yet.**

| Question | Best answer so far | Limit | What would settle it |
| --- | --- | --- | --- |
| Can search bring the partner into a short list? | Yes, in part. Top-10 is 46.1% against 33.7% for the baseline ([T7](../hypotheses/T7/README.md)) | The held-out half is spent | Joins that neither the models nor we have seen |
| Can an agent pick the partner from the list? | Yes: 33 of 55 against 16 of 55 on Babylonian tablets ([T1](../hypotheses/T1/README.md)), 144 of 284 against 71 of 284 on Hittite ones ([T14](../hypotheses/T14/README.md)) | Only if the partner is in the list. In T1 the agent was told that it is; in T14, that it may be missing. Most pieces of T14 were edited after they had been joined, and the model may remember some texts | Pieces edited apart, whose join was published after the model had been trained |
| Can it say "no partner here"? | Not proven: 16 of 28 right, 5 false alarms ([T2](../hypotheses/T2/README.md)) | Very small sample | A threshold checked on tablets it was not chosen on |
| **Join or copy?** | Not shown: the copy ranks higher in 53.5% ([K1](../hypotheses/K1/README.md)). Shared surviving text gives a copy away ([K2](../hypotheses/K2/README.md)) | Close to a coin toss when the pieces share no text (0.577) | Any signal that beats hard copies |
| Join, or another piece of the same composition? | 0.718 right on Hittite tablets, a coin toss is 0.5. Training adds +0.057 [0.041; 0.074] ([K6](../hypotheses/K6/README.md)) | Tuning data, below our target of 0.80. The condition for "fails" was added after the count | Something beyond the text: handwriting, find-spots, shape |
| Does the search work in another language? | It gains on Hittite tablets, 0.374 against 0.303, but a control failed as first written ([T13](../hypotheses/T13/README.md)) | The pieces were edited after they had been joined | Hittite pieces edited before their join |
| Do the lines continue each other? | A strict rule keeps 9.5% of touching joins, a soft one 42% ([K3](../hypotheses/K3/README.md)) | The soft rule breaks on archival documents. Our limit of 90% was set after the count | A better rule, also tested on archival joins |
| Does handwriting help? | A little: 0.704 against hard copies ([H3](../hypotheses/H3/README.md)) | Tuning data, below our target of 0.80, so the answer to "well enough to use?" is no. No help seen on pairs that scholars rejected ([K4](../hypotheses/K4/README.md)) | A test on new pairs |
| Do reed fibres of the stylus show the tablet? | Not on the scans we have ([S5](../hypotheses/S5/README.md)) | Grooves of 3 µm would be missed | A scan with points 10–20 µm apart |
| Does the size of a tablet tell where it was found? | Not enough to name the place. Tablets of one lot at Uruk are only slightly more alike than others, 0.576 ([S7](../hypotheses/S7/README.md)) | Neighbouring museum numbers are alike too (counted after the result), and nobody knows why | Whole tablets with a recorded find-spot, and the size of signs |
| How large was the tablet, and where did the piece sit? | On exact 3D scans the volume cuts the error in size by 13.3%. Old edges with thickness and size of the piece give the place with an average error of 0.063 of the tablet ([S8](../hypotheses/S8/README.md)) | Pieces cut by a computer, edges marked without a mistake. Too little on scans spoiled like photo models. No use seen for finding pieces that do not touch among tablets of one format | Real pieces of tablets whose size is known, with edges marked by a person |
| Do broken edges fit? | Not shown on photos, in a small test ([S1](../hypotheses/S1/README.md)) | Precise scans looked good in a simulation only ([S3](../hypotheses/S3/README.md)) | Real broken edges in 3D |

**Before you start:** [the traps](../HYPOTHESES.md#traps-we-fell-into), above all the leaks through glued photos and restored signs. All tests: [summary](../hypotheses/SUMMARY.md). Rules: [AGENTS.md](../AGENTS.md#tracks).
