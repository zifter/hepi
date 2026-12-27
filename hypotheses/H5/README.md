# H5. Does the width of identical words filter out copies?

- **Compared:** 100 joins, 134 copies and 304 strangers with measurable shared sign sequences.
- **Result (held-out half, one run):** rejected 7.0% [2.7; 11.7] of joins, 17.2% [9.2; 26.6] of copies and 15.8% [11.3; 20.1] of strangers.
- **Control:** at an equal loss of joins, 14% of copies rejected against 13% for the older single-sign measure.
- **Verdict: not proven.** **Verdict changed on 2026-12-26**, was "fails": the rule allowed a 5% loss of joins, with an upper bound of 10%. That was not met, but 5% is inside the interval. We do not use the filter.
- **Weak point:** the same sign pair varies by 15% (median) within one piece, partly because of box errors. Only 100 of 263 joins could be measured.
- **Not recounted:** counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
