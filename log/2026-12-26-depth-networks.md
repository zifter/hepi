# Which depth network restores the relief of a tablet best

- **Date:** 2026-12-26
- **Who:** @zifter, with an AI agent
- **Kind:** question
- **Track:** reassemble
- **Result against comparison:** exploratory. Agreement of the fine relief with 3D scans on 8 tablets, one recipe for all: Marigold V2 0.774, MoGe-2 0.735, Depth Anything V2 Large 0.710, Depth Anything 3 0.663, V2 Small 0.566; in shape the first three are equal. Before that, raw outputs on 5 tuning tablets: Marigold V2 0.784, MoGe-2 0.750. The two rounds use different measures: do not compare their numbers
- **Verdict:** exploratory
- **Next step:** a critic for the rule of [S6](../HYPOTHESES.md#s6), then 30 new tablets with all five networks

S6 is registered as planned: nobody had criticised the earlier rule before the count, so its numbers cannot carry a verdict here. They stand on [a page of their own](https://zifter.github.io/hepi/depth-networks.html).

**Photos.** For the first time this repository holds a photo of a tablet, Sm.922, and 3D models made from it (CC BY-NC-SA 4.0, © The Trustees of the British Museum). [docs/media.json](../docs/media.json) names every such file with its checksum, author, licence and source, and `tools/check_repo.py` refuses all others. Photos from CDLI are still not allowed: we link to them.
