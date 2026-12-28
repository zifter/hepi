# T8. Does retraining on more known joins help?

- **Compared:** previous and retrained model on 328 queries from 136 tablets.
- **Result (tuning, nested):** touching joins, top-10 0.482 → 0.527 [0.452; 0.597], +0.046 [0.009; 0.088]. Joins with a gap: +0.022 [−0.014; 0.061].
- **Control:** separating the causes. New examples alone gave +0.003 [−0.022; 0.031]. The gain appeared together with larger [boosted decision trees](../../LITERATURE.md#friedman2001greedy), which were never tried with the old examples, so its cause is not separated.
- **Verdict: not proven.** The planned independent check could not run: of 109 downloaded pieces, 108 had no text and the last one leaked.
- **Weak point:** cross-validation only.
- **Not recounted:** counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
