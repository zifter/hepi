# Hypotheses

A catalogue of every question this project has tested, including the ones that failed.

A cuneiform tablet often survives as several pieces with different museum numbers. We look for pieces of **the same tablet** (a *join*) among tens of thousands of fragments. **We have not proven a single new join.** Pairs our search found that turned out to be real were already known to scholars.

## What works best

1. **Text search with seven more groups of clues** ([T7](hypotheses/T7/README.md)). On a held-out half, a known join is in the first ten results for 46.1% of queries, against 33.7% for the baseline: +0.124 [0.078; 0.168]. The first count gave +0.135; this is the second, after [a correction](traps/16-bar.md). The half was not untouched: T1 had used it a day before the first count. It finds candidates. It does not tell a join from a copy.

2. **An agent that reads the shortlist** ([T1](hypotheses/T1/README.md)). When the right piece is already among 50 candidates, an agent puts it first in 33 of 55 cases, against 16 of 55 for a trained simple model (p = 0.0009). About half of all queries never get that far.

3. **Handwriting measured on photos** ([H3](hypotheses/H3/README.md)). For different tablets of the same composition with no shared text, text alone is a coin toss (0.520). Adding writing and handwriting gives +0.159 [0.073; 0.243]. This is tuning data only, it missed our own target of 0.80, and it did not help on pairs that scholars had rejected ([K4](hypotheses/K4/README.md)).

## How to read this page

