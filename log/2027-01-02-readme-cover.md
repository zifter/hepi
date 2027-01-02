# A new front page with a cover

- **Date:** 2027-01-02
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** all
- **Result against comparison:** none, no number was counted again
- **Verdict:** none
- **Next step:** move a stage on the cover only when a published entry earns the check

The README opens with a pixel-art cover: a tablet in two pieces and seven stages, each with four checks. 10 of 28 are passed, by the entries that were already published (I1, T3, T7, T1, T14, K2, G1). `tools/cover.py` makes the cover and its table from `assets/progress.json`, and a test checks that they agree. Four CC0 photos of tablets from `docs/cuneiform/` are on the page; `tools/check_repo.py` allows an image tag for that folder only. Long parts are folded. The drawing of the eight steps no longer says that the other tracks have published nothing.

The idea of the cover and the order of the page come from [whales2human](https://github.com/DenisSergeevitch/whales2human).
