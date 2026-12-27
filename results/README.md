# Results

Tables of numbers only: no texts, no photos, no fragment numbers.

| File | What | Rerun with the code published here |
| --- | --- | --- |
| [t7-heldout.csv](t7-heldout.csv) | [T7](../hypotheses/T7/README.md), [K1](../hypotheses/K1/README.md): search with seven more groups of clues, held-out half, 347 queries from 136 tablets, 127 of them with both a join and a copy | Yes, all numbers are the same |
| [t7-dev-half.csv](t7-dev-half.csv) | the same method checked on one half of the tuning half, 159 queries from 67 tablets | Yes, all numbers are the same |
| [plain-search.csv](plain-search.csv) | plain sign search, held-out half | Yes, all numbers are the same |
| [t1-agent.csv](t1-agent.csv) | [T1](../hypotheses/T1/README.md): the right piece in the first 1, 3 and 10 of 50, for 55 queries | In part. The two rivals were computed again. The agent was **not** asked again: we scored its stored answers |
| [depth-networks-outside.csv](depth-networks-outside.csv) | [S6](../hypotheses/S6/README.md): the three tablets counted outside the verdict, with the columns of [its table](../hypotheses/S6/data.csv) | No: photos must be asked from CDLI, and the table is written by a private program |
| [depth-networks-sizes.csv](depth-networks-sizes.csv) | [S6](../hypotheses/S6/README.md): the shorter side of each tablet, from the scan | From the scans |
| [depth-networks.csv](depth-networks.csv) | [S6](../hypotheses/S6/README.md), exploratory: five depth networks on 42 scans with drawn light, on 5 photos and on 8 other photos. `D`, `T` and `N` number the tablets of the three rounds | The networks and the measures: yes, with [depth_nets.py](../src/depth_nets.py) and [relief.py](../src/relief.py). Photos are laid over scans by [photo_on_scan.py](../src/photo_on_scan.py) |

One row per query or pair, for every entry with a saved table, is in [hypotheses/](../hypotheses/README.md).

- **Rows of the T7 tables:** *baseline* is our earlier trained program, not a plain search. *reciprocal* also asks whether the query is a good result for the candidate. *strict* is the method we stand by: it does not count restorations that a partner could have supplied. *all restorations* counts them all and is too good to be true. *no restorations* ignores them all.
- **Intervals** come from resampling whole tablets, not single queries.
- **"copy ranked above join"** is the share of queries where a known copy stands before the known join. Lower is better, and 0.5 is no better than a coin.
- **19 of the 617 answer pairs** in the held-out half have a leak: the catalogue entry of one piece names the other. Without them the strict top-10 was 0.458, counted before [an error in reading the text](../traps/16-bar.md) was corrected. The two T7 tables were counted again after that. This check was made with a script that is not published yet.

## Licence

`depth-networks.csv`, `depth-networks-outside.csv`, `depth-networks-sizes.csv`, [the table of S6](../hypotheses/S6/data.csv) and [the tables of S8](../hypotheses/S8) are derived from HeiCuBeDa (Mara, Hubert, 2019, "HeiCuBeDa Hilprecht - Heidelberg Cuneiform Benchmark Dataset for the Hilprecht Collection", [https://doi.org/10.11588/data/IE8CCN](https://doi.org/10.11588/data/IE8CCN), heiDATA, V2) and are published under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The other tables are derived from the eBL text snapshot ([SOURCES.md](../SOURCES.md#tier-1-start)). They are published under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), not under the MIT licence of the code. The same goes for the list of halves in [splits](../splits/heldout-sha256.txt). Please credit the electronic Babylonian Library and the authors of the snapshot.
