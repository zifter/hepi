# Track 1. Joins

**Question:** which fragments belong to the same tablet? **No new join is proven yet.**

| Question | Best answer so far | Limit | What would settle it |
| --- | --- | --- | --- |
| Can search bring the partner into a short list? | Yes, in part. Top-10 is 46.1% against 33.7% for the baseline ([T7](../HYPOTHESES.md#t7)) | The held-out half is spent | Joins that neither the models nor we have seen |
| Can an agent pick the partner from the list? | Yes, 33 of 55 against 16 of 55 ([T1](../HYPOTHESES.md#t1)) | Only if the partner is in the list. The agent was told that it is | An independent repeat |
| Can it say "no partner here"? | Not proven: 16 of 28 right, 5 false alarms ([T2](../HYPOTHESES.md#t2)) | Very small sample | A threshold checked on tablets it was not chosen on |
| **Join or copy?** | Not shown: the copy ranks higher in 53.5% ([K1](../HYPOTHESES.md#k1)). Shared surviving text gives a copy away ([K2](../HYPOTHESES.md#k2)) | Close to a coin toss when the pieces share no text (0.577) | Any signal that beats hard copies |
| Join, or another piece of the same composition? | 0.718 right on Hittite tablets, a coin toss is 0.5. Training adds +0.057 [0.041; 0.074] ([K6](../HYPOTHESES.md#k6)) | Tuning data, below our target of 0.80. The condition for "fails" was added after the count | Something beyond the text: handwriting, find-spots, shape |
| Does the search work in another language? | It gains on Hittite tablets, 0.374 against 0.303, but a control failed as first written ([T13](../HYPOTHESES.md#t13)) | The pieces were edited after they had been joined | Hittite pieces edited before their join |
| Do the lines continue each other? | A strict rule keeps 9.5% of touching joins, a soft one 42% ([K3](../HYPOTHESES.md#k3)) | The soft rule breaks on archival documents. Our limit of 90% was set after the count | A better rule, also tested on archival joins |
| Does handwriting help? | A little: 0.704 against hard copies ([H3](../HYPOTHESES.md#h3)) | Tuning data, below our target of 0.80, so the answer to "well enough to use?" is no. No help seen on pairs that scholars rejected ([K4](../HYPOTHESES.md#k4)) | A test on new pairs |
| Do reed fibres of the stylus show the tablet? | Not on the scans we have ([S5](../HYPOTHESES.md#s5)) | Grooves of 3 µm would be missed | A scan with points 10–20 µm apart |
| Does the size of a tablet tell where it was found? | Not enough to name the place. Tablets of one lot at Uruk are only slightly more alike than others, 0.576 ([S7](../HYPOTHESES.md#s7)) | Neighbouring museum numbers are alike too (counted after the result), and nobody knows why | Whole tablets with a recorded find-spot, and the size of signs |
| How large was the tablet, and where did the piece sit? | On exact 3D scans the volume cuts the error in size by 13.3%. Old edges with thickness and size of the piece give the place with an average error of 0.063 of the tablet ([S8](../HYPOTHESES.md#s8)) | Pieces cut by a computer, edges marked without a mistake. Too little on scans spoiled like photo models. No use seen for finding pieces that do not touch among tablets of one format | Real pieces of tablets whose size is known, with edges marked by a person |
| Do broken edges fit? | Not shown on photos, in a small test ([S1](../HYPOTHESES.md#s1)) | Precise scans looked good in a simulation only ([S3](../HYPOTHESES.md#s3)) | Real broken edges in 3D |

**Before you start:** [the traps](../HYPOTHESES.md#traps-we-fell-into), above all the leaks through glued photos and restored signs. All 49 tests of this track: [summary](../HYPOTHESES.md#summary). Rules: [AGENTS.md](../AGENTS.md#tracks).
