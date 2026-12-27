# R2. Does training on automatic readings help?

- **Compared:** previous and new model on the same 282 queries, 4 variants.
- **Result (tuning, nested):** 0.202 → 0.223, +0.021 [−0.011; 0.054]. On the 219 strict queries: +0.023 [−0.013; 0.058].
- **Control:** another tablet's reading passed the confidence threshold as often as the right one (14 and 10 of 282).
- **Verdict: not proven.** **Verdict changed on 2026-12-26**, was "fails": both conditions for success, written in advance, were missed, but the upper end, 0.054, still allows a gain of 0.05, the smallest that matters.
- **Weak point:** three single variants had intervals above zero, but choosing one after scoring is not allowed.
- **Not recounted:** counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
