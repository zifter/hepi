# Which depth network restores the relief of a tablet best

Status: counted once on 2026-12-26, *holds*; a verifier said "go"

The rule is in the card, where a script can check it: [hypotheses/S6/card.json](../hypotheses/S6/card.json). A critic read it, it was corrected, and the critic said "go" on 2026-12-26. It was registered in [a public draft pull request](https://github.com/zifter/hepi/pull/17) before any network ran on the new tablets.

## Rule, written before counting

- **Card:** `hypotheses/S6/card.json`
- **Hypothesis:** on new tablets the fine relief, mostly the signs, by Marigold V2 with our recipe is closer to the 3D scan than by each of four networks with the same family of recipes (MoGe-2, Depth Anything V2 Large, V2 Small, Depth Anything 3), and its shape is not worse than that of MoGe-2 by more than 0.05 mm. **H0:** for at least one of the four the average difference "Marigold V2 minus it" is not above zero.
- **Track:** reassemble.
- **Question:** which network should turn photos into 3D models?
- **Closest earlier test:** [S2](../HYPOTHESES.md#s2), which asked whether a break can be matched from photos. Here only the front and its signs count.
- **Data:** tier 4, HeiCuBeDa, and photos from CDLI. 45 new tablets.
- **Already seen:** tuning on HS 768, 785, 810, 796, 788. Exploratory final on HS 798, 827, 907, 916, 917, 929, 811, 911; HS 898 was left out before the count because photo and scan did not fit (0.31, the limit is 0.6). A test before that used HS 831, 776, 819, 783, 920, 809, 897, 904; HS 872 was left out (0.52), HS 963 and 880 were prepared and not counted. 42 scans with drawn light. None of these may be used again.
- **The number that decides:** correlation of the fine relief (height minus its blur of 1.5 mm, at least 2 mm from the edge) with the scan, Marigold V2 minus MoGe-2, average over tablets.
- **What differs:** the network. The recipe is the same; its two numbers were chosen for every network from the same 27 pairs on the same five tuning tablets (`SETTINGS["equal"]` in [relief.py](../src/relief.py)). Marigold V2 and MoGe-2 give two outputs, so they had 54 tries.
- **Sizes:** 5 networks, 5 tuning tablets, 45 test tablets. We train nothing.
- **Success if:** the lower end of the interval is above 0 against each of the four, the right tablet beats another one by more than 0.3, and the shape is not worse than that of MoGe-2 by 0.05 mm or more.
- **Failure if:** the upper end of the interval is below 0.02 against at least one of the four. This is checked first: an interval above zero that ends below 0.02 is a failure, there is a difference, but smaller than what matters. Anything between is *not proven*. "Holds" means "ahead", not "ahead by at least 0.02"; that we write only if the lower end is above 0.02.
- **Who counts:** scans of HeiCuBeDa with a CDLI number, shorter side of the front at least 3 cm, file up to 400 MB, none used before: 423. Sorted by number, drawn by lot with the seed 0. Whether a photo exists turns out in that order. Taken if photo and scan fit by 0.6 or better ([photo_on_scan.py](../src/photo_on_scan.py)), until there are 45. An agent looked at the fits; a wrong one could be left out only before the networks run. [The list](#the-tablets) is fixed: no tablet is replaced, and if a network gives no answer, we repair the run.
- **What this test can detect:** from the spread on the eight tablets, 0.031, a true difference of 0.02 against MoGe-2 is seen in 99% of cases, 0.013 in 83%. That spread is itself uncertain, 0.020 to 0.062; at 0.062 a difference of 0.02 is seen in 60%. If the shapes are equal, the condition on the shape is met in 91%.
- **Controls:** the answer for another tablet, which mostly catches mixed-up files; a mirrored answer; outlines without a network; brightness instead of a network.
- **Beside the verdict:** the error of the shape and the depth of the relief for all five; the scan before cleaning; small tablets against large ones; the raw outputs without our recipe. We write "the network is more exact" only if without the recipe the interval of "Marigold V2 minus MoGe-2" is above zero too; otherwise "Marigold V2 with our recipe".
- **Resolution:** we compare the networks at these settings: V2 Small 518 pixels on the long side, V2 Large and Depth Anything 3 1036, Marigold V2 1024, MoGe-2 1036 at the input and 3600 tokens inside, about 840 x 840. Nothing follows about V2 Small at 1036.
- **Which program decides:** only `verify.py`, from `data.csv`. The table is written by a fixed program from one count; on the eight tablets it gave the same numbers as [relief.py](../src/relief.py).
- **Leaks:** outlines and the fit come from the scan, the same for all networks. Whether the networks have seen photos of CDLI or scans of HeiCuBeDa is unknown.
- **Whom it speaks about:** tablets of the Hilprecht Collection from 3 cm with a CDLI photo that fits the scan. The limit of 0.6 also drops tablets whose photo fits: broken, worn, or with a large empty field (three of the four that it dropped).
- **Variants:** one.

## The tablets

Fixed on 2026-12-26, before any network ran on them. The lot was followed for 59 tablets: 10 have no photo at CDLI, 4 fit below 0.6, 45 are taken. Their fit is 0.635 to 0.87.

HS 1113, 1095, 1067, 1165, 803, 921, 861, 1318, 1176, 1254, 1111, 804, 850, 1316, 931, 838, 1084, 905, 1097, 1046, 928, 1065, 1188, 862, 1138, 1288, 1240, 1155, 1193, 1099, 763, 854, 1007, 841, 857, 1087, 1224, 964, 889, 1199, 1311, 882, 1249, 1291, 1175.

**Outside the verdict, in rows of their own:** every tablet below the limit whose photo lies rightly on the scan by eye: HS 1029 (0.531), 1038 (0.509) and 1259 (0.534). The fourth, HS 801 (0.063), lies wrongly and is not counted.

The counting program is not in this repository. These checksums (SHA-256) show later that nothing was changed. `freeze.json` holds 115 checksums: the lists, the log of the lot, the 96 files that go in and the 16 programs and tables that the count depends on; the counting program compares them before and after the count. `weights.json` holds the checksums of the weights of the networks; their revisions are those in [depth_nets.py](../src/depth_nets.py); `many.json` holds the two numbers of each recipe, the same as `SETTINGS["equal"]` in [relief.py](../src/relief.py).

    a6154fce0a2dcc8fc59a1b0a182fc4b1de0741f82dbb504766f71ff9ed8168f2  list.json
    316514aead70de92aa5362e59461bc068eaef3fd5f0e51fe4c6f7521c6813ab7  extra.json
    a03c3cae6891934503fd41313f95bd00e16d3785abfb6aa951ea54beb9cd3ced  freeze.json
    23fc670dcc3a9284121f1d669003559fbc533431f62fc2c91cb78424193da75c  many30.py
    bdafad90ee474a21f5e5a3ecfe2fb93631f21183ac575e23f68124390965bb70  many.py
    9cf96f789d84dc638b14a39f06ef95b5ccf066d7ffa8298a510bf2987a01738d  many.json
    7acb3577cc92d358cbad854d7e2393d386b8a4429e22db7d76350a4272299f8e  weights.json

## What must be done first

1. The card without numbers in a draft pull request, and its registration.
2. The networks run, the count is done once, `data.csv` is written, `verify.py` gives the verdict, and a verifier checks it.

## What each outcome will change

| Outcome | What we recommend |
| --- | --- |
| holds | Marigold V2 for models from photos, V2 Large for drafts |
| signs hold, shape not | Marigold V2 for the signs; no promise about the shape. We write: "ahead by the signs; that the shape is not worse is not proven" |
| fails, and the interval includes 0 or lies between 0 and 0.02 | "by the signs not better than" and the name of each network against which it failed; between these choose by licence, size and time. A failure against one does not make all equal |
| a rival is ahead (its interval ends below 0) | that rival, where its licence allows it; for commercial work Marigold V2, Depth Anything 3 and V2 Small remain |
| not proven | "Marigold V2 by our search, not confirmed" |

## Changes to the rule

All on 2026-12-26, after a critic (Claude Opus 5.6) and before any network ran on the new tablets: the shape is now a part of the hypothesis; failure is checked against all four networks, not only MoGe-2; 45 tablets instead of 30; the difference without our recipe decides which words we may use.

## Reviewers

The critic (Claude Opus 5.6, 2026-12-26) asked for eleven changes, read the corrected rule and the list, and said "go". The code reviewer (Claude Opus 5.6, 2026-12-26) said "go" on one condition: the programs and the recipes must be fixed by checksums too. That is done. The verifier (Claude Opus 5.6, 2026-12-26) repeated the numbers from the table and from the answers of the networks with their own code and said "go"; the words were corrected. The exploratory rounds had no critic before the count.

## Result

Holds, by `verify.py`. Signs, Marigold V2 minus MoGe-2 +0.048 [0.035; 0.062], minus V2 Large +0.069 [0.050; 0.088], minus Depth Anything 3 +0.103 [0.086; 0.119], minus V2 Small +0.143 [0.116; 0.170]. Shape against MoGe-2 −0.128 [−0.229; −0.051] mm. The right tablet minus another one +0.660 [0.628; 0.689]. Without the recipe +0.047 [0.022; 0.086]; the measure is wrong on HS 1084, corrected after the count +0.028 [0.019; 0.038]. The draft pull request was opened at 12:36 UTC, the networks started at 12:46, the count ended at 12:56. The checksums were the same before and after; no tablet was replaced, no run was repaired. By the table above we recommend Marigold V2 for models from photos and V2 Large for drafts. Everything else: [S6](../HYPOTHESES.md#s6) and [the page](https://zifter.github.io/hepi/depth-networks.html).

## Sources used

Marigold V2, Depth Anything V2, Depth Anything 3, MoGe-2, HeiCuBeDa, CDLI photos: [SOURCES.md](../SOURCES.md), [LITERATURE.md](../LITERATURE.md).
