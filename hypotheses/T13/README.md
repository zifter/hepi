# T13. Does a search trained on Babylonian joins find joins in another language?

- **Compared:** 748 queries from 283 joined Hittite tablets among 21,141 pieces (TLHdig 0.4). The search of [T7](../T7/README.md) sees places in lists and how rare a run of signs is, never the words. Signs in `[ ]` and lines that run over two pieces were left out. The rule was written before counting, in private notes.
- **Result (held-out), top-10, every tablet counted once:** trained on Babylonian joins 0.374 [0.323; 0.423], simple search 0.303 [0.257; 0.350], shared triples 0.280 [0.236; 0.326]. Gain +0.070 [0.035; 0.104] over simple search, +0.093 [0.055; 0.129] over triples. Trained on Hittite joins: 0.384 [0.332; 0.434], not clearly better (+0.011 [−0.017; 0.041]).
- **Control that failed:** with the signs of the queries shuffled, the search should stay below 0.10. It reached 0.169 [0.132; 0.209].
- **The same control, corrected:** only the queries had been shuffled, and among whole texts they found each other. With every piece shuffled: 0.067 [0.045; 0.093], under the same limit. This version was written after the first numbers and before this count.
- **Other controls:** partner of another tablet 0.002 [0.000; 0.006]. Real joins minus whole tablets cut by the computer: +0.050 [−0.014; 0.113].
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: 0.385 [0.334; 0.434], a gain of +0.082 [0.046; 0.116]. The Hittite texts are read by other code and did not change; the search was trained again on the corrected Babylonian text. This is a second count on the held-out part, with nothing else changed or chosen. Both verdicts stay.
- **Verdict by the first rule: not proven.** By the corrected rule, which does not replace the first: holds. Exploratory either way.
- **Weak point:** the pieces were edited after they had been joined. A cut tablet has the same leak, so the cuts cannot rule it out. Only 15 tablets were edited in pieces before the join.
- **Not used:** 257 more joined tablets are set aside for one later test.
- **Code:** `python verify.py T13 --full`, from two open files. The first count, with joins that we cannot pass on in the training set, gave 0.387 against 0.303, and 0.167 for the failed control.
