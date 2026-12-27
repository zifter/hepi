# H3. Does handwriting separate joins from hard copies well enough to use?

- **Compared:** 124 joins and 89 hard copies (55 groups).
- **Result (tuning):** writing + image network ([DINOv2](../../LITERATURE.md#oquab2023dinov2)) 0.704 [0.63; 0.77] after the scale fix (0.703 before). Text alone 0.520; adding writing and handwriting to text: +0.159 [0.073; 0.243], measured before the fix.
- **Control:** photo conditions 0.515; the gain over them is +0.189 [0.084; 0.307]. For pairs photographed the same way: 0.684 [0.57; 0.79]. Cut-outs **without signs** still give 0.604 [0.512; 0.684], so part of the signal is clay or photography. (Until 2026-12-26 this said 0.600, [from another way of counting](../../log/2026-12-26-h3-control.md).)
- **Verdict: fails, measured by the target of 0.80 that we wrote in advance.** The upper end is 0.77, so no held-out test was run. **The difference itself is there:** it beats a coin and it beats photo conditions. That is enough for one argument among several, not enough to decide a pair or to filter a list. **Verdict changed on 2026-12-25**, was "holds": it had judged the difference, not the target.
- **Weak point:** no independent check. All 89 hard copies were named by a rule (a copy of a piece is a copy of its partner), nobody looked at the pairs. Against 98 other copies the score is 0.710 [0.641; 0.778], also below the target. See also [K4](../K4/README.md).
- **Not recounted:** text alone, and the gain over it: counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
