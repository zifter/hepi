# R3 is not proven; C3, K3 and K6 say more exactly what they show; how sure the program is on real losses

- **Date:** 2026-12-27
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** joins, restore
- **Result against comparison:** no number changed. R3 went from fails to not proven. On real losses, sure answers agree with the editor in 97% of cases
- **Verdict:** none
- **Next step:** a larger test for R3; for C3, more joins photographed apart; for real losses, places that a later join has filled

This follows [the correction of H2, H5, R2 and T12](2026-12-26-four-verdicts-not-proven.md). The deciding numbers of all four cards were counted again from their saved tables with separate code and came out the same.

| Test | What changed | The number |
| --- | --- | --- |
| R3 | "fails" becomes "not proven". Old condition for "fails": the lower end of the gain is not above 0. New: the upper end is below 0.05 | +0.005 [-0.052; 0.064], 193 searches |
| C3 | still closed. The claim now speaks of one photo only | -0.094 [-0.148; -0.043], 70 pieces. Photographed apart: 33 pairs, too few |
| K3 | still fails. It now says that the limit of 90% was set after the count, and that by the earlier aim, half of the joins, the answer would be "not proven" | 0.421 [0.310; 0.532], 126 joins |
| K6 | still fails. It now says that the condition for "fails" was added after the count, and that training helps | 0.718 [0.695; 0.740], target 0.80; gain +0.057 [0.041; 0.074] |

**The condition of R3 and the claim of C3 were changed after the results were known.** The condition for success of R3 is untouched and is not met.

**Left as it is.** R4 and R5 keep the old condition for "fails"; with the new one their verdicts would be the same.

## Real losses

The README said that "one gap in nine is filled reliably". That number comes from [G1](../HYPOTHESES.md#g1), where we hid signs that survive. It says too much about real losses, so the README, the page of the track and the web page now give both.

- On hidden signs the program is sure about one place in nine and right in 95.9% of those.
- On real losses it is sure about roughly 5–6% of the places. A place here is the sign nearest to a break, or a gap of 1 to 3 signs, in a line where at least two signs survive. Other losses are not counted in this share.
- Where the editor had named the sign nearest to the break without a question mark, its sure answer agreed with the editor in 97% of cases, and in 92% for a new word.

**This is agreement, not proof that the answer is right.** The editor may have looked at the same copies. An editor's restoration is still [no correct answer](../AGENTS.md#tracks), and nothing here changes the card or the verdict of G1.

The code and the table of the two checks on real losses are not published yet, so these numbers cannot be recounted from here.
