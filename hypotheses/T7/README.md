# T7. Do seven more groups of clues beat the earlier search program?

- **Compared:** 347 queries from 136 groups. The "strict" model counts a restored sign only if it survives in at least two unrelated pieces.
- **Result (held-out):** top-10 0.337 → 0.461 [0.392; 0.532], +0.124 [0.078; 0.168]. Using no restorations at all: +0.075 [0.036; 0.117].
- **Control:** rule and model checksum were committed before the half was opened. The tuning result was similar (0.465).
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: 0.473 [0.398; 0.544], a gain of +0.135 [0.086; 0.184], in the first T7 run on that half. T1 had already used the same half on 2026-12-22, a day earlier, so we were wrong to say here that nobody had opened it. Now the model is trained again on the corrected text and that half is counted a second time. Nothing else was changed or chosen. A fresh confirmation needs new joins.
- **Verdict: holds.** This is our strongest result.
- **Correction:** 19 of 617 earlier pairs turned out to have the partner's text in the record. Without them, top-10 is 0.458 and the gain is +0.142 [0.095; 0.190], counted before the error below was corrected.
- **Weak point:** it does not separate copies ([K1](../K1/README.md)). We expected 349 queries and got 347; the difference was never explained. The queries of T1 came from the same half. That half is now spent.
- **Code:** [final.py](../../src/final.py), [feats.py](../../src/feats.py), [strict.py](../../src/strict.py); how to run it: [README](../../README.md#reproduce-the-best-result); numbers: [results](../../results/README.md).
