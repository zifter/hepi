# Four tests were too small to say "fails"

- **Date:** 2026-12-26
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** joins
- **Result against comparison:** no number changed. H2, H5, R2 and T12 went from fails to not proven
- **Verdict:** none
- **Next step:** larger tests, if anybody needs these tools; the other cards that share the old condition of R2

An audit of all 49 cards compared each verdict with [METHOD.md](../METHOD.md): a small test that finds nothing is *not proven*.

| Test | Old condition for "fails" | New condition | The number |
| --- | --- | --- | --- |
| H2 | the loss of joins is above 5% | the whole interval is above 5% | 7.7% [3.6; 14.1] |
| H5 | the same, or an upper end above 10% | the whole interval is above 5% | 7.0% [2.7; 11.7] |
| R2 | the lower end of the gain is not above 0 | the upper end is below 0.05 | +0.021 [-0.011; 0.054] |
| T12 | fewer than 2 pairs in 100 of our lists are joins | the search surely finds fewer than half of the known joins | 7 of 12 [0.28; 0.85] |

**All four conditions were corrected after the results were known.** The conditions for success are untouched, and none of the four meets them: the ban of H2 and the filter of H5 stay unused.

The page of T12 asked about our lists only. Its title, claim, goal, drawing and chart now ask what the hypothesis in the card asks: do new pieces join each other, and does the search find such joins.

**Left open.** R3, R4 and R5 have the same old condition as R2. With the new one R4 and R5 still fail. R3 alone, +0.005 [-0.052; 0.064], would not; it asks nearly the same question as R5. It is not changed here.
