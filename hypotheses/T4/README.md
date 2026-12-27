# T4. Does the layout of lines help?

- **Compared:** 237 queries, combined search with and without line layout, 6 variants tried.
- **Result (tuning):** first place +0.056 [0.026; 0.090].
- **Control:** the same test on surviving signs only: +0.007 [−0.004; 0.019].
- **Order of the features:** the first count of all gave +0.055 and 0.000 [−0.010; 0.011], from the same features. The order in which the model got them was not written down, and it matters a little: five other orders gave 0.008 to 0.011, before the text was corrected.
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: +0.052 [0.023; 0.080], and +0.013 [0.000; 0.025] on surviving signs.
- **Verdict: fails.** Whatever is left without restored signs is at most half of the 0.05 that would matter.
- **Weak point:** see [restored text](../../traps/03-restored.md). The features were chosen on these same queries.
- **Code:** [layout.py](../../src/layout.py), [combine.py](../../src/combine.py).
