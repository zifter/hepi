# Old questions can be counted again with new material

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** all
- **Result against comparison:** none; tried on made-up tablets and on a small sample of the snapshot
- **Verdict:** none
- **Next step:** the first real addition, after a code review

`python verify.py ID --add FOLDER --to train|test|search` counts T7, K1, K2, I1 or G1 again. How it works and what it guards: [hypotheses/README.md](../hypotheses/README.md#new-material).

**One trap closed.** `halves()` put every unknown piece into the tuning half without a word. The snapshot of 2023 has no such piece, so no published number is touched: both versions give the same half for all 23,288 pieces. Now such a piece stops the program. [splits/tuning-sha256.txt](../splits/tuning-sha256.txt) lists the tuning half in the same way as the held-out one.
