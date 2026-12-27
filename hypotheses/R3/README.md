# R3. Does a more accurate reading improve search?

- **Compared:** the site's reading against an [open detector](../../LITERATURE.md#che2026automated) plus a [language model](../../LITERATURE.md#witten1991zero); 193 queries, 95 tablets.
- **Result (fresh check):** correct triples rose from 0.218 to 0.443, but top-10 went from 0.254 to 0.259, +0.005 [−0.052; 0.064].
- **Control:** without any visible target (115 queries): −0.009 [−0.070; 0.062].
- **Verdict: not proven.** **Verdict changed on 2026-12-27**, was "fails": the condition for success was missed, but the upper end, 0.064, still allows a gain of 0.05, the smallest that matters. The condition for "fails" was corrected after the result was known; no number changed.
- **Weak point:** many queries came from tablets used before. Likely cause: the new reading finds fewer rare signs, and search depends on them.
- **Not recounted:** counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
