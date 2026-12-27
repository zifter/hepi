# K3. Can "the lines continue each other" be automated?

- **Compared:** the rule on joins and copies known from the notes in the open snapshot: 254 touching joins, 281 joins with a gap, 450 copies. The rule was chosen on one half, the numbers are from the other.
- **Result (tuning):** the soft rule keeps 42% [31; 53] of touching joins, 50% [41; 59] of joins with a gap and 9% [5; 15] of copies. The strict rule keeps 9.5% [4.5; 15.3] of touching joins and 2% of copies.
- **Control:** known copies.
- **First count:** 61% of touching joins, 57% with a gap and 11% of copies for the soft rule, 12.5% and 1.5% for the strict one. It took *touching* and *gap* from the eBL website, which we cannot pass on. The program is the same, the joins are not: among the first pairs, the 47 that the notes call touching also passed less often, 40%.
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). The same pairs of the first kind pass; the strict rule now lets through 2.4% of the copies, was 2.0%.
- **Verdict: fails** as an automatic filter. Either way most real joins, or a large part of them, are lost. The limit of 90% behind this verdict was set after the count. The plan before the first count asked for at least half of the touching joins; by that aim the answer would be *not proven*.
- **Weak point:** the answer depends on where the known joins come from. The soft rule breaks on archival documents, where stock phrases look like copies, and no known archival joins were available to measure it.
- **Code:** [continues.py](../../src/continues.py).
