# A bar between two languages was read as part of a sign

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** all
- **Result against comparison:** T7 top-10 gain +0.124 [0.078; 0.168], was +0.135 [0.086; 0.184]. K1 copy above join 0.535 [0.439; 0.635], was 0.583 [0.483; 0.694]. T6 difference −0.050 [−0.186; 0.081], was −0.025 [−0.171; 0.119]. The others are in their entries
- **Verdict:** K1 changes from "fails" to "not proven", T6 from "not proven" to "fails". T3, T5, T7, K2, K3, G1 and I1 keep theirs
- **Next step:** finish the recounts of T4, T13 and K6; count the entries marked "not recounted" when their code is published

A lone bar divides two languages in one line. Our parser took it for the start of a compound sign, glued the next word together, and let restored signs in it pass as surviving. The text of 577 of 23,288 pieces changed. The correction is one line in `src/parse.py`, with a test.

Both changed verdicts are close to their mark. T6 turned on one join of 40: with other random draws of the interval, 11 of 500 say "not proven". K1 turned on 6 queries of 127; its lower end is 0.439 and the mark is 0.45. Neither is evidence of much.

The held-out half of T7 is now counted a second time, with a model trained again on the corrected text. Only the first count was a fresh test. Fifteen entries rest wholly on the old reading of the text and five in part. We cannot run them in full, so their numbers stay and they are marked.
