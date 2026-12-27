# K1. Does text search rank joins above copies?

- **Compared:** 127 held-out queries with both a known join and a known copy.
- **Result (held-out):** for the strict model the copy ranks higher in 0.535 [0.439; 0.635] of the cases, 68 of 127.
- **Control:** the plain baseline: 0.559 [0.455; 0.659].
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: 0.583 [0.483; 0.694], 74 of 127. The rule says *fails* when the lower end is above 0.45 and *holds* when the upper end is below 0.50. The lower end is now 0.439, just under the mark: 6 queries decided. Other draws of the interval do not change this answer. A coin toss still fits the data, so nobody should read this as good news for the search.
- **Verdict: not proven.** **Verdict changed on 2026-12-25**, was "fails". On tuning data one model had looked better (0.404); that did not carry over.
- **Weak point:** a side number in the final test.
- **Code:** [final.py](../../src/final.py), numbers: [results](../../results/README.md).
