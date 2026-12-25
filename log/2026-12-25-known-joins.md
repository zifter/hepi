# A list of known joins with sources, so that nobody reports an old join as new

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** joins
- **Result against comparison:** 25,998 stated links between 35,975 pieces: 3,399 from TLHdig 0.4, 18,300 from the CDLI catalogue, 4,297 from remarks in the eBL snapshot of 2023, 2 from this repository. In random lines compared with their sources, 0 of 20 TLHdig, 0 of 40 CDLI and 0 of 40 eBL pairs were wrong; before a correction 3 of 20 eBL lines were
- **Verdict:** none
- **Next step:** ask eBL whether the joins shown on its site may be added

Why: the field `joins` of the snapshot is empty for all 23,288 pieces. We took that for "no join is known", and K.6765 looked free. CDLI lists it with K.8464 and K.18020. From now on the output of `python known.py A B` belongs in every pull request about a pair. The list is incomplete, and it is not for training or tuning: [known-joins/](../known-joins/README.md).
