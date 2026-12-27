# T6. Does the place in the composition identify the partner?

- **Compared:** the predicted line shift between two pieces on 40 real joins, and "physically impossible" rules.
- **Result (tuning):** right shift 0.325 [0.167; 0.488], against 0.375 for the older method. The physical rules scored 0.696 and lowered top-10 by 0.008.
- **Control:** random shifts scored 0.603 on the physical rules.
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: 14 of 40 right, a difference of −0.025 [−0.171; 0.119]. Now 13 of 40: one join decided the verdict. With other random draws of the interval, 489 of 500 give *fails* and 11 *not proven*. A larger test is still needed.
- **Verdict: fails**, by a hair. **Verdict changed twice on 2026-12-25**: from "fails" to "not proven", when it was compared with its rule, and back after the recount. The difference is −0.050 [−0.186; 0.081]; the rule says *fails* when the upper end is below 0.10.
- **Repeated:** rewritten for this repository and run from the open data, both methods first gave the same as before, 14 and 15 of 40. The physical rules are not part of that code.
- **Weak point:** few joins with a known shift.
- **Code:** [shift.py](../../src/shift.py), [place.py](../../src/place.py).
