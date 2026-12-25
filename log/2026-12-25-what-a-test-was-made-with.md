# What was a test made with, and which language model took part

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** all
- **Result against comparison:** none
- **Verdict:** none
- **Next step:** ask T1 and T2 again with a named model and effort

Every card now lists programs, data, seed, hardware and language models. In 5 entries a language model did part of the work and in 2 more it was the thing tested; for 5 others the notes do not say who read the texts or photos. Only T1 kept the name of the model that answered, `claude-opus-5-6`. Effort and program version were not kept anywhere, so they are given as "not recorded".

`python verify.py --stale` has two new reasons: a newer language model exists, and the version was not recorded. Neither changes a verdict. `agent.py` and `stress.py` now need an effort and save it with the version of the program and the checksum of the prompt.
