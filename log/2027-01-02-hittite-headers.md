# Some Hittite pieces had the name of another piece: T13, K6 and T14 counted again

- **Date:** 2027-01-02
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** joins
- **Result against comparison:** T13: 0.368 [0.321; 0.416], a gain of +0.067 (from +0.034 to +0.102) over simple search; published 0.374 and +0.070. K6: 0.717 [0.694; 0.739], a gain of +0.056 [0.040; 0.073]; published 0.718 and +0.057. T14: a gain of +0.144 [0.105; 0.184] over K6; published +0.143
- **Verdict:** none; the verdicts of the three entries stay
- **Next step:** use the corrected code for the 257 Hittite tablets still set aside; they were not used for this count

**What was wrong.** A TLHdig file of a joined tablet names its pieces in the heading and gives each a mark; every line then carries the mark of its piece. `header()` in [hit_read.py](../src/hit_read.py) paired names and marks wrongly when the heading was written in a less usual way. Of 24,131 documents:

- in 11, 29 pieces had the name of another piece of the heading. All 29 have their own name now. For 23 of them, in 8 documents, the heading alone shows the error; for the other 6 we needed the Concordance of Hittite tablets;
- in 27, 39 pieces had no name and have one now. An earlier count with other code found 22 in 21 documents; it did not read some unusual marks. 27 marks of 4,963 still have no name.

The signs and their marks were read correctly. But names decide which files show the same piece and which pieces belong to one tablet, so some pieces stood in the search twice and a few joins were missing. [hit_pieces.py](../src/hit_pieces.py) now also uses the other numbers in a heading for this. [A test](../tests/test_hit_read.py) with made-up headings fails on the old code.

**From open data, with the code of this repository** (`verify.py --full` runs the same steps). The old code gave the published numbers again, so the differences come from the correction:

| | published | corrected |
| --- | --- | --- |
| Pieces in the search | 21,141 | 21,122 |
| T13: queries, tablets | 748, 283 | 741, 283 |
| T13: trained on Babylonian joins, top-10 | 0.374 | 0.368 |
| T13: gain over simple search | +0.070 | +0.067 |
| T13: gain over shared triples | +0.093 | +0.090 |
| T13: control, only queries shuffled (limit 0.10) | 0.169 | 0.165 |
| T13: control, every piece shuffled (limit 0.10) | 0.067 | 0.052 |
| T13: control, partner of another tablet | 0.002 | 0.007 |
| K6: queries, tablets | 1,192, 435 | 1,189, 435 |
| K6: join above the rival (target 0.80) | 0.718 | 0.717 |
| K6: gain over the search of T13 | +0.057 | +0.056 |

**On our private files,** where the first counts were made, a first session counted and a second ran its code again with the same result: T13 0.387 before and after, the gain +0.083 before and +0.085 after; K6 0.717 and +0.055 before and after.

**T14.** The model was not asked again. In one of the 284 lists a piece counted as wrong belongs to the same tablet. Without that list the gain is +0.144 over K6 and +0.193 [0.153; 0.234] over T13. This keeps the old scores of K6 and T13, so we also computed both again on the corrected names, for all 284 lists: right first in 144 lists with the model, 70 with K6 and 48 with T13; a gain of +0.147 [0.109; 0.187] and +0.195 [0.155; 0.236]. Without every list that holds any piece touched by the error, 249 lists are left and the gain over K6 is +0.136 [0.098; 0.176]. In the later run of 237 lists one of the 27 wrong answers of the model alone is a piece of the same tablet; the entry already told of one such answer. `verify.py` cannot recount this paragraph: the published tables hold no tablet numbers.

**What the correction does not settle.** One number may be written for a piece in two files. CHDS 5.23 stands in the headings of KUB 2.13+ and KUB 26.2+; the search now keeps it once, and two tuning queries are gone. KUB 36.98 and KUB 19.6+ with KBo 19.73a+ are no longer asked about, because the copies that we keep stand in different files.

**What stays as it was.** The numbers on the pages, the saved tables and the verdicts are those of the first reading; each entry has a note with the new numbers. The four pairs in [candidates/](../candidates/README.md) are not touched by the error.