- **Join**: two pieces of one tablet, either touching (`+`) or with a gap between them (`(+)`). **Copy**: a different tablet with the same text. **Hard copy**: a different tablet of the same composition that shares no surviving text with the piece. **Stranger**: an unrelated tablet.
- **Top-10**: the share of queries whose true partner is among the first ten results.
- **Score** (0 to 1): how often a true join looks closer than a wrong pair. 0.5 is a coin toss, 1 is perfect. It is the [area under the ROC curve](LITERATURE.md#hanley1982meaning).
- **Triple**: three neighbouring signs. We use shared triples to measure shared text.
- Square brackets are 95% intervals. Most are resampled by tablet ([bootstrap](LITERATURE.md#efron1979bootstrap)).
- **Evidence** says how much a number can be trusted:
  - **Held-out**: data set aside in advance and scored with a frozen method.
  - **Fresh check**: new queries with the rule written first, though some tablets or methods may have been seen before.
  - **Tuning**: data also used to develop the method, even when cross-validated. Expect some optimism.
  - **Case work**: individual pairs examined by hand.
- **Verdicts**: *holds*, *fails*, *not proven* (the data cannot decide, or the planned check never happened), *closed* (we stopped, for the reason given).
- **Code** links point to files in this repository. *Code not published* means the script still lives in our working copy: the numbers cannot be checked from here yet. Ask for a script in a [pull request](CONTRIBUTING.md) if you need it.
- Later work sometimes corrected an earlier number. This page uses the later number and says so.

## Check an entry

Each entry has [a card](hypotheses/README.md) with its rule and, where possible, an anonymous table. `python verify.py <ID>` recounts the numbers and applies the rule. On 2026-12-25 we compared every verdict with its rule and changed five: T6, S1, S4 and K4 to *not proven*, H3 to *fails*; the entries say why. T3 changed to *holds* the same day, when its missing control was counted. After [an error in reading the text](traps/16-bar.md) was corrected, the entries that run from the open data were counted again: T6 went back to *fails*, K1 from *fails* to *not proven*. On 2026-12-26 an audit found four more tests that were too small to say *fails*, or whose rule answered another question: H2, H5, R2 and T12 are now *not proven*. Their conditions for *fails* were corrected after the results were known; no number changed. On 2026-12-27 R3 followed for the same reason and in the same way, the claim of C3 was narrowed to one photo, and K3 and K6 now say that their condition for *fails* came after the count. In H3 one side number comes out slightly different. "Closed" is a decision to stop, not an outcome of a rule.

## Summary

**[The summary table](hypotheses/SUMMARY.md)** has one row for each question: evidence, key result, verdict, and how far it can be checked. A program builds it from the cards, so nobody edits it by hand. How many hold and how many fail: `python tools/cards.py` counts them, and so does [the web page](https://zifter.github.io/hepi/#hypotheses).

*Holds* does not mean "ready to find joins". R1, R6, H1, H6, C4, S8, K2, I1 and G1 hold only within the limits given in their entries.

## Entries

The full entry of a question is `hypotheses/<ID>/README.md`, next to its card. **The list below is closed:** it keeps old links to this page working. Newer entries are only in the summary table and in [hypotheses/](hypotheses).

### Text

- <a id="t1"></a>[T1](hypotheses/T1/README.md). Can an agent pick the join from a list of 50 candidates?
- <a id="t2"></a>[T2](hypotheses/T2/README.md). Can an agent also say "there is no join here"?
- <a id="t3"></a>[T3](hypotheses/T3/README.md). Do combined text signals and a neural encoder improve search?
- <a id="t4"></a>[T4](hypotheses/T4/README.md). Does the layout of lines help?
- <a id="t5"></a>[T5](hypotheses/T5/README.md). Does it help if two pieces rank each other highly?
- <a id="t6"></a>[T6](hypotheses/T6/README.md). Does the place in the composition identify the partner?
- <a id="t7"></a>[T7](hypotheses/T7/README.md). Do seven more groups of clues beat the earlier search program?
- <a id="t8"></a>[T8](hypotheses/T8/README.md). Does retraining on more known joins help?
- <a id="t9"></a>[T9](hypotheses/T9/README.md). Does a whole-database search find new joins?
- <a id="t10"></a>[T10](hypotheses/T10/README.md). Is any of four other ways to pick pairs better?
- <a id="t11"></a>[T11](hypotheses/T11/README.md). Do newly published fragments join older ones?
- <a id="t12"></a>[T12](hypotheses/T12/README.md). Do newly published fragments join each other?
- <a id="t13"></a>[T13](hypotheses/T13/README.md). Does a search trained on Babylonian joins find joins in another language?

### Reading from photos

- <a id="r1"></a>[R1](hypotheses/R1/README.md). Can we search with automatic sign readings from photos?
- <a id="r2"></a>[R2](hypotheses/R2/README.md). Does training on automatic readings help?
- <a id="r3"></a>[R3](hypotheses/R3/README.md). Does a more accurate reading improve search?
- <a id="r4"></a>[R4](hypotheses/R4/README.md). Can a language model repair readings without the photo?
- <a id="r5"></a>[R5](hypotheses/R5/README.md). Are two readings better than one?
- <a id="r6"></a>[R6](hypotheses/R6/README.md). Does a rare-sign classifier help find copies?
- <a id="r7"></a>[R7](hypotheses/R7/README.md). Does the same classifier help find joins?
- <a id="r8"></a>[R8](hypotheses/R8/README.md). Can we mass-search the 68,937 fragments that have no text?

### Handwriting and wedges

- <a id="h1"></a>[H1](hypotheses/H1/README.md). Do letter size and handwriting separate joins from ordinary copies?
- <a id="h2"></a>[H2](hypotheses/H2/README.md). Can a large difference in sign width rule out a join?
- <a id="h3"></a>[H3](hypotheses/H3/README.md). Does handwriting separate joins from hard copies well enough to use?
- <a id="h4"></a>[H4](hypotheses/H4/README.md). Can a network learn the scribe's hand?
- <a id="h5"></a>[H5](hypotheses/H5/README.md). Does the width of identical words filter out copies?
- <a id="h6"></a>[H6](hypotheses/H6/README.md). Do wedge shapes identify a tablet in modern clay?
- <a id="h7"></a>[H7](hypotheses/H7/README.md). Do wedge shapes identify an ancient tablet?

### Clay and texture

- <a id="c1"></a>[C1](hypotheses/C1/README.md). Does clay colour help?
- <a id="c2"></a>[C2](hypotheses/C2/README.md). Does the material of the break help?
- <a id="c3"></a>[C3](hypotheses/C3/README.md). Does grey clay texture on photos help?
- <a id="c4"></a>[C4](hypotheses/C4/README.md). Does 3D surface relief identify a tablet?

### Shape and 3D

- <a id="s1"></a>[S1](hypotheses/S1/README.md). Can broken edges be matched on photos?
- <a id="s2"></a>[S2](hypotheses/S2/README.md). Do six photo views give enough 3D shape?
- <a id="s3"></a>[S3](hypotheses/S3/README.md). Would a precise scan settle a break?
- <a id="s4"></a>[S4](hypotheses/S4/README.md). Do approximate 3D models settle single pairs?
- <a id="s5"></a>[S5](hypotheses/S5/README.md). Do reed fibres of the stylus show whose tablet it is?
- <a id="s6"></a>[S6](hypotheses/S6/README.md). Which depth network restores the relief of a tablet best?
- <a id="s7"></a>[S7](hypotheses/S7/README.md). Are tablets from one spot of a dig alike in size?
- <a id="s8"></a>[S8](hypotheses/S8/README.md). Can one piece tell how large its tablet was?

### Copies against joins

- <a id="k1"></a>[K1](hypotheses/K1/README.md). Does text search rank joins above copies?
- <a id="k2"></a>[K2](hypotheses/K2/README.md). Does a lot of shared surviving text reveal a copy?
- <a id="k3"></a>[K3](hypotheses/K3/README.md). Can "the lines continue each other" be automated?
- <a id="k4"></a>[K4](hypotheses/K4/README.md). Do our tools agree with scholars' "not a join"?
- <a id="k5"></a>[K5](hypotheses/K5/README.md). Does a full dossier separate joins from hard copies?
- <a id="k6"></a>[K6](hypotheses/K6/README.md). Join, or another piece of the same composition?

### Checked pairs

- <a id="p1"></a>[P1](hypotheses/P1/README.md). Are foreign museum numbers on glued photos unrecorded joins?
- <a id="p2"></a>[P2](hypotheses/P2/README.md). Does a scholar's "possibly a join" predict one?
- <a id="p3"></a>[P3](hypotheses/P3/README.md). Four pairs we rejected
- <a id="p4"></a>[P4](hypotheses/P4/README.md). Are our own candidates joins?

### Naming the text

- <a id="i1"></a>[I1](hypotheses/I1/README.md). Can a program name the text and the line of a small literary piece?

### Filling gaps

- <a id="g1"></a>[G1](hypotheses/G1/README.md). Can copies fill a gap, and does the program know when it is right?

## Traps we fell into

If you test something here, check these first. Each trap is a file in [traps/](traps). **This list is closed too:** newer traps are only in that folder, so read all of it: `cat traps/*.md`.

1. <a id="trap-glued"></a>[The answer was in the photo](traps/01-glued.md)
2. [The leak filter measured against the wrong length](traps/02-leak-length.md)
3. <a id="trap-restored"></a>[Editors' restorations](traps/03-restored.md)
4. [Copies instead of joins](traps/04-copies.md)
5. [The number of views in a photo](traps/05-views.md)
6. <a id="trap-scale"></a>[Wrong scale](traps/06-scale.md)
7. [Two pieces under one number](traps/07-two-pieces.md)
8. [One tablet, two records](traps/08-two-records.md)
9. [The partner's text inside the record](traps/09-partner-text.md)
10. [Front measured against back](traps/10-front-and-back.md)
11. [Matching writing before checking the body](traps/11-body-first.md)
12. [Exploratory gains that vanish](traps/12-vanishing-gains.md)
13. [Incomplete labels](traps/13-labels.md)
14. [The same tablets in both halves](traps/14-both-halves.md)
15. [More correct signs need not mean better search](traps/15-more-signs.md)
16. <a id="trap-bar"></a>[A bar read as part of a sign](traps/16-bar.md)

## Data still untouched

The main held-out half is **spent**: it cannot confirm new improvements to text search. A new claim needs new joins that neither the models nor we have seen. Before scoring, write the rule, freeze the method and check the traps above.
