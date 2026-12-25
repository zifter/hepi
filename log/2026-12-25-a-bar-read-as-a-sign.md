# A bar between two languages was read as part of a sign

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** all
- **Result against comparison:** T7 top-10 gain +0.124 [0.078; 0.168], was +0.135 [0.086; 0.184]. K1 copy above join 0.535 [0.439; 0.635], was 0.583 [0.483; 0.694]. T6 difference −0.050 [−0.186; 0.081], was −0.025 [−0.171; 0.119]. All numbers are in the table below
- **Verdict:** K1 changes from "fails" to "not proven", T6 from "not proven" to "fails". T3, T4, T5, T7, T13, K2, K3, K6, G1 and I1 keep theirs
- **Next step:** count the entries marked "not recounted" when their code is published

A lone bar divides two languages in one line. Our parser took it for the start of a compound sign, glued the next word together, and let restored signs in it pass as surviving. The text of 736 of 23,288 pieces changed. The correction is one line in `src/parse.py`, with a test.

Both changed verdicts are close to their mark. T6 turned on one join of 40: with other random draws of the interval, 11 of 500 say "not proven". K1 turned on 6 queries of 127; its lower end is 0.439 and the mark is 0.45. Neither is evidence of much.

The held-out half of T7 is now counted a second time, with a model trained again on the corrected text. Only the first count was a fresh test. Fifteen entries rest wholly on the old reading of the text and five in part. We cannot run them in full, so their numbers stay and they are marked.

**This was our mistake, and published numbers were wrong because of it.** Old and new numbers of every entry that we counted again:

| Entry | Number | Was | Now | Verdict |
| --- | --- | --- | --- | --- |
| T7 | top-10 gain over the baseline | +0.135 [0.086; 0.184] | +0.124 [0.078; 0.168] | holds |
| T7 | the same without restored signs | +0.081 [0.040; 0.120] | +0.075 [0.036; 0.117] | |
| T7 | partner in the first ten | 0.473 [0.398; 0.544] | 0.461 [0.392; 0.532] | |
| T3 | combination without restored signs, top-50 gain | +0.211 [0.143; 0.278] | +0.219 [0.153; 0.286] | holds |
| T3 | everything together without restored signs | +0.215 [0.146; 0.285] | +0.232 [0.162; 0.303] | |
| T4 | gain in first place | +0.052 [0.023; 0.080] | +0.056 [0.026; 0.090] | fails |
| T4 | the same on surviving signs | +0.013 [0.000; 0.025] | +0.007 [−0.004; 0.019] | |
| T5 | gain on tuning data | +0.050 [0.019; 0.082] | +0.056 [0.025; 0.088] | not proven |
| T5 | gain on new queries | +0.019 [−0.009; 0.050] | +0.021 [−0.006; 0.051] | |
| T6 | right shift | 0.350 [0.189; 0.512] | 0.325 [0.167; 0.488] | |
| T6 | difference from the older method | −0.025 [−0.171; 0.119] | −0.050 [−0.186; 0.081] | **was not proven, now fails** |
| K1 | copy ranks above the join | 0.583 [0.483; 0.694] | 0.535 [0.439; 0.635] | **was fails, now not proven** |
| K1 | the same for the plain search | 0.535 [0.436; 0.647] | 0.559 [0.455; 0.659] | |
| K2 | control: pieces of equal size | 0.811 | 0.815 | holds |
| K3 | copies let through by the strict rule | 0.020 [0.005; 0.039] | 0.024 [0.005; 0.052] | fails |
| K6 | join above the rival | 0.717 [0.694; 0.739] | 0.718 [0.695; 0.740] | fails |
| I1 | eBL, right text first | 0.468 [0.354; 0.597] | 0.475 [0.344; 0.607] | holds |
| G1 | right among sure answers | 0.968 [0.960; 0.975] | 0.959 [0.951; 0.967] | holds |
| G1 | share of gaps with a sure answer | 0.102 [0.097; 0.107] | 0.112 [0.107; 0.117] | |
| T13 | trained on Babylonian joins, top-10 | 0.385 [0.334; 0.434] | 0.374 [0.323; 0.423] | not proven; holds by the second rule |
| T13 | gain over simple search | +0.082 [0.046; 0.116] | +0.070 [0.035; 0.104] | |
| T13 | first control, should be at most 0.10 | 0.171 [0.133; 0.211] | 0.169 [0.132; 0.209] | |

T13 was interrupted near the end. We ran its last two steps again in the same folder with the same code; the steps before them had finished.

While counting, K6 once stopped for ever: it copied a process that had already used OpenMP. [hit_pairs.py](../src/hit_pairs.py) now counts its variants one after the other. No other script copies a process this way.

**Correction, 2026-12-25.** This entry and the cards first said that the text of 577 pieces changed. Reading the snapshot with both versions of the parser gives 736. The recounted numbers were made with the corrected parser and do not change.
