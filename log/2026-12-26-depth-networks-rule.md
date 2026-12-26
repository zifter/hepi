# Which depth network restores the relief best: tested on 45 new tablets

- **Date:** 2026-12-26
- **Who:** @zifter, with an AI agent
- **Kind:** test
- **Track:** reassemble
- **Result against comparison:** signs, Marigold V2 minus MoGe-2 +0.048 [0.035; 0.062]; minus Depth Anything V2 Large +0.069 [0.050; 0.088]; minus Depth Anything 3 +0.103 [0.086; 0.119]; minus V2 Small +0.143 [0.116; 0.170]. Shape against MoGe-2 −0.128 [−0.229; −0.051] mm
- **Verdict:** holds
- **Next step:** the same with outlines taken from the photo, as in a real case

The rule, the 45 tablets and the checksums of inputs, programs and weights stood in the draft pull request before any network ran. A critic asked for eleven changes and said "go"; a reviewer of the code said "go" on one condition, which was met. Then one run and one count. In shape Marigold V2 is not worse than MoGe-2, but it is not shown to be better than V2 Small or V2 Large. The [earlier entry](2026-12-26-depth-networks.md) spoke of 30 tablets; it became 45, so that the condition on the shape could be met more surely.

**The verifier** repeated the numbers and said "go", with corrections of the text. With an assembly of their own the lead over MoGe-2 is smaller, +0.027 [0.017; 0.038]. They also found that the measure without the recipe is wrong on HS 1084; the corrected one, for later tests, is [relief_raw.py](../src/relief_raw.py).
