# R4. Can a language model repair readings without the photo?

- **Compared:** the site's reading before and after repair by the [language model](../../LITERATURE.md#witten1991zero) of R3; 648 queries, 367 of them never tested with readings before.
- **Result (fresh check):** +0.011 [−0.019; 0.040] on the 367, +0.011 [−0.010; 0.032] on all.
- **Control:** without any visible target (239 queries): +0.008 [−0.022; 0.040].
- **Verdict: fails.**
- **Weak point:** one setting, chosen on 200 tuning pieces.
- **Not recounted:** counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
