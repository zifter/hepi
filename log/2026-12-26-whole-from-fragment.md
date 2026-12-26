# The size of a tablet from one piece

- **Date:** 2026-12-26
- **Who:** @zifter, with an AI agent
- **Kind:** new test, S8
- **Track:** joins
- **Result against comparison:** on exact 3D scans the volume of a piece cuts the error in the size of the whole by 13.3% [10.9; 15.7] and in the place by 22.7% [20.1; 25.0], beyond the old edges. 176 held-out tablets, 2,112 pieces cut by a computer
- **Verdict:** holds, only on exact scans and for pieces cut by a computer
- **Next step:** real pieces of tablets whose size is known, with the old edges marked by a person

**Read this before using it.** Most of the help comes from the old edges, and only if they are marked without a mistake: with one side in ten named wrongly they make the size worse, 17.6% against 16.1%. The gain from the volume is fragile: with another model, counted afterwards, it is 8.5% for the size, below the 10% we asked for. With simulated errors of models made from photos it is 8.2% or 2.6%. For finding pieces of one tablet that do not touch we saw no use among tablets of the same format.

**New measure in `verify.py`:** `mean_drop`, by what share an average error is smaller than another. S8 needs it, no other card uses it.

**Source:** Mara, Hubert, 2019, "HeiCuBeDa Hilprecht - Heidelberg Cuneiform Benchmark Dataset for the Hilprecht Collection", [https://doi.org/10.11588/data/IE8CCN](https://doi.org/10.11588/data/IE8CCN), heiDATA, V2, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The tables of S8 are derived from it and are published under the same licence.
