# K2. Does a lot of shared surviving text reveal a copy?

- **Compared:** known joins against 202 copies named in scholars' notes, then against 194 inferred copies whose pieces share no text.
- **Result (tuning):** 0.858 [0.813; 0.896] on the first set, 0.577 [0.513; 0.639] on the second.
- **Control:** pieces of equal size: 0.815.
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: 0.858 and 0.577 as well, and 0.811 for the control, with 199 and 201 copies.
- **Verdict: holds, but only when the copies overlap.** Different tablets with different parts of one composition look like joins.
- **Weak point:** the second case is the one that matters most for new finds.
- **Code:** [not_copy.py](../../src/not_copy.py).
