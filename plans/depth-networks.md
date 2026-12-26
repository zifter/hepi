# Which depth network restores the relief of a tablet best

Status: plan

The rule is in the card, where a script can check it: [hypotheses/S6/card.json](../hypotheses/S6/card.json). **It is a draft.** No critic has read it, and nobody may count before that.

## Rule, written before counting

- **Card:** `hypotheses/S6/card.json`
- **Hypothesis:** on new tablets, with one assembly for all, the relief by Marigold V2 agrees with the 3D scan better than the relief by each of Depth Anything V2 Small, V2 Large, Depth Anything 3 and MoGe-2. **H0:** the average difference between Marigold V2 and MoGe-2 is zero.
- **Track:** reassemble.
- **Question:** which network should turn photos into 3D models?
- **Closest earlier test:** [S2](../HYPOTHESES.md#s2), which asked whether a break can be matched from photos. Here only the front and its signs count.
- **Data:** tier 4, HeiCuBeDa, and photos from CDLI. 30 new tablets.
- **Already seen:** tuning on HS 768, 785, 810, 796, 788. Exploratory final on HS 798, 827, 907, 916, 917, 929, 811, 911; HS 898 was left out before the count because photo and scan did not fit (0.31, the limit is 0.6). A test before that used HS 831, 776, 819, 783, 920, 809, 897, 904; HS 872 was left out (0.52), HS 963 and 880 were prepared and not counted. 42 scans with drawn light. None of these may be used again.
- **The number that decides:** correlation of the fine relief (height minus its blur of 1.5 mm, at least 2 mm from the edge) with the scan, Marigold V2 minus MoGe-2, average over tablets.
- **What differs:** the network, and the settings that turn its output into millimetres. Every network gets the same number of tries on the same five tuning tablets.
- **Sizes:** 5 networks, 5 tuning tablets, 30 test tablets. We train nothing.
- **Success if:** the lower end of the interval is above 0 against each of the four, the right tablet beats another one by more than 0.3, and the shape is not worse than that of MoGe-2 by 0.05 mm or more.
- **Failure if:** the upper end of the interval against MoGe-2 is below 0.02. Anything between is *not proven*.
- **Who counts:** tablets with a CDLI photo of the front and a scan, sorted by number, drawn by lot with the seed 0, taken in that order if photo and scan fit by 0.6 or better. A person looks at every fit before the count. The scan is cleaned as in `scan()` of [relief.py](../src/relief.py).
- **What this test can detect:** see `power` in the card: about 0.015 in four cases of five, from the spread on five tablets.
- **Controls:** the answer for another tablet, a mirrored answer, outlines without a network.
- **Leaks:** outlines and the fit come from the scan, the same for all networks.
- **Variants:** one.

## What must be done first

1. A recipe for MoGe-2, Depth Anything 3 and Depth Anything V2 Small. Today only Marigold V2 and V2 Large have one.
2. The program that lays a photo over a scan must be published.
3. A critic, then registration of the rule in a draft pull request.

## Changes to the rule

none

## Reviewers

None yet. The exploratory rounds had no critic before the count.

## Result

Not counted yet. What the exploratory rounds gave: [S6](../HYPOTHESES.md#s6) and [the page](https://zifter.github.io/hepi/depth-networks.html).

## Sources used

Marigold V2, Depth Anything V2, Depth Anything 3, MoGe-2, HeiCuBeDa, CDLI photos: [SOURCES.md](../SOURCES.md), [LITERATURE.md](../LITERATURE.md).
