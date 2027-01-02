# A new front page with three numbers

- **Date:** 2027-01-02
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** all
- **Result against comparison:** none, no number was counted again
- **Verdict:** none
- **Next step:** change `assets/progress.json` when a pair is added, sent or confirmed

The README opens with three numbers: 25 candidate pairs, 4 sent for verification, 0 new joins confirmed. The 25 are the 21 of [P4](../hypotheses/P4/README.md) and the 4 in [candidates/](../candidates/README.md). `tools/progress.py` draws them from `assets/progress.json`, and a test checks that the drawing is up to date. Four CC0 photos of tablets from `docs/cuneiform/` are on the page; `tools/check_repo.py` allows an image tag for that folder only. Long parts are folded. The drawing of the eight steps no longer says that the other tracks have published nothing.
