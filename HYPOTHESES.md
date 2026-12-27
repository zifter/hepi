# Hypotheses

A catalogue of every question this project has tested, including the ones that failed.

A cuneiform tablet often survives as several pieces with different museum numbers. We look for pieces of **the same tablet** (a *join*) among tens of thousands of fragments. **We have not proven a single new join.** Pairs our search found that turned out to be real were already known to scholars.

**Counts:** 52 entries: 14 holds, 11 fails, 21 not proven, 6 closed.

## What works best

1. **Text search with seven more groups of clues** ([T7](#t7)). On a held-out half, a known join is in the first ten results for 46.1% of queries, against 33.7% for the baseline: +0.124 [0.078; 0.168]. The first count gave +0.135; this is the second, after [a correction](#trap-bar). The half was not untouched: T1 had used it a day before the first count. It finds candidates. It does not tell a join from a copy.
2. **An agent that reads the shortlist** ([T1](#t1)). When the right piece is already among 50 candidates, an agent puts it first in 33 of 55 cases, against 16 of 55 for a trained simple model (p = 0.0009). About half of all queries never get that far.
3. **Handwriting measured on photos** ([H3](#h3)). For different tablets of the same composition with no shared text, text alone is a coin toss (0.520). Adding writing and handwriting gives +0.159 [0.073; 0.243]. This is tuning data only, it missed our own target of 0.80, and it did not help on pairs that scholars had rejected ([K4](#k4)).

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

Each entry has [a card](hypotheses/README.md) with its rule and, where possible, an anonymous table. `python verify.py <ID>` recounts the numbers and applies the rule. On 2026-12-25 we compared every verdict with its rule and changed five: T6, S1, S4 and K4 to *not proven*, H3 to *fails*; the entries say why. T3 changed to *holds* the same day, when its missing control was counted. After [an error in reading the text](#trap-bar) was corrected, the entries that run from the open data were counted again: T6 went back to *fails*, K1 from *fails* to *not proven*. On 2026-12-26 an audit found four more tests that were too small to say *fails*, or whose rule answered another question: H2, H5, R2 and T12 are now *not proven*. Their conditions for *fails* were corrected after the results were known; no number changed. On 2026-12-27 R3 followed for the same reason and in the same way, the claim of C3 was narrowed to one photo, and K3 and K6 now say that their condition for *fails* came after the count. In H3 one side number comes out slightly different. "Closed" is a decision to stop, not an outcome of a rule.

## Summary

| ID | Question | Evidence | Key result | Verdict |
| --- | --- | --- | --- | --- |
| [T1](#t1) | Can an agent pick the join from 50 candidates? | Held-out | 33/55 first, simple model 16/55 | holds |
| [T2](#t2) | Can an agent also say "no join here"? | Tuning | 16/28 right, 5/28 false alarms | not proven |
| [T3](#t3) | Do combined text signals and a neural encoder improve search? | Tuning | top-50 +0.135, and +0.232 without restorations; the encoder adds nothing there | holds |
| [T4](#t4) | Does line layout help? | Tuning | +0.056, then +0.007 without restorations | fails |
| [T5](#t5) | Does it help if two pieces rank each other highly? | Tuning, then held-out side number | +0.056 on tuning, +0.046 held-out | not proven |
| [T6](#t6) | Does the place in the composition identify the partner? | Tuning | right shift 0.33, older method 0.38 | fails |
| [T7](#t7) | Do seven more groups of clues beat the earlier search program? | Held-out | top-10 +0.124 [0.078; 0.168] | holds |
| [T8](#t8) | Does retraining on more known joins help? | Tuning | +0.046 [0.009; 0.088] | not proven |
| [T9](#t9) | Does a whole-database search find new joins? | Fresh check | 3 confirmed, all already known | not proven |
| [T10](#t10) | Is any of four other ways to pick pairs better? | Fresh check | 1 confirmed of 159, already known | fails |
| [T11](#t11) | Do newly published fragments join older ones? | Case work | 17 pairs passed, 0 joins | closed |
| [T12](#t12) | Do newly published fragments join each other? | Case work | 619 pairs in three lists, 0 confirmed joins | not proven |
| [T13](#t13) | Does a search trained on Babylonian joins find joins in another language? | Held-out | top-10 0.374 against 0.303; a control fails by the first rule | not proven |
| [R1](#r1) | Can we search with automatic sign readings from photos? | Tuning | top-10 0.146, wrong reading 0.009 | holds |
| [R2](#r2) | Does training on automatic readings help? | Tuning | +0.021 [−0.011; 0.054] | not proven |
| [R3](#r3) | Does a more accurate reading improve search? | Fresh check | +0.005 [−0.052; 0.064] | not proven |
| [R4](#r4) | Can a language model repair readings without the photo? | Fresh check | +0.011 [−0.019; 0.040] | fails |
| [R5](#r5) | Are two readings better than one? | Fresh check | +0.062 exploratory, then +0.004 | fails |
| [R6](#r6) | Does a rare-sign classifier help find copies? | Tuning | top-10 0.553 → 0.641 | holds |
| [R7](#r7) | Does the same classifier help find joins? | Fresh check | +0.135, then 0.000 without the leak | closed |
| [R8](#r8) | Can we mass-search fragments that have no text? | Tuning | about 7% right in the top 1% | closed |
| [H1](#h1) | Do letter size and handwriting separate joins from ordinary copies? | Tuning | 0.694 [0.62; 0.76] | holds |
| [H2](#h2) | Can a large difference in sign width rule out a join? | Tuning | rejects 7.7% of real joins | not proven |
| [H3](#h3) | Does handwriting separate joins from hard copies well enough to use? | Tuning | 0.704 [0.63; 0.77]: a real difference, target 0.80 missed | fails |
| [H4](#h4) | Can a network learn the scribe's hand? | Tuning | 0.732, shuffled labels 0.731 | not proven |
| [H5](#h5) | Does the width of identical words filter out copies? | Held-out | loses 7.0% of joins, limit 5% | not proven |
| [H6](#h6) | Do wedge shapes identify a tablet in modern clay? | Tuning | 0.876 [0.82; 0.93] | holds |
| [H7](#h7) | Do wedge shapes identify an ancient tablet? | Tuning | 0.820, rejected marks 0.717 | not proven |
| [C1](#c1) | Does clay colour help? | Tuning | nothing added; joins can differ in colour | fails |
| [C2](#c2) | Does the material of the break help? | Tuning | +0.016 [−0.009; 0.041] | not proven |
| [C3](#c3) | Does grey clay texture on photos help? | Held-out | on one photo 0.629, noise and sharpness alone 0.722 | closed |
| [C4](#c4) | Does 3D surface relief identify a tablet? | Held-out | 0.715, scanner noise 0.523 | holds |
| [S1](#s1) | Can broken edges be matched on photos? | Tuning | 0.483 [0.33; 0.63] | not proven |
| [S2](#s2) | Do six photo views give enough 3D shape? | Tuning | error 0.66–0.73 mm on broken edges, 0.2–0.3 needed | fails |
| [S3](#s3) | Would a precise scan settle a break? | Simulation | 0.904 at 0.3 mm error | not proven |
| [S4](#s4) | Do approximate 3D models settle single pairs? | Tuning | 0.53 [0.38; 0.69] | not proven |
| [S5](#s5) | Do reed fibres of the stylus show whose tablet it is, on the 3D scans we have? | Held-out | left face 0.627, right face 0.619 | fails |
| [S6](#s6) | Which depth network restores the relief of a tablet best? | Fresh check | signs +0.048 [0.035; 0.062] against the next best, MoGe-2 | holds |
| [S7](#s7) | Are tablets from one spot of a dig alike in size? | Held-out | 0.576 [0.543; 0.610], a weak link, not enough to name the place | holds |
| [S8](#s8) | Can one piece tell how large its tablet was? | Held-out | on exact scans the volume cuts the size error by 13.3% [10.9; 15.7]; too little on scans spoiled like photo models | holds |
| [K1](#k1) | Does text search rank joins above copies? | Held-out | copy ranked higher in 53.5% | not proven |
| [K2](#k2) | Does shared surviving text reveal a copy? | Tuning | 0.858; 0.577 when nothing is shared | holds |
| [K3](#k3) | Can "the lines continue each other" be automated? | Tuning | soft rule keeps 42% of touching joins, strict rule 9.5% | fails |
| [K4](#k4) | Do our tools agree with scholars' "not a join"? | Tuning | 0.651, piece size alone 0.650 | not proven |
| [K5](#k5) | Does a full dossier separate joins from hard copies? | Case work | handwriting found 2 of 4 joins | not proven |
| [K6](#k6) | Join, or another piece of the same composition? | Tuning | 0.718 right, a coin toss is 0.5, we needed 0.80 | fails |
| [P1](#p1) | Are foreign museum numbers on photos unrecorded joins? | Case work | 62 numbers, no new join | closed |
| [P2](#p2) | Does a scholar's "possibly a join" predict one? | Tuning | 69 of 249 are joined today | not proven |
| [P3](#p3) | Four promising pairs | Case work | all four rejected | closed |
| [P4](#p4) | Are our own candidates joins? | Case work | 21 candidates, none proven | not proven |
| [I1](#i1) | Can a program name the text and the line of a small literary piece? | Held-out | CDLI 90.3%, older measure 82.8%; eBL not proven | holds |
| [G1](#g1) | Can copies of a text fill a gap, and can the program tell when it is right? | Held-out | 32.5% right; the sure ninth of the answers 95.9% | holds |

*Holds* does not mean "ready to find joins". R1, R6, H1, H6, C4, S8, K2, I1 and G1 hold only within the limits given in their entries.

---

## Text

<a id="t1"></a>
### T1. Can an agent pick the join from a list of 50 candidates?

- **Compared:** 55 queries, one per tablet group, each with the true partner among 50 candidates. Agent (Opus) against a [logistic regression](LITERATURE.md#cox1958regression) trained on tuning data and plain sign search.
- **Result (held-out):** first place 33, 16 and 11 of 55. Against the regression the agent won 21 and lost 4, p = 0.0009 ([McNemar's test](LITERATURE.md#mcnemar1947note), exact). Top-10: 53 against 47, p = 0.07, not proven.
- **Control:** with editors' restorations removed, 34 of 55. Asked from memory, the model named the fragment's own number once in 55 and the partner once in 55.
- **Verdict: holds**, for this narrow task.
- **Weak point:** the true partner reaches the top 50 in only 49% of cases (243 queries). The agent was told a partner exists. Its confidence is too high: at a stated 0.8 or more, 23 of 34 were right.
- **Code:** [agent.py](src/agent.py), [stress.py](src/stress.py), [score.py](src/score.py), [rerank_simple.py](src/rerank_simple.py).

<a id="t2"></a>
### T2. Can an agent also say "there is no join here"?

- **Compared:** 28 queries, each shown once with the partner in the list and once without.
- **Result (tuning):** at threshold 0.5, 16/28 correct, 5/28 wrong piece, 5/28 false alarms when no partner was present. At 0.9: 8, 4 and 2. Separation score 0.826; no interval was recorded.
- **Control:** the same query without its partner.
- **Verdict: not proven.** The threshold was never checked on held-out data.
- **Weak point:** very small sample.
- **Code:** not published.

<a id="t3"></a>
### T3. Do combined text signals and a neural encoder improve search?

- **Compared:** 237 queries. Sign search alone, a combination of signals, and the combination plus an encoder trained with a [contrastive goal](LITERATURE.md#oord2018representation).
- **Result (tuning):** top-50 0.582, 0.696 and 0.717. Everything together over sign search +0.135 [0.087; 0.188], the combination alone +0.114 [0.064; 0.165]. The encoder alone was weaker than plain search (0.392) and adds +0.021 [0.000; 0.043] to the combination.
- **Control:** the same on surviving signs only, with an encoder trained without restored signs. Sign search falls to 0.350, everything together to 0.582: **+0.232** [0.162; 0.303]. The combination alone gives +0.219 [0.153; 0.286], the encoder adds +0.013 [−0.013; 0.042]. All cross-validated by tablet group.
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Both encoders were trained again. Was, on surviving signs only: +0.215 [0.146; 0.285]. The main number is the same.
- **Verdict: holds.** **Verdict changed on 2026-12-25**, was "not proven": the control had never been run. The rule was fixed before the control was counted, but after the main number was known. It judges everything together: the gain belongs to the combined signals. We see no use for the encoder.
- **Weak point:** the signals were chosen on these same queries. [T7](#t7) is the test on held-out tablets.
- **Code:** [combine.py](src/combine.py), [encoder.py](src/encoder.py).

<a id="t4"></a>
### T4. Does the layout of lines help?

- **Compared:** 237 queries, combined search with and without line layout, 6 variants tried.
- **Result (tuning):** first place +0.056 [0.026; 0.090].
- **Control:** the same test on surviving signs only: +0.007 [−0.004; 0.019].
- **Order of the features:** the first count of all gave +0.055 and 0.000 [−0.010; 0.011], from the same features. The order in which the model got them was not written down, and it matters a little: five other orders gave 0.008 to 0.011, before the text was corrected.
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: +0.052 [0.023; 0.080], and +0.013 [0.000; 0.025] on surviving signs.
- **Verdict: fails.** Whatever is left without restored signs is at most half of the 0.05 that would matter.
- **Weak point:** see [restored text](#trap-restored). The features were chosen on these same queries.
- **Code:** [layout.py](src/layout.py), [combine.py](src/combine.py).

<a id="t5"></a>
### T5. Does it help if two pieces rank each other highly?

- **Compared:** baseline against baseline plus reciprocity, with copies left among the candidates.
- **Result:** tuning, 324 queries: top-10 +0.056 [0.025; 0.088], but on newly added queries only +0.021 [−0.006; 0.051]. Held-out, 347 queries: 0.337 → 0.383, +0.046 [0.009; 0.082].
- **Repeated:** the tuning numbers come from the published code. The first script gave the same gain, and +0.021 on the new queries.
- **Control:** old and new queries reported separately. An earlier +0.085 was inflated by choosing the feature on the same data.
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: +0.050 [0.019; 0.082], new queries +0.019 [−0.009; 0.050], held-out +0.046.
- **Verdict: not proven** as a claim of its own. The held-out number is encouraging, but the written rule named it a side number.
- **Weak point:** in the held-out half the gain comes from touching joins, not from joins with a gap.
- **Code:** [reciprocal.py](src/reciprocal.py) for the tuning half; the `reciprocal` set in [final.py](src/final.py) for the held-out half.

<a id="t6"></a>
### T6. Does the place in the composition identify the partner?

- **Compared:** the predicted line shift between two pieces on 40 real joins, and "physically impossible" rules.
- **Result (tuning):** right shift 0.325 [0.167; 0.488], against 0.375 for the older method. The physical rules scored 0.696 and lowered top-10 by 0.008.
- **Control:** random shifts scored 0.603 on the physical rules.
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: 14 of 40 right, a difference of −0.025 [−0.171; 0.119]. Now 13 of 40: one join decided the verdict. With other random draws of the interval, 489 of 500 give *fails* and 11 *not proven*. A larger test is still needed.
- **Verdict: fails**, by a hair. **Verdict changed twice on 2026-12-25**: from "fails" to "not proven", when it was compared with its rule, and back after the recount. The difference is −0.050 [−0.186; 0.081]; the rule says *fails* when the upper end is below 0.10.
- **Repeated:** rewritten for this repository and run from the open data, both methods first gave the same as before, 14 and 15 of 40. The physical rules are not part of that code.
- **Weak point:** few joins with a known shift.
- **Code:** [shift.py](src/shift.py), [place.py](src/place.py).

<a id="t7"></a>
### T7. Do seven more groups of clues beat the earlier search program?

- **Compared:** 347 queries from 136 groups. The "strict" model counts a restored sign only if it survives in at least two unrelated pieces.
- **Result (held-out):** top-10 0.337 → 0.461 [0.392; 0.532], +0.124 [0.078; 0.168]. Using no restorations at all: +0.075 [0.036; 0.117].
- **Control:** rule and model checksum were committed before the half was opened. The tuning result was similar (0.465).
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: 0.473 [0.398; 0.544], a gain of +0.135 [0.086; 0.184], in the first T7 run on that half. T1 had already used the same half on 2026-12-22, a day earlier, so we were wrong to say here that nobody had opened it. Now the model is trained again on the corrected text and that half is counted a second time. Nothing else was changed or chosen. A fresh confirmation needs new joins.
- **Verdict: holds.** This is our strongest result.
- **Correction:** 19 of 617 earlier pairs turned out to have the partner's text in the record. Without them, top-10 is 0.458 and the gain is +0.142 [0.095; 0.190], counted before the error below was corrected.
- **Weak point:** it does not separate copies ([K1](#k1)). We expected 349 queries and got 347; the difference was never explained. The queries of T1 came from the same half. That half is now spent.
- **Code:** [final.py](src/final.py), [feats.py](src/feats.py), [strict.py](src/strict.py); how to run it: [README](README.md#reproduce-the-best-result); numbers: [results](results/README.md).

<a id="t8"></a>
### T8. Does retraining on more known joins help?

- **Compared:** previous and retrained model on 328 queries from 136 tablets.
- **Result (tuning, nested):** touching joins, top-10 0.482 → 0.527 [0.452; 0.597], +0.046 [0.009; 0.088]. Joins with a gap: +0.022 [−0.014; 0.061].
- **Control:** separating the causes. New examples alone gave +0.003 [−0.022; 0.031]; the gain came from larger [boosted decision trees](LITERATURE.md#friedman2001greedy).
- **Verdict: not proven.** The planned independent check could not run: of 109 downloaded pieces, 108 had no text and the last one leaked.
- **Weak point:** cross-validation only.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="t9"></a>
### T9. Does a whole-database search find new joins?

- **Compared:** 19,943 queries and 154,638 pairs. The order of 60 + 30 pairs was frozen before asking the eBL site.
- **Result (fresh check):** the site confirmed 3 pairs missing from our labels. Scholars already knew all three. Of the main 60, one was confirmed.
- **Control:** calibration where a join is known to exist: 5 of 21 right at p ≥ 0.2, 0.24 [0.11; 0.45]. For new pairs it is probably lower.
- **Verdict: not proven.** The search finds real joins, but no new one.
- **Weak point:** a pair the site does not list may still be a join. Only 21 pairs were examined closely.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="t10"></a>
### T10. Is any of four other ways to pick pairs better?

- **Compared:** (A) lines that interlock on a third manuscript, (B) search against an assembled tablet, (C) mutual first places, (D) filling a gap in a tablet.
- **Result (fresh check):** confirmed 0/39, 0/40, 1/40 and 0/40. The one hit was already known to the site.
- **Control:** 40 pairs with a random partner from the same composition: 0/40.
- **Verdict: fails** to show an advantage.
- **Weak point:** this test cannot see a difference of a few percent.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="t11"></a>
### T11. Do newly published fragments join older ones?

- **Compared:** 15,635 fragments absent from the 2023 snapshot against its 23,288.
- **Result (case work):** 17 pairs passed the threshold; none is a join.
- **Control:** a known partner reached the top 10 for 65–67% of new pieces (n = 46–51), a wrong one for 0.4%. The new records do not mark restored signs; that costs −0.084 [−0.124; −0.046] in top-10 (513 queries).
- **Verdict: closed**, no good new pairs.
- **Weak point:** at the last count, 55 of 150 full records had not been downloaded.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="t12"></a>
### T12. Do newly published fragments join each other?

- **Compared:** the same 15,635 fragments among themselves, in three lists of 60, 158 and 407 pairs. In the third, six pairs could not be counted because a record was not available, and 93 were read by eye.
- **Result (case work):** 0 confirmed joins in 619 pairs, at most 0.006 at the upper end. One pair of the third list reached the photos and was rejected there. Four candidates of the first list are counted in [P4](#p4).
- **Control:** 7 of 12 known new–new joins reached the top 10. For 596 older pieces in the same format: 78% [73; 82].
- **Verdict: not proven.** **Verdict changed twice**: on 2026-12-25 from "not proven" to "fails", when the third list was finished, and back on 2026-12-26. The old rule asked whether at least 2 pairs in 100 are joins. That speaks about the lists, not about the fragments, and the control of the search was not passed.
- **Weak point:** the soft rule that chose literary pairs for reading loses about 40% of touching joins, and nobody has measured it on archival documents. The control is almost all from Kuyunjik (Nineveh), the third list mostly is not. The first-batch numbers were not recounted independently.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="t13"></a>
### T13. Does a search trained on Babylonian joins find joins in another language?

- **Compared:** 748 queries from 283 joined Hittite tablets among 21,141 pieces (TLHdig 0.4). The search of [T7](#t7) sees places in lists and how rare a run of signs is, never the words. Signs in `[ ]` and lines that run over two pieces were left out. The rule was written before counting, in private notes.
- **Result (held-out), top-10, every tablet counted once:** trained on Babylonian joins 0.374 [0.323; 0.423], simple search 0.303 [0.257; 0.350], shared triples 0.280 [0.236; 0.326]. Gain +0.070 [0.035; 0.104] over simple search, +0.093 [0.055; 0.129] over triples. Trained on Hittite joins: 0.384 [0.332; 0.434], not clearly better (+0.011 [−0.017; 0.041]).
- **Control that failed:** with the signs of the queries shuffled, the search should stay below 0.10. It reached 0.169 [0.132; 0.209].
- **The same control, corrected:** only the queries had been shuffled, and among whole texts they found each other. With every piece shuffled: 0.067 [0.045; 0.093], under the same limit. This version was written after the first numbers and before this count.
- **Other controls:** partner of another tablet 0.002 [0.000; 0.006]. Real joins minus whole tablets cut by the computer: +0.050 [−0.014; 0.113].
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: 0.385 [0.334; 0.434], a gain of +0.082 [0.046; 0.116]. The Hittite texts are read by other code and did not change; the search was trained again on the corrected Babylonian text. This is a second count on the held-out part, with nothing else changed or chosen. Both verdicts stay.
- **Verdict by the first rule: not proven.** By the corrected rule, which does not replace the first: holds. Exploratory either way.
- **Weak point:** the pieces were edited after they had been joined. A cut tablet has the same leak, so the cuts cannot rule it out. Only 15 tablets were edited in pieces before the join.
- **Not used:** 257 more joined tablets are set aside for one later test.
- **Code:** `python verify.py T13 --full`, from two open files. The first count, with joins that we cannot pass on in the training set, gave 0.387 against 0.303, and 0.167 for the failed control.

## Reading from photos

<a id="r1"></a>
### R1. Can we search with automatic sign readings from photos?

- **Compared:** 282 queries from 245 tablets. The query text was replaced by the site's automatic reading.
- **Result (tuning, nested):** top-10 0.202 [0.153; 0.254]; with real text 0.585.
- **Control:** another tablet's reading gives 0.007. **Correction:** after removing every query whose reading shares even one triple with the target, 219 remain: 0.146 against 0.009, +0.137 [0.088; 0.190].
- **Verdict: holds, weakly.** It missed our usefulness rule of at least half the text result.
- **Weak point:** only 22% of the sign triples are read correctly.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="r2"></a>
### R2. Does training on automatic readings help?

- **Compared:** previous and new model on the same 282 queries, 4 variants.
- **Result (tuning, nested):** 0.202 → 0.223, +0.021 [−0.011; 0.054]. On the 219 strict queries: +0.023 [−0.013; 0.058].
- **Control:** another tablet's reading passed the confidence threshold as often as the right one (14 and 10 of 282).
- **Verdict: not proven.** **Verdict changed on 2026-12-26**, was "fails": both conditions for success, written in advance, were missed, but the upper end, 0.054, still allows a gain of 0.05, the smallest that matters.
- **Weak point:** three single variants had intervals above zero, but choosing one after scoring is not allowed.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="r3"></a>
### R3. Does a more accurate reading improve search?

- **Compared:** the site's reading against an [open detector](LITERATURE.md#che2026automated) plus a [language model](LITERATURE.md#witten1991zero); 193 queries, 95 tablets.
- **Result (fresh check):** correct triples rose from 0.218 to 0.443, but top-10 went from 0.254 to 0.259, +0.005 [−0.052; 0.064].
- **Control:** without any visible target (115 queries): −0.009 [−0.070; 0.062].
- **Verdict: not proven.** **Verdict changed on 2026-12-27**, was "fails": the condition for success was missed, but the upper end, 0.064, still allows a gain of 0.05, the smallest that matters. The condition for "fails" was corrected after the result was known; no number changed.
- **Weak point:** many queries came from tablets used before. Likely cause: the new reading finds fewer rare signs, and search depends on them.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="r4"></a>
### R4. Can a language model repair readings without the photo?

- **Compared:** the site's reading before and after repair by the [language model](LITERATURE.md#witten1991zero) of R3; 648 queries, 367 of them never tested with readings before.
- **Result (fresh check):** +0.011 [−0.019; 0.040] on the 367, +0.011 [−0.010; 0.032] on all.
- **Control:** without any visible target (239 queries): +0.008 [−0.022; 0.040].
- **Verdict: fails.**
- **Weak point:** one setting, chosen on 200 tuning pieces.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="r5"></a>
### R5. Are two readings better than one?

- **Compared:** the site's reading against both readings merged by [adding reciprocal ranks](LITERATURE.md#cormack2009reciprocal).
- **Result:** exploratory, 193 queries: +0.062 [0.021; 0.107]. **Fresh check, 257 queries, 173 tablets: +0.004 [−0.031; 0.039].** Exact scoring: +0.012 [−0.022; 0.047].
- **Control:** merging with another tablet's reading lowers the result by 0.086.
- **Verdict: fails.** The first gain did not repeat.
- **Correction:** a side gain in top-50 (+0.047) was not confirmed by exact scoring: +0.031 [−0.007; 0.068].
- **Weak point:** 45 queries shared tablets with the exploratory set; without them, +0.014 [−0.024; 0.052].
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="r6"></a>
### R6. Does a rare-sign classifier help find copies?

- **Compared:** the new reading with and without the classifier ([DeiT III](LITERATURE.md#touvron2022deit)); 217 pieces, 211 tablets, target is a known **copy**.
- **Result (tuning pieces, rule written first):** top-10 0.553 → 0.641. Top-10 plus mean reciprocal rank: +0.128 [0.066; 0.190].
- **Control:** with all copies removed from the language model: +0.120 [0.059; 0.182].
- **Verdict: holds, for copies only.**
- **Weak point:** an earlier attempt missed its own condition (0.836 of signs right, 0.87 required), so a new rule was written for other pieces.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="r7"></a>
### R7. Does the same classifier help find joins?

- **Compared:** the site's reading against the new one; 208 queries, 154 tablets.
- **Result (fresh check):** 0.207 → 0.341, +0.135 [0.079; 0.192]. The written condition was met. **We do not count it as a success.**
- **Control:** many photos show the piece already glued to its partner. With no shared triple (96 queries, exact scoring): 0.000 [−0.052; 0.052]. On glued photos +0.262, on ordinary ones −0.015.
- **Verdict: closed** until a clearly more accurate reading appears.
- **Weak point:** the leak filters were chosen after scoring. Two separate filters gave different sizes, but both shrink towards zero as the queries get cleaner.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="r8"></a>
### R8. Can we mass-search the 68,937 fragments that have no text?

- **Compared:** expected precision of the most confident first places, assuming 3.5% of pieces have a partner in the database.
- **Result (tuning):** top 1%: about 0.07 [0; 0.18] right. Top 2%: 0.045 [0; 0.10].
- **Control:** with the site's reading, 0.00 [0; 0.07] and 0.02 [0; 0.05].
- **Verdict: closed.** The list would be mostly false pairs.
- **Weak point:** the estimate rests on 11 correct first places, and it predates the leak recheck.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

## Handwriting and wedges

<a id="h1"></a>
### H1. Do letter size and handwriting separate joins from ordinary copies?

- **Compared:** 124 joins (102 groups) and 98 copies (91 groups), same museum and period.
- **Result (tuning):** size + handwriting + texture 0.694 [0.62; 0.76] against copies, 0.702 [0.65; 0.75] against strangers.
- **Control:** photo conditions alone score 0.612. Writing **added** to them gives +0.100 [0.035; 0.167]. Writing **instead** of them: +0.082 [−0.015; 0.176], not proven.
- **Verdict: holds, weakly.**
- **Correction:** these numbers replace an earlier test on 24 joins. A later [scale fix](#trap-scale) moved a closely related score from 0.686 to 0.675; the conclusion did not change.
- **Weak point:** these copies were chosen by shared text, so text alone separates them far better (0.970).
- **Not recounted:** text alone: counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="h2"></a>
### H2. Can a large difference in sign width rule out a join?

- **Compared:** a ban on pairs whose identical signs differ in width by more than 40%.
- **Result (tuning):** the first test lost 0 of 22 joins. The larger one lost 9 of 117, 7.7% [3.6; 14.1].
- **Control:** in the first test the ban removed 30% of strangers and 38% of copies.
- **Verdict: not proven.** **Verdict changed on 2026-12-26**, was "fails": the allowed 5% is inside the interval, so the test was too small to decide. The ban stays withdrawn.
- **Weak point:** measured before the scale fix.
- **Code:** not published.

<a id="h3"></a>
### H3. Does handwriting separate joins from hard copies well enough to use?

- **Compared:** 124 joins and 89 hard copies (55 groups).
- **Result (tuning):** writing + image network ([DINOv2](LITERATURE.md#oquab2023dinov2)) 0.704 [0.63; 0.77] after the scale fix (0.703 before). Text alone 0.520; adding writing and handwriting to text: +0.159 [0.073; 0.243], measured before the fix.
- **Control:** photo conditions 0.515; the gain over them is +0.189 [0.084; 0.307]. For pairs photographed the same way: 0.684 [0.57; 0.79]. Cut-outs **without signs** still give 0.604 [0.512; 0.684], so part of the signal is clay or photography. (Until 2026-12-26 this said 0.600, [from another way of counting](log/2026-12-26-h3-control.md).)
- **Verdict: fails, measured by the target of 0.80 that we wrote in advance.** The upper end is 0.77, so no held-out test was run. **The difference itself is there:** it beats a coin and it beats photo conditions. That is enough for one argument among several, not enough to decide a pair or to filter a list. **Verdict changed on 2026-12-25**, was "holds": it had judged the difference, not the target.
- **Weak point:** no independent check. All 89 hard copies were named by a rule (a copy of a piece is a copy of its partner), nobody looked at the pairs. Against 98 other copies the score is 0.710 [0.641; 0.778], also below the target. See also [K4](#k4).
- **Not recounted:** text alone, and the gain over it: counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="h4"></a>
### H4. Can a network learn the scribe's hand?

- **Compared:** a ready-made image network ([DINOv2](LITERATURE.md#oquab2023dinov2)) against a layer trained on known tablets; hard copies.
- **Result (tuning):** ready-made 0.720 [0.65; 0.79], trained 0.732 [0.66; 0.80].
- **Control:** the same training with shuffled tablet labels: 0.731 [0.66; 0.80].
- **Verdict: not proven.** Training did not learn the hand on these pairs. **Verdict changed on 2026-12-25**, was "fails": all the hard copies were named by a rule (a copy of a piece is a copy of its partner), nobody looked at the pairs.
- **Weak point:** a small training set.
- **Code:** not published.

<a id="h5"></a>
### H5. Does the width of identical words filter out copies?

- **Compared:** 100 joins, 134 copies and 304 strangers with measurable shared sign sequences.
- **Result (held-out half, one run):** rejected 7.0% [2.7; 11.7] of joins, 17.2% [9.2; 26.6] of copies and 15.8% [11.3; 20.1] of strangers.
- **Control:** at an equal loss of joins, 14% of copies rejected against 13% for the older single-sign measure.
- **Verdict: not proven.** **Verdict changed on 2026-12-26**, was "fails": the rule allowed a 5% loss of joins, with an upper bound of 10%. That was not met, but 5% is inside the interval. We do not use the filter.
- **Weak point:** the same sign pair varies by 15% (median) within one piece, partly because of box errors. Only 100 of 263 joins could be measured.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="h6"></a>
### H6. Do wedge shapes identify a tablet in modern clay?

- **Compared:** two halves of the same impression series; 35 series with at least 10 wedges, 3D scans of modern impressions in modelling clay.
- **Result (tuning):** own half closer than another's: 0.876 [0.82; 0.93]. Own half ranked first of 35 in 37% of cases (chance 3%).
- **Control:** same typeface only 0.865 [0.80; 0.92]. Angles after removing wedge size: 0.790 [0.71; 0.86].
- **Verdict: holds, for modern impressions.**
- **Correction:** replaces 0.826 on 15 tablets.
- **Weak point:** both halves share a scan. It is not proven that the stylus is what differs.
- **Code:** not published.

<a id="h7"></a>
### H7. Do wedge shapes identify an ancient tablet?

- **Compared:** halves of one side on scans from the Hilprecht Collection; 42 tablets scanned, 33 with enough clear wedges.
- **Result (tuning):** 0.820 [0.74; 0.89] left/right, 0.800 [0.72; 0.88] top/bottom.
- **Control:** marks rejected as "not wedges" (ruling lines, chips) still give 0.717 and 0.698. Front against back: wedges 0.751, rejected marks 0.738.
- **Verdict: not proven.** Much of the signal is the general state of the surface.
- **Weak point:** halves of one scan are easier than separated pieces. There is no hand-made ground truth for wedges.
- **Code:** not published.

## Clay and texture

<a id="c1"></a>
### C1. Does clay colour help?

- **Compared:** colour added to writing on 124 joins and 98 copies; colour of the break against hard copies.
- **Result (tuning):** gain over photo conditions +0.100 without colour, +0.096 with it. Colour of the break alone: 0.51.
- **Control:** the colour chart in the photo.
- **Verdict: fails.** Colour is not evidence **against** a join either: on two published tablets the joined neighbours are black, grey and reddish.
- **Weak point:** an early gain on 24 joins (0.733 → 0.743) probably reflected photo conditions.
- **Code:** not published.

<a id="c2"></a>
### C2. Does the material of the break help?

- **Compared:** [image features](LITERATURE.md#oquab2023dinov2) of the broken surface, joins against hard copies.
- **Result (tuning):** alone 0.70 [0.61; 0.79] (64 joins, 51 hard copies with usable cut-outs). Added to writing and handwriting: +0.016 [−0.009; 0.041].
- **Control:** the **number of views in the photo**, with no clay at all, gives 0.69. The ordinary surface does as well as the break.
- **Verdict: not proven.** It added nothing on these pairs. **Verdict changed on 2026-12-25**, was "fails": all the hard copies were named by a rule (a copy of a piece is a copy of its partner), nobody looked at the pairs.
- **Weak point:** not recalculated after the scale fix.
- **Code:** not published.

<a id="c3"></a>
### C3. Does grey clay texture on photos help?

- **Compared:** the same tablet on another view (70 pieces); neighbours on glued photos (39); joins photographed separately (33 pairs, 27 tablets).
- **Result (held-out part):** 0.629 [0.59; 0.67], 0.645 [0.58; 0.71] and 0.586 [0.47; 0.71].
- **Control:** image noise and sharpness alone: 0.722 and 0.857 on the first two.
- **Verdict: closed**, for pieces on one photo: there the photo conditions explain more than clay does. For joins photographed apart 33 pairs are too few for an answer. **Claim narrowed on 2026-12-27**, after the result was known; it used to say that texture recognises the tablet.
- **Weak point:** one agent marked the glued pieces by hand.
- **Code:** not published.

<a id="c4"></a>
### C4. Does 3D surface relief identify a tablet?

- **Compared:** front against back of the same 3D model, 152 comparisons.
- **Result (held-out part):** 0.715 [0.67; 0.76].
- **Control:** scanner noise 0.523 [0.48; 0.57]. Among tablets with close museum numbers: 0.686 [0.64; 0.73].
- **Verdict: holds, weakly, for one intact model.**
- **Weak point:** never tested on separated pieces of one tablet. The archives we have contain only one such pair.
- **Code:** not published.

## Shape and 3D

<a id="s1"></a>
### S1. Can broken edges be matched on photos?

- **Compared:** edge profiles aligned by text lines, joins against strangers.
- **Result (tuning):** 0.483 [0.33; 0.63]. Touching joins only: 0.431 [0.257; 0.622] (n = 9).
- **Control:** strangers with the same alignment.
- **Verdict: not proven.** **Verdict changed on 2026-12-25**, was "fails": no signal was seen, but a useful one (0.60) still fits the interval. Gaps between pieces are not the only reason: touching joins did no better.
- **Weak point:** very few touching joins.
- **Code:** not published.

<a id="s2"></a>
### S2. Do six photo views give enough 3D shape?

- **Compared:** shape rebuilt from photos against 42 real scans; then 16 touching joins with edges photographed on both pieces.
- **Result (tuning):** error 0.40 mm from outlines, 0.36–0.39 mm from a [depth network](LITERATURE.md#yang2024depth). A break needs about 0.2–0.3 mm. Thickness against hard copies: 0.637 [0.39; 0.92]; other features are near 0.5.
- **Correction (2026-12-25):** those errors mix broken edges with the smooth edges of complete tablets. On the 56 edges of 14 broken pieces the error is 0.66 mm [0.53; 1.01] from outlines and 0.73 [0.55; 1.02] from the depth network.
- **Control:** opposite views show the same outline, so six views are really three.
- **Verdict: fails.** On broken edges even the lower end is above 0.3 mm.
- **Weak point:** only 16 suitable joins. Which scans are broken pieces was judged by eye. Not recalculated after the scale fix.
- **Code:** not published.

<a id="s3"></a>
### S3. Would a precise scan settle a break?

- **Compared:** 168 true and 504 false virtual breaks with a 12 mm shared edge.
- **Result (simulation):** perfect 3D 1.000; 0.3 mm error 0.904; 0.5 mm error 0.739. No intervals in the notes.
- **Control:** outlines only: 0.561.
- **Verdict: not proven.** Promising, but never tried on real broken pieces.
- **Weak point:** the crack model is simplified, so these numbers are too high.
- **Code:** not published.

<a id="s4"></a>
### S4. Do approximate 3D models settle single pairs?

- **Compared:** models of 13 pairs; background of 33 touching joins and 39 hard copies.
- **Result (tuning):** 0.53 [0.38; 0.69]. All 13 pairs: "does not decide".
- **Control:** 4 known joins against 4 known copies: 0.59.
- **Verdict: not proven.** **Verdict changed on 2026-12-25**, was "fails": a weak signal still fits the interval. No pair was decided, and even the upper end is below the 0.80 we ask of a judge. The models are useful for display and rough collision checks.
- **Weak point:** error of 0.49 mm on the face and 0.89 mm on the break.
- **Code:** not published.

<a id="s5"></a>
### S5. Do reed fibres of the stylus show whose tablet it is?

A reed stylus can leave fine grooves on one face of a wedge ([Fiorillo and Surdi 2024](LITERATURE.md#fiorillo2024immeasurable)).

- **Compared:** the average pattern across the left faces of wedges, front of a tablet against its back, among strangers with a similar scan and similar wedges. 226 tablets of HeiCuBeDa. 0.5 is a coin toss.
- **Result (held-out):** left face 0.627 [0.593; 0.661]. **Right face, where no fibres are expected: 0.619** [0.583; 0.654]. Difference 0.008 [−0.040; 0.054].
- **Controls:** size and shape of the wedge alone 0.638, so the left face adds nothing to it: −0.011 [−0.060; 0.036]. Plain clay 0.517. Only strangers with close numbers: −0.014 [−0.067; 0.041].
- **Test of the test:** grooves of 3, 10 and 30 µm drawn into the same scans give 0.671, 0.794 and 0.944.
- **Verdict: fails** on these scans. That does not say the fibres are not there.
- **Weak point:** grooves of 3 µm or less would be missed. Next: a scan with points 10–20 µm apart. On modern test wedges some grooves can be seen.
- **Correction:** the script used a wider filter than the plan unless told otherwise, and then gives 0.631 and 0.624. The numbers above use the planned filter.
- **Code:** not published.

<a id="s6"></a>
### S6. Which depth network restores the relief of a tablet best?

**Holds.** Marigold V2, by the signs: ahead of each of four other networks on 45 new tablets. The rule, the list and the checksums stood in [a public draft](https://github.com/zifter/hepi/pull/17) before any network ran on them. [Charts, tables, pictures and 3D models](https://zifter.github.io/hepi/depth-networks.html).

- **Compared:** one photo of the front, five networks, one recipe with two numbers chosen for each network on 5 other tablets. Agreement of the fine relief, mostly the signs, with the 3D scan, from 0 to 1.
- **Signs:** Marigold V2 0.750, MoGe-2 0.702, Depth Anything V2 Large 0.682, Depth Anything 3 0.647, V2 Small 0.608. Marigold V2 minus MoGe-2 +0.048 [0.035; 0.062], better on 39 of 45; minus V2 Large +0.069 [0.050; 0.088], 42 of 45; minus Depth Anything 3 +0.103 [0.086; 0.119], 43 of 45; minus V2 Small +0.143 [0.116; 0.170], 44 of 45. All four intervals begin above 0.02, the smallest difference that matters to us. The verifier, with their own assembly and measure, got +0.027 [0.017; 0.038] against MoGe-2: still ahead, but against MoGe-2 "by at least 0.02" depends on the assembly.
- **Shape:** error 0.286 mm for Marigold V2, 0.413 MoGe-2, 0.318 V2 Large, 0.347 Depth Anything 3, 0.277 V2 Small. Marigold V2 minus MoGe-2 −0.128 [−0.229; −0.051] mm: not worse, as the rule asks. A few tablets make up much of it: MoGe-2 is off by 2.2 mm on HS 1084 and 1.3 mm on HS 1254; the median difference is −0.048 mm. **Marigold V2 is not shown to be best in shape:** against V2 Small +0.009 [−0.025; 0.040], against V2 Large −0.032 [−0.068; 0.003].
- **Without our recipe** the raw answers of the networks give Marigold V2 0.780, MoGe-2 0.734, Depth Anything 3 0.694, V2 Large 0.684, V2 Small 0.610, brightness of the photo 0.155. Marigold V2 minus MoGe-2 +0.047 [0.022; 0.086], so by the signs the network itself is more exact, not only our recipe. This number is too high: on HS 1084 the measure sets a negative scale to zero and gives 0 to the four other networks, although their fine relief agrees with the scan by 0.55 to 0.84. Corrected after the count, +0.028 [0.019; 0.038]; the corrected measure for later tests is [relief_raw.py](src/relief_raw.py).
- **Controls:** the answer for another tablet 0.090, the difference +0.660 [0.628; 0.689]; a mirrored answer 0.139; outlines without a network 0.256 and 0.357 mm.
- **Beside the verdict:** 24 small tablets (shorter side up to 3.8 cm) +0.043 [0.030; 0.056] against MoGe-2, 21 larger ones +0.054 [0.031; 0.078]. With the scan before cleaning +0.031 [0.021; 0.040]. Three tablets whose photo fits the scan by eye but not by our limit, signs of Marigold V2 and MoGe-2: HS 1029 0.709 and 0.644, HS 1038 0.748 and 0.717, HS 1259 0.626 and 0.623.
- **What we use:** Marigold V2 for models from photos; V2 Large for quick drafts.
- **Next:** the same with outlines taken from the photo, as in a real case.

**The search before it.** The numbers below chose the networks and the recipes. They do not count in the verdict.

- **First round (tuning), five networks:** the output is stretched to fit the scan. Agreement of the fine relief with the scan, on 5 photos: Marigold V2 0.784, MoGe-2 0.750, Depth Anything 3 0.678, Depth Anything V2 Large 0.665, V2 Small 0.500; brightness instead of a network 0.149. **In shape the first two are equal:** 0.532 and 0.530 mm. On 42 scans with drawn light the four large networks lie between 0.77 and 0.84, MoGe-2 slightly ahead (0.840 against 0.829).
- **Eight other tablets, one recipe for all five networks,** two numbers of it chosen for each in the same way on the 5 tuning tablets. Signs: Marigold V2 0.774, MoGe-2 0.735, V2 Large 0.710, Depth Anything 3 0.663, V2 Small 0.566. Shape: 0.319, 0.333, 0.328, 0.393 and 0.316 mm. Marigold V2 minus MoGe-2: signs +0.039 [0.018; 0.058], better on 7 of 8; shape −0.014 [−0.080; 0.052], a tie. The two rounds use different measures: do not compare their numbers.
- **This was the third count on these eight.** MoGe-2, Depth Anything 3 and V2 Small were added when the results of the other two were known. The first count had a rule, private and never read by a critic: Marigold V2 against our first recipe for V2 Large, so the network and the assembly differed, 0.753 against 0.604, 8 of 8, shape 0.333 against 0.376 mm; the rule was met. The second, by a reviewer, gave both one assembly: 0.753 against 0.709, 8 of 8, shape 0.333 and 0.329 mm. Marigold V2 rose from 0.753 to 0.774 because its gain was chosen again (2.2 instead of 1.3), not because the network changed. With the earlier recipe its lead over MoGe-2 is +0.018 [−0.004; 0.039], a tie.
- **Controls:** outlines alone 0.159 and 0.429 mm; for Marigold V2 the answer for another tablet 0.035, a mirrored answer 0.085.
- **An error on the way:** the slopes of MoGe-2 were first read with the wrong sign (0.740 and 0.817 instead of 0.750 and 0.840). A verifier found it; the eight tablets were never counted with it.
- **Weak points:** outlines, edge and the fit of photo to scan come from the scan; only the front is measured. With outlines from photos the shape was off by about 0.6 mm on the 5 tuning tablets. The recipe was first made for Marigold V2 and may suit it; Marigold V2 and MoGe-2 give two outputs, so they had 54 tries against 27. With depth alone Marigold V2 has the same 0.775, MoGe-2 0.700, no longer ahead of V2 Large.
- **Code:** [depth_nets.py](src/depth_nets.py), [relief.py](src/relief.py), [numbers](results/depth-networks.csv). Laying photos over scans: [photo_on_scan.py](src/photo_on_scan.py).

<a id="s7"></a>
### S7. Are tablets from one spot of a dig alike in size?

**It holds by its rule, but the link is weak, its cause is not known, and the look is not enough to name the place.**

- **Compared:** 4,352 measured tablets of Uruk with a field number, from the CDLI catalogue. A tablet of the same lot (one main field number) against tablets from other places of the dig, inside one period, genre, museum and group of publication. Score: how often the one from the same lot is closer. 0.5 is a coin toss. Halves by place: 1,615 tablets, 121 lots and 103 places for tuning, 1,670 tablets, 160 lots and 124 places held out.
- **Result (held-out):** thickness, width and height together 0.576 [0.543; 0.610]. Thickness alone, among pieces of similar area, 0.543 [0.510; 0.576].
- **Control, pieces of one tablet:** only lots of 10 or more, where such pairs are rare: 0.582 [0.549; 0.615], thickness 0.547 [0.516; 0.578]. That is 995 tablets, 35 lots and only 23 places.
- **Tuning half:** 0.602 [0.566; 0.636], thickness 0.529 [0.496; 0.563]; lots of 10 or more 0.562 [0.537; 0.588] and 0.521 [0.486; 0.561]. Thickness would not have passed the rule here, neither overall nor in large lots.
- **Use:** a weak hint. Listed by the number of finds, the right place came first for 424 of 1,314 tablets, by the look alone for 307 of 1,314, by both for 533 of 1,314. With shuffled sizes "both" gave between 371 and 406 in six runs of the code reviewer (not in the published code). These tablets come from 44 places, and the lists were short, usually 10 places.
- **Another site:** 648 tablets from 40 rooms at Nuzi: 0.534 [0.482; 0.588], thickness 0.479 [0.431; 0.526]. No link was shown; the test was too small to see a weak one, and a room is not a field lot.
- **Counted after the result was known:**
  - Without pairs whose museum numbers are at most 3 apart: 0.539 [0.499; 0.579], on the 82 places that are left. The same tablets with all their pairs: 0.551 [0.513; 0.588]. Some museum numbers are field numbers, so part of these neighbours may have been neighbours in the ground.
  - Tablets with such neighbouring numbers, but from different places: 0.547 [0.518; 0.576]. They are alike too, and nobody knows why. **This rival is not ruled out.**
  - With ten other ways to split the places, the whole rule came out in 8 of 20 halves. Three sizes alone gave at least 0.55 in all of them. The halves overlap, so these are not 20 separate tests.
  - A stricter count, asked for by the code reviewer: museum numbers that differ only by a letter are no pair (in 161 of the 419 pairs dropped this way the museum number is a field number, so these were separate finds), and the limits on the strangers hold after the choice by area too. Three sizes 0.579 [0.546; 0.612], thickness 0.537 [0.506; 0.568]; in lots of 10 or more 0.583 [0.550; 0.614] and 0.546 [0.517; 0.577]. The rule is still met, thickness only just, on 121 places for three sizes and 120 for thickness. On the tuning half thickness does not pass in this count either: 0.526, lower end 0.494.
- **Verdict: holds.**
- **Weak point:** most records are broken pieces, so width and height often describe the break. 617 of the 1,670 held-out tablets are unpublished and were compared as one group. The catalogue says neither who measured nor whether the surface is lost. Most of these tablets were ancient rubbish in a fill, not an archive.
- **Departure from our order:** no code reviewer read the code between the two halves. The critic had read it before the count, a verifier recounted everything afterwards with their own code, and a code reviewer read the published version last. That does not replace the missing step.
- **For later tests:** allow for neighbouring museum numbers wherever the claim is "alike because found together".
- **Code:** [same_lot.py](src/same_lot.py). Rule and reviews: [plan](plans/same-place.md).

<a id="s8"></a>
### S8. Can one piece tell how large its tablet was?

The full question: from one piece, can the size of the whole tablet and the place of the piece on it be found better than from its thickness and size?

- **Compared:** the same program with four sets of clues: nothing; thickness and size of the piece; also its old edges; also its volume, which is the run of the thickness and the curve of both faces.
- **Data:** exact 3D scans of 445 nearly whole tablets, cut by a computer into 12 pieces each, with uneven slanting breaks. Tuning: 269 tablets, 3,228 pieces. Held out: 176 tablets, 2,112 pieces; the verdict comes from the first count on them.
- **Error in the size, held out:** 23.2% knowing nothing, 16.1% with thickness and size of the piece, 13.3% with the old edges, 11.5% with the volume. **Error in the place,** in parts of the tablet: 0.304 with thickness and size, 0.063 with the edges, 0.049 with the volume.
- **What the volume adds to the edges:** the error in size falls by **13.3%** [10.9; 15.7], in place by **22.7%** [20.1; 25.0]. All clues against thickness and size: 28.4% [25.3; 31.5] and 83.9% [82.9; 84.9]. We asked for 10% each time. By the rule it holds, on exact scans.
- **The edges do most of the work:** added to thickness and size of the piece, they take 79.2% [77.8; 80.5] off the error in place and 17.4% [15.0; 19.9] off the error in size.
- **But only edges marked without a mistake.** With one side in ten named wrongly the edges make the size worse: 17.6% against 16.1%, a change of −9.2% [−13.4; −5.3]. The error in place rises to 0.112, still far below the 0.304 without edges. All clues together then take 7.1% [2.9; 11.2] off the size, not proven. The wrong edges of this check can be recognised by the program, so real mistakes may do more harm.
- **Fragile.** With another model (extra trees), counted after the result was known, the volume takes 8.5% [6.6; 10.3] off the size and 16.7% [14.8; 18.5] off the place: not proven. The verifier's own run of extra trees gave 7.7% [5.9; 9.5] for the size, which the rule calls fails.
- **Too little on scans spoiled like models made from photos.** Mild errors (0.3–0.6 mm): 8.2% [6.2; 10.2] and 18.0% [15.9; 20.2], not proven. Strict (0.5–1.0 mm, bent faces): 2.6% [1.0; 4.2] and 10.2% [8.3; 12.3], the rule says fails. These are simulated errors; no real photo model was tried.
- **Finding pieces of one tablet that do not touch:** the chance that the own far piece looks more alike than a stranger. Against pieces of tablets of the same format the volume adds 0.003 [−0.004; 0.009], with mild errors 0.005 [−0.002; 0.011], with strict ones −0.006 [−0.014; 0.002]: no use seen. Against tablets of any format it adds 0.025 [0.014; 0.035] on exact scans, 0.031 [0.021; 0.042] with mild errors and 0.000 [−0.008; 0.008] with strict ones.
- **Where it is weak:** on pieces under 15% of the tablet the size is wrong by 22.9% [20.6; 25.4], and the edges give the place with an error of 0.115 [0.104; 0.127]. On the 16 tablets over 100 mm the size is wrong by 26.4% [21.2; 32.3]; without them the volume takes 14.3% [11.6; 16.8] and 21.8% [19.2; 24.4] off. On the 46 pieces without any old edge the place is wrong by 0.180 [0.155; 0.205]; the volume takes 53.5% [47.0; 60.3] off that, and 4.6% [−6.9; 15.6] off the size, which is no clear gain.
- **Controls on the tuning tablets:** the volume takes 10.7% [8.8; 12.7] and 14.2% [12.2; 16.3] off; with tablets of similar size kept apart 11.9% [10.5; 13.3] and 16.2% [14.5; 17.9]; with periods kept apart 9.6% [7.7; 11.4] and 14.1% [12.2; 15.9]; with mixed-up answers 0.2% [−0.5; 0.8] and 0.1% [−0.3; 0.4].
- **Weak point:** the pieces are artificial. The tablets are small, and none is from Nineveh. The held-out scans had served other tests before (S5), but not this question.
- **Lesson:** the old edges of a piece tell more about its place than the curve of the clay, but a wrong edge does harm.
- **Code:** [src/whole_cut.py](src/whole_cut.py), [src/whole_size.py](src/whole_size.py). Plan: [whole-from-fragment](plans/whole-from-fragment.md).

## Copies against joins

<a id="k1"></a>
### K1. Does text search rank joins above copies?

- **Compared:** 127 held-out queries with both a known join and a known copy.
- **Result (held-out):** for the strict model the copy ranks higher in 0.535 [0.439; 0.635] of the cases, 68 of 127.
- **Control:** the plain baseline: 0.559 [0.455; 0.659].
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: 0.583 [0.483; 0.694], 74 of 127. The rule says *fails* when the lower end is above 0.45 and *holds* when the upper end is below 0.50. The lower end is now 0.439, just under the mark: 6 queries decided. Other draws of the interval do not change this answer. A coin toss still fits the data, so nobody should read this as good news for the search.
- **Verdict: not proven.** **Verdict changed on 2026-12-25**, was "fails". On tuning data one model had looked better (0.404); that did not carry over.
- **Weak point:** a side number in the final test.
- **Code:** [final.py](src/final.py), numbers: [results](results/README.md).

<a id="k2"></a>
### K2. Does a lot of shared surviving text reveal a copy?

- **Compared:** known joins against 202 copies named in scholars' notes, then against 194 inferred copies whose pieces share no text.
- **Result (tuning):** 0.858 [0.813; 0.896] on the first set, 0.577 [0.513; 0.639] on the second.
- **Control:** pieces of equal size: 0.815.
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: 0.858 and 0.577 as well, and 0.811 for the control, with 199 and 201 copies.
- **Verdict: holds, but only when the copies overlap.** Different tablets with different parts of one composition look like joins.
- **Weak point:** the second case is the one that matters most for new finds.
- **Code:** [not_copy.py](src/not_copy.py).

<a id="k3"></a>
### K3. Can "the lines continue each other" be automated?

- **Compared:** the rule on joins and copies known from the notes in the open snapshot: 254 touching joins, 281 joins with a gap, 450 copies. The rule was chosen on one half, the numbers are from the other.
- **Result (tuning):** the soft rule keeps 42% [31; 53] of touching joins, 50% [41; 59] of joins with a gap and 9% [5; 15] of copies. The strict rule keeps 9.5% [4.5; 15.3] of touching joins and 2% of copies.
- **Control:** known copies.
- **First count:** 61% of touching joins, 57% with a gap and 11% of copies for the soft rule, 12.5% and 1.5% for the strict one. It took *touching* and *gap* from the eBL website, which we cannot pass on. The program is the same, the joins are not: among the first pairs, the 47 that the notes call touching also passed less often, 40%.
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). The same pairs of the first kind pass; the strict rule now lets through 2.4% of the copies, was 2.0%.
- **Verdict: fails** as an automatic filter. Either way most real joins, or a large part of them, are lost. The limit of 90% behind this verdict was set after the count. The plan before the first count asked for at least half of the touching joins; by that aim the answer would be *not proven*.
- **Weak point:** the answer depends on where the known joins come from. The soft rule breaks on archival documents, where stock phrases look like copies, and no known archival joins were available to measure it.
- **Code:** [continues.py](src/continues.py).

<a id="k4"></a>
### K4. Do our tools agree with scholars' "not a join"?

- **Compared:** 124 joins and 42 pairs (31 groups) that a scholar had rejected.
- **Result (tuning):** text + writing + handwriting 0.651 [0.54; 0.78].
- **Control:** the size of the piece alone: 0.650 [0.55; 0.74]. Pairs photographed the same way, writing + network: 0.543.
- **Verdict: not proven.** **Verdict changed on 2026-12-25**, was "fails": on the hardest real cases our tools showed no gain over piece size, +0.002 [−0.135; 0.141], but 42 pairs could not have shown a real one.
- **Weak point:** 42 pairs, and wide intervals.
- **Not recounted:** counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="k5"></a>
### K5. Does a full dossier separate joins from hard copies?

- **Compared:** the same measurements on 4 known joins and 4 hard copies, chosen at random before measuring.
- **Result (case work):** handwriting recognised 2 of 4 joins, with no false "for" in the summary. Text spoke for all 4 joins and against 3 of 4 copies.
- **Control:** the 8 pairs are themselves the control. A later note does record a false handwriting signal on one of the control copies.
- **Verdict: not proven.** The test was not blind: the answers were visible in the notes.
- **Weak point:** eight pairs. Our two write-ups of the handwriting part do not agree.
- **Not recounted:** the text part of the dossiers: counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

<a id="k6"></a>
### K6. Join, or another piece of the same composition?

- **Compared:** each joined Hittite piece against all pieces of other tablets with the same CTH number, the number of the composition. 1,192 queries, 435 tablets, 217 compositions. Measure: how often the join stands above the rival; 0.5 is a coin toss.
- **Result (tuning, folds that never split a composition):** the best of eight variants reaches 0.718 [0.695; 0.740]; we needed 0.80. The search from [T13](#t13) has 0.661 [0.637; 0.682], so training on exactly this question adds +0.057 [0.041; 0.074].
- **Where it fails:** rivals that repeat the text 0.411 [0.370; 0.449], rivals without shared text 0.728 [0.706; 0.751]. Only about 5% of the rivals repeat the text. A rule that simply punishes shared text gets 0.472 [0.449; 0.498] over all.
- **Controls:** size of the piece alone 0.520 [0.499; 0.541]; trained on shuffled answers 0.511 [0.488; 0.533]; the gain among rivals of the same size +0.049 [0.030; 0.068], among pieces of glued tablets +0.039 [0.021; 0.058].
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: 0.717 [0.694; 0.739] against 0.662. The search it starts from was trained again on the corrected text.
- **Verdict: fails** to reach 0.80. Training does help, +0.057 [0.041; 0.074], but not enough. The target was written before the count, the condition for "fails" was added after it. The test part was not used: 0.80 is too far away.
- **Weak point:** the variant was chosen on these same tablets; three more were trained only to see which signal helps. The data hold no handwriting and no find-spots.
- **Code:** `python verify.py K6 --full`, from two open files. The first count gave 0.717 [0.695; 0.738] against 0.663.


## Checked pairs

<a id="p1"></a>
### P1. Are foreign museum numbers on glued photos unrecorded joins?

- **Compared:** 62 unexpected numbers read on photos of glued tablets, checked against CDLI and eBL.
- **Result (case work):** 30 are in the same CDLI group and 2 in eBL. Nearly all of the other 30 are misread digits. Four cases remain unexplained.
- **Control:** the catalogue check itself.
- **Verdict: closed**, no new joins.
- **Correction:** the first note thought these looked like museum joins missing from our data.
- **Weak point:** the four unexplained cases have not been resolved.
- **Code:** not published.

<a id="p2"></a>
### P2. Does a scholar's "possibly a join" predict one?

- **Compared:** old remarks with the current state of the eBL site.
- **Result (tuning):** of 249 "possible" pairs, 69 are joined today, 150 are apart and 30 have no answer. "Probable": 23, 29 and 10 of 62. "Certainly not": 6, 35 and 18 of 59.
- **Control:** a second count from the raw answers gave 64 instead of 69, because some numbers were not matched.
- **Verdict: not proven** as an independent signal. The people who write the remarks often enter the joins too.
- **Weak point:** "apart" on the site does not mean "disproved". No intervals were recorded.
- **Code:** not published.

<a id="p3"></a>
### P3. Four pairs we rejected

All four are **closed: not a join**. This is case work, without intervals.

| Pair | Looked good because | Rejected because |
| --- | --- | --- |
| 1 | passed the text threshold | They are copies. One piece has an extra line exactly where the lines of the other follow each other directly, and one passage survives on both. |
| 2 | the text continues | The body of one piece would fill a place where the other has its own intact clay. Vertical rulings differ too. |
| 3 | two lines continue without repetition | An intact right edge puts one passage in column 4, while the other piece has the lines just before it in column 5. |
| 4 | similar line spacing and handwriting | One column would have to be about 53 cm tall. |

Museum numbers are left out here on purpose: a rejected pair is a judgement, and nobody outside the project has reviewed it.

**Weak point:** for pair 2 the overlap of the bodies was computed once and not recalculated.

**Not recounted:** the comparison of the texts: counted before [an error in reading the text](#trap-bar) was corrected.

<a id="p4"></a>
### P4. Are our own candidates joins?

**21 candidates, details withheld until review**: 17 studied one by one and 4 from the search among new fragments.

- **Result (case work):** none is proven. Several have been weakened by later checks, and at least one is probably known in print already.
- **Control:** our own standard asks for each measurement to be placed among known joins, hard copies and strangers. See [K5](#k5) for how little that has been tested.
- **Verdict: not proven.** Many need photos of the edges, a 3D scan or a look at the originals.
- **Weak point:** nobody outside the project has reviewed them.
- **Not recounted:** the comparison of the texts: counted before [an error in reading the text](#trap-bar) was corrected.
- **Code:** not published.

## Naming the text

<a id="i1"></a>
### I1. Can a program name the text and the line of a small literary piece?

Earlier work: [Simonjetz and others 2024](LITERATURE.md#simonjetz2024reconstruction). We add the order of the lines, the place in the text, and the answer "I do not know this text".

- **Compared:** pieces of 5 lines and up to 5 signs, cut by the computer from tablets that are already identified, against the measure used by eBL. Labels and restored signs are hidden.
- **Result (held-out), CDLI literary pieces with a line on another tablet (267):** right text in first place 0.903 [0.869; 0.936] against 0.828, gain +0.075 [0.045; 0.109]. The line is right to within 2 in 0.896 [0.855; 0.934] of the named pieces.
- **"I know this text":** right in 0.991 of the cases, but said for only a third of the known texts. With the text removed from the collection, it is said in 0.003.
- **Control:** signs shuffled: 0.061.
- **On eBL: not proven.** 0.475 [0.344; 0.607] against 0.410, gain +0.066 [0.016; 0.131], 61 pieces. The line is right in 0.571, and we asked for 0.85.
- **Repeated:** the published code, run from the two open files, finds the same share of texts and lines as the first count.
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). CDLI: the same. eBL: 0.468 against 0.403 before, on 62 pieces.
- **Verdict: holds**, for literary pieces in CDLI only.
- **Weak point:** pieces cut by a computer are cleaner than real ones, and every text here could already be identified by somebody. eBL has 6,285 labelled lines, CDLI 85,328.
- **Code:** [manuscripts.py](src/manuscripts.py), [identify.py](src/identify.py).

## Filling gaps

<a id="g1"></a>
### G1. Can copies fill a gap, and does the program know when it is right?

- **Compared:** 21,271 hidden places of 1 to 10 surviving signs on 5,494 tablets. The program sees lines like this one on other tablets and a language model. Rivals: the same model without copies, and the closest copy alone. Restored signs are never used.
- **Result (held-out):** every hidden sign right in 0.325 [0.318; 0.333]. Without copies 0.255, closest copy 0.222, commonest sign after this neighbour 0.065. Gain +0.070 [0.065; 0.075] over the model and +0.104 [0.099; 0.109] over the closest copy.
- **Sure answers (stated chance 0.9 or more):** 11.2% of the places, right in **0.959** [0.951; 0.967]. That is +0.038 [0.035; 0.042] more places than without copies. The stated chance is off by 0.008 on average.
- **Control:** known pieces of the same tablet and near-identical records are never used as copies. With a stricter filter: 0.322 [0.314; 0.330].
- **Repeated:** the numbers come from the published code and two open files. The first count (21,108 places, 0.322, sure answers 0.966) also knew joins from the eBL website and texts from ORACC. Without them some tablets are divided differently between the halves.
- **Recounted on 2026-12-25** after [an error in reading the text](#trap-bar). Was: 0.324 [0.316; 0.332]; 10.2% of the places with a sure answer, right in 0.968 [0.960; 0.975]. The program now says "sure" a little more often and is right a little less often.
- **Verdict: holds** for the sure ninth. The other eight ninths need a person.
- **Weak point:** tested on signs that survive, with their number given. Real losses may be harder. Three quarters of the sure answers are phrases found on five or more tablets; with a single tablet behind the answer 0.930 are right. Editors may have read worn signs with the copies in hand.
- **An error:** in K.5246 the program was sure of *lip-pa-liš*, because the only copy, K.2451, has it. The tablet has *ip-pa-lis*. Copies differ, and the difference is what a scholar wants to know.
- **Code:** [manuscripts.py](src/manuscripts.py), [gaps.py](src/gaps.py), [fill.py](src/fill.py).

---

## Traps we fell into

If you test something here, check these first.

<a id="trap-glued"></a>
1. **The answer was in the photo.** Large pieces are often photographed already glued to their partner. A photo reader then "finds" the join by reading it. This produced the whole gain in [R7](#r7). In our list of 1,778 pieces, 410 are on glued photos, and so are a third of the photographed pieces with a touching join. *Rule:* before scoring, drop queries whose reading shares text with the target, and look at the photos.
2. **The leak filter measured against the wrong length.** We compared shared text with the length of the **reading**. For a large piece that share stays small even when the target is read almost completely. Compare with the length of the **target** as well.
<a id="trap-restored"></a>
3. **Editors' restorations.** Signs in `[ ]` are not on the clay. Editors fill them in from other manuscripts, sometimes from the partner itself. They make up 21.5% of the text in the database. Without them a simple search drops from 0.401 to 0.232 in top-10, and one promising pair fell from place 2 to 652.
4. **Copies instead of joins.** A search for similar text finds other tablets with the same text. Filling each other's gaps is not proof either, because a copy does that too. Always include known copies and hard copies.
5. **The number of views in a photo.** With no clay features at all, it scores 0.69 against hard copies ([C2](#c2)). Every photo feature needs this control, plus controls for date, sharpness, noise and piece size.
<a id="trap-scale"></a>
6. **Wrong scale.** A pink square on the ruler was counted as red, so 76 of 723 checked photos came out 12–29% too large. Separately, 2 cm and 5 cm rulers were confused. After the first fix no checked photo was more than 5% off. The code published here does not measure photos.
7. **Two pieces under one number.** One number we studied is two separate pieces, A and B. Numbering such as "A+1'" marks a break, so heights must not be computed across it.
8. **One tablet, two records.** One fragment number appears twice in the source file. Load data through `load()` in [common.py](src/common.py).
9. **The partner's text inside the record.** In 19 of 617 earlier pairs the record contained the partner's text. Newer pieces often have no text of their own because the site stores it under another piece of the join.
10. **Front measured against back.** Letter sizes for one candidate were taken from the back, though the front was the side being joined. Its handwriting evidence was withdrawn. The two sides of one piece differ by 6–9% (median).
11. **Matching writing before checking the body.** Similar line spacing and continuing text looked convincing until we saw that both pieces filled the same space, or that column numbers clashed. Check bodies, edges, rulings and columns first.
12. **Exploratory gains that vanish.** +0.062 became +0.004 on new queries ([R5](#r5)). A ban that lost 0 of 22 joins lost 9 of 117 on more data ([H2](#h2)).
13. **Incomplete labels.** In 186 site answers, 59 pairs belonged to one tablet, and 38 of them were missing from our labels. Seven of our "copies" are joined on the site.
14. **The same tablets in both halves.** 628 pieces fell into both the tuning and the held-out half, almost all through copies. We excluded the overlap before the final test.
15. **More correct signs need not mean better search.** Correct triples doubled in [R3](#r3), but no better search was shown, perhaps because rare signs matter most. The test was too small to rule out a useful gain.

<a id="trap-bar"></a>
16. **A bar read as part of a sign.** In lines with two languages the editors put a lone bar ` | ` between them. Our parser took it for the start of a compound sign such as `|KA×GAR|`, glued the word after it together, and let restored signs in it pass as surviving. It changed the text of 736 of 23,288 pieces. We found it on 2026-12-25 and counted T3 to T7, T13, K1, K2, K3, K6, I1 and G1 again; each says what it was before. The largest shift was in K1, five points. Entries that we cannot run in full are marked "not recounted". *Rule:* after a change in reading the text, everything that stands on it is counted again.

## Data still untouched

The main held-out half is **spent**: it cannot confirm new improvements to text search. A new claim needs new joins that neither the models nor we have seen. Before scoring, write the rule, freeze the method and check the traps above.
