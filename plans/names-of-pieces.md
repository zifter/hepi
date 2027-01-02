# The series of a piece that had no name

Status: done

## Rule, written before counting

The rule stood in private notes before the count, with checksums of the plan and the code, so nobody outside can check that. This is a shorter English version made after the count; the limits are the same. In the card one failure, of condition 1 or 2, already means *fails*; in the private plan both had to fail. Neither happened. Because the rule was not public before the count, the result is *exploratory* by our own scale.

- **Card:** [hypotheses/I2/card.json](../hypotheses/I2/card.json)
- **Hypothesis:** on real pieces that specialists named after 2023, a program that compares the surviving signs with named tablets puts the right series first for more than half of the pieces and more often than the eBL way does; it is sure of at least 10% of the pieces, and more than 80% of its sure names are right. **H0:** at least one of these is not so.
- **Track:** identify.
- **Question:** can a program tell which series an unnamed piece belongs to?
- **Closest earlier test:** [I1](../hypotheses/I1/README.md), on pieces cut by a computer from tablets already identified. New here: real pieces, the series instead of the text and the line, and a rule for the sure names.
- **Data:** 441 pieces of the eBL snapshot of 2023 that had no name then, with no mention of one found in the old record (a wider search later found one in older records for 48), and whose eBL record names a series now. Signs as read in 2023, only surviving ones, at least 10. Five records that are composite texts and no pieces were taken out before the count.
- **The numbers that decide:** the table below.
- **What differs** from the eBL way: six measures instead of one (runs of one to three signs shared with the whole series, with the best tablet, with the best three, a cosine, a linear separator, the best lines), and trees that turn them and the length of the piece into one confidence, averaged over nine splits. The test does not say which of these helps.
- **Sizes:** searched: 5,248 named documents of 710 series. Trained and tuned on 4,115 other named pieces, each time without the piece's own tablet. Tested on 441 pieces from 428 tablets, 318 of them for the first choice, at most 10 of one series.
- **"Sure":** the lowest confidence at which 95% of the names were right on those other pieces and, with the right series removed, no more than about 0.5% were false. A program chooses it, not a person.
- **Who counts:** the right answer is the series in the genre of today's eBL record. If there are several, any of them is right. A part instead of the whole is right, the whole instead of a part is not.
- **Leaks:** the tablets of the questions are out of the library and the training, with all neighbours by stated joins. A document that holds 95% of the runs of a piece is taken out too, but only for pieces with at least 60 different runs; it may be the same piece under another number.
- **Variants:** four, one decides. The others, named as side counts in advance: the library of 2023, and the library with manuscripts and with cleaned composite texts of the eBL corpus.

| Condition | Met | Failed |
| --- | --- | --- |
| 1. Right series first, 318 pieces | the lower end above 0.5 (177 or more) | the upper end below 0.5 (141 or fewer) |
| 2. Sure names, 441 pieces | at least 45, and the lower end of the share right above 0.8 | fewer than 9, or the upper end below 0.8 |
| 3. Gain over the eBL way, 318 pieces | the lower end above 0 | |
| 4. Controls: right series removed; 400 letters, accounts and royal inscriptions; signs shuffled | the lower end of the share of sure names not above 1%, in each | the lower end above 1% in any |

| Outcome in the plan | When | In our words |
| --- | --- | --- |
| The count is void | 4 failed | not proven |
| Fit for use | 1, 2, 3 and 4 met | holds |
| **Only the list of sure names is fit** | 2 and 4 met | not proven |
| Does not work | 1 and 2 failed (in the card: 1 or 2) | fails |
| Not proven | everything else | not proven |

**Why the third outcome is "not proven" here.** The card holds all four conditions, as the plan did, and "holds" needs all of them. A card with the second condition alone would say "holds", but it would be a claim cut to fit after the result. [`src/sure_names.py`](../src/sure_names.py) prints the outcome of the plan beside the verdict.

- **What this test can detect:** from a rehearsal on 1,108 other pieces named after 2023, whose old record had a hint or whose signs had changed. Right series first 42.2% with at most 10 pieces of one series, sure names 160, of them 153 right. The list was expected to pass in 36% to 59% of the cases, depending on how alike the two groups are. For "fit for use" there is only a judgement from a first rehearsal, about 3%; that forecast was later withdrawn.

## Changes to the rule

All before the count, after a rehearsal; the first and the third after the code review. Nobody had looked at the answers of the 441 pieces.

- **The control of false names.** First: no more than 1% in each. Then: void only if the lower end is above 1%. Reason: the code reviewer worked out that a sound program would fail the first wording by chance in 9% to 37% of the runs. The result, 6 of 441 or 1.4%, passes the second wording and would not have passed the first. The table of the private plan still had the first wording on the day of the count; that the second one holds was written down before it.
- **The control of shuffled signs.** In the first private plan shuffled signs were to put the right series first no more often than the commonest series plus 5 per 100, or the count was void. The first rehearsal gave 17%, and the condition was dropped, because the kinds of signs alone show the genre; only the sure names are checked now. The count gave 19.8% and would have been void by the first wording. A control with the bare frequencies of signs was dropped for the same reason.
- **Nine splits instead of one.** With one split the number of sure names in the rehearsal moved between 77 and 137.
- **The library of today decides, not that of 2023,** because this is how the program would be used. It had done better in tuning and rehearsal.
- **The limit of 10%** for the sure names was questioned by the code reviewer as too strict. The owner of the project kept it.

**The public issue is no record of the rule.** [Issue 48](https://github.com/zifter/hepi/issues/48) names the two limits for the sure names as a plan. It was opened on the day of the count about 17 minutes after the deciding numbers had been saved, and it does not name the first condition.

## Reviewers

- **Critic**, 2027-01-01, before the count, on the first private plan: "count after changes". The main changes that followed: this group of pieces became the main test, and a condition on the sure names was added. The critic did not see the final table.
- **Code reviewer**, 2027-01-02, before the count: first no, then, after changes, "may be run". Repeated the rehearsal with the final code and worked out every outcome of the table again.
- **Verifier**, 2027-01-02, after the count: repeated the deciding count, the same numbers; read all 58 sure answers; "believe it, with a reservation". The reservation is in [the entry](../hypotheses/I2/README.md#why-the-list-is-fragile).
- **The published form** was read by three other sessions after the result. Findings and answers: [the card](../hypotheses/I2/card.json).

## Result

- **Sure names:** 58 of 441, right 53: 91.4% [81.0; 97.1]. Met, with nothing to spare.
- **Right series first:** 147 of 318: 46.2% [40.6; 51.9]. Neither met nor failed.
- **Gain over the eBL way** (113 of 318): +0.107 [0.065; 0.148]. Met.
- **Controls:** 6 of 441, 2 of 400, 0 of 441. Met by the wording in force.
- **Verdict: not proven.** Outcome in the plan: only the list of sure names is fit.
- Weak points: [the entry](../hypotheses/I2/README.md).
- To repeat the last step: `python verify.py I2` and `python src/sure_names.py`.

## Sources used

The [eBL snapshot of 2023](../SOURCES.md#ebl-text-snapshot-2023), [records of the eBL site](../SOURCES.md#newer-ebl-signs-and-joins-not-available-from-us-yet), the CDLI catalogue and texts ([tier 2](../SOURCES.md#tier-2-text)). [Simonjetz and others 2024](../LITERATURE.md#simonjetz2024reconstruction) for the rival. No language model named any piece; AI agents wrote the code and reviewed it.
