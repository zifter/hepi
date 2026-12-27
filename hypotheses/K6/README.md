# K6. Join, or another piece of the same composition?

- **Compared:** each joined Hittite piece against all pieces of other tablets with the same CTH number, the number of the composition. 1,192 queries, 435 tablets, 217 compositions. Measure: how often the join stands above the rival; 0.5 is a coin toss.
- **Result (tuning, folds that never split a composition):** the best of eight variants reaches 0.718 [0.695; 0.740]; we needed 0.80. The search from [T13](../T13/README.md) has 0.661 [0.637; 0.682], so training on exactly this question adds +0.057 [0.041; 0.074].
- **Where it fails:** rivals that repeat the text 0.411 [0.370; 0.449], rivals without shared text 0.728 [0.706; 0.751]. Only about 5% of the rivals repeat the text. A rule that simply punishes shared text gets 0.472 [0.449; 0.498] over all.
- **Controls:** size of the piece alone 0.520 [0.499; 0.541]; trained on shuffled answers 0.511 [0.488; 0.533]; the gain among rivals of the same size +0.049 [0.030; 0.068], among pieces of glued tablets +0.039 [0.021; 0.058].
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: 0.717 [0.694; 0.739] against 0.662. The search it starts from was trained again on the corrected text.
- **Verdict: fails** to reach 0.80. Training does help, +0.057 [0.041; 0.074], but not enough. The target was written before the count, the condition for "fails" was added after it. The test part was not used: 0.80 is too far away.
- **Weak point:** the variant was chosen on these same tablets; three more were trained only to see which signal helps. The data hold no handwriting and no find-spots.
- **Code:** `python verify.py K6 --full`, from two open files. The first count gave 0.717 [0.695; 0.738] against 0.663.
