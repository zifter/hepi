# The size of a tablet and its find-spot

Status: done

## Rule, written before counting

The rule stood in private notes before the count, so nobody outside can check that. Hypothesis, limits and conditions are the same here. One of its four outcomes is folded into *not proven*: "the lot is linked to the size of the pieces, but it is not shown that the tablets themselves are alike". It did not occur.

- **Card:** [hypotheses/S7/card.json](../hypotheses/S7/card.json)
- **Hypothesis:** among the measured records of Uruk, mostly broken pieces, of one period, genre, museum and group of publication, two records from one field lot are closer in thickness, width and height than records from different places: the score is at least 0.55. **H0:** inside such a layer the sizes have nothing to do with the lot: 0.50.
- **Track:** joins.
- **Question:** are tablets from one spot of a dig alike in size?
- **Closest earlier test:** none here. Whether the find-spot tells a join from a copy was looked at in private notes: it does not.
- **Data:** the CDLI catalogue, tier 2. Seen before the count: which fields are filled, and what the test can detect on shuffled sizes. While looking for double records, the critic also saw a list of records of one lot with the same three sizes. It was not compared with chance and not used to choose anything.
- **The number that decides:** the score for three sizes on the held-out half. For a tablet i, another one j of its lot and a stranger k from another place: the share of k that are further from i than j is. 0.5 is a coin toss.
- **What differs:** the lot. With it may differ: pieces of one tablet, how the clay broke, who measured.
- **Sizes:** nothing is trained and nothing is chosen. Tuning, only to find mistakes: 1,615 tablets, 121 lots, 103 places. Test: 1,670 tablets, 160 lots, 124 places.
- **Success if:** three sizes give at least 0.55 with the lower end above 0.50; the lower end is above 0.50 for thickness alone too, and for both in lots of 10 or more.
- **Failure if:** the upper end for three sizes is below 0.55. Everything else is *not proven*.
- **The held-out half stays closed if** the upper end for three sizes on the tuning half is below 0.55. It was 0.636, so the half was opened.
- **Who counts:**
  - A lot is the main field number. A place is all lots that the catalogue ties by "Fundstelle wie W ...", "same locus as W ...", "s. W ..." or by the same square with the same remark, except general remarks such as "Hoffüllung".
  - Layer: period, genre, museum, group of publication ("unpublished" is one group, 617 of the 1,670 held-out tablets). Strangers come from another place and another square, and from lots with two tablets or more.
  - Distance: logarithms of the sizes, each divided by its spread inside the layers. For thickness alone a stranger must have an area within 1.5 times that of j; at least 3 must be left. The limits of the next line are set before this choice, so after it one place can weigh more.
  - At least 5 strangers from at least 4 places; one place has at most a quarter of their weight.
  - No pair counts if it has one museum number, letters included (IM 1,a and IM 1,b are two numbers), one sub-number with different letters (11a and 11b), or a remark about a possible join. Pieces from different lots that are joined are left out.
  - Mean over tablets, then lots, then places. Intervals: resampling of places. Halves by a checksum of the name of the place.
  - Rules of the code that the private plan did not spell out, found by the verifier and the code reviewer:
    - a square with "?" is no square, and a museum number without a digit is no number;
    - only objects listed as tablets, with all three sizes given and without "?"; a second record with the same museum number and sizes is dropped (2 records);
    - places are also tied by "wie 19900", without the W;
    - "lots of 10" means 10 records in one layer and one half; "two tablets or more" for strangers is counted in the half;
    - a remark about a possible join is found by a pattern, which misses some wordings, and takes the tablet out of all pairs;
    - the lists of places (ranks.csv) do not leave out the pairs that the main count leaves out (one museum number, one sub-number, or a remark about a possible join); they are under 2% of the pairs;
    - a stranger exactly as far as j counts as half; all lexical lists are one group of publication, "CDLI Lexical" (156 of the 1,670 held-out tablets); a "?" after a period or museum is ignored.
- **What this test can detect:** if the place explains 15% of the spread of the sizes, the whole rule comes out in 0.69 of the runs, at 20% in 0.69, at 30% in all 16. From 16 runs on shuffled sizes with a planted effect; not in the published code. A miss of thickness alone therefore proves nothing.
- **Controls:** lots of 10 or more, against pieces of one tablet; thickness among pieces of similar area, against similar breakage; shuffled sizes.
- **Leaks:** no place is in both halves.
- **Variants:** one.

## Changes to the rule

None after a result. The critic's changes came before the count: large lots became a condition, records with one museum number stopped counting as a pair, lots with the same description became one place, the halves were made again, and the usefulness for finding the place became a side number.

**Correction to the description, 2027-01-02.** “All pairs” above was too broad. The museum number, sub-number and possible join checks apply to the two records from one lot (`i`, `j`). A record flagged for a possible join can still be a stranger (`k`). [The repeat](../log/2027-01-02-s7-cdli.md) also checked what happens if flagged strangers are excluded. The original rule and scores stand.

## Reviewers

- **Critic**, 2026-12-26, before the count: first "correct it", then "go" for the tuning half. The critic read the code twice. The first version had errors, among them a limit on the weight of one place that did not work; in the second none was found that changes a deciding number. One last change, asked for by the critic, was not read again before the count: records with one museum number are no pair (1,621 tablets became 1,615, and 1,675 became 1,670).
- **Code reviewer: not between the two halves, although our order asks for one.** The published version, written anew, was read by a code reviewer after the count, with the held-out numbers known. That does not replace the missing step.
- **Verifier**, 2026-12-26, after the count, with their own code: 0.575 [0.542; 0.610] blind, 0.576 after the two unwritten rules were known. The same verdict.

Findings and answers: [the card](../hypotheses/S7/card.json).

## Result

- **Three sizes: 0.576 [0.543; 0.610]**; thickness 0.543 [0.510; 0.576]; in lots of 10 or more 0.582 [0.549; 0.615] and 0.547 [0.516; 0.578].
- Shuffled sizes: 0.501 on average, 95% of 200 runs from 0.473 to 0.532 (not in the published code).
- **Verdict: holds.** The link is weak, its cause is not known, and the look is not enough to name the place.
- Counted after the result: without neighbouring museum numbers 0.539 [0.499; 0.579] on 82 places, the same tablets with all pairs 0.551 [0.513; 0.588]; the whole rule in 8 of 20 other halves; the stricter count of the code reviewer 0.579 [0.546; 0.612], thickness 0.537 [0.506; 0.568], rule still met.
- Side number of the private count, planned before: with strangers only from lots whose field number is at most 500 away, 0.571 [0.532; 0.609], 1,058 tablets (not in the published code).
- Rooms at Nuzi: 0.534 [0.482; 0.588]. No link was shown; the test was too small to see a weak one.
- Weak points: [S7](../HYPOTHESES.md#s7).
- To repeat: `python verify.py S7`, or `python verify.py S7 --full` after `python src/fetch.py text --only cdli`. About a minute.

## Sources used

The CDLI catalogue, dump of August 2022 ([SOURCES.md](../SOURCES.md#tier-2-text)). No articles, no language model in the test; AI agents wrote the code and reviewed it.
