# A language model reads Hittite lists

Status: done

## Rule, written before counting

The rule stood in private notes before the first answer, so nobody outside can check that. This is a shorter English version made after the count; limits and conditions are the same. By our own scale the result is therefore *exploratory*.

- **Card:** [hypotheses/T14/card.json](../hypotheses/T14/card.json)
- **Hypothesis:** given the 50 candidates of the search of T13, Claude Opus 5.6 puts a piece of the same tablet first more often than that search and than the best variant of K6 do. **H0:** the gain is not above zero.
- **Track:** joins.
- **Question:** does a language model that reads Hittite texts pick the right piece from a list better than our programs?
- **Closest earlier test:** [T1](../hypotheses/T1/README.md), the same on 55 Babylonian lists. New here: another language, stronger rivals, no restored signs, the model is told that the right piece may be missing, every tablet counts, also those whose list lacks the right piece.
- **Data:** TLHdig 0.4, the tablets of [T13](../hypotheses/T13/README.md). Tuning part and held-out part, one query for each tablet, drawn from the queries whose list has the right piece.
- **Already seen:** T13 had been counted on the held-out part. The variant of K6 was chosen on the tuning part and had not been counted on the held-out one. The model had seen neither part.
- **The number that decides:** the right piece in first place, tuning and held-out part together, every tablet with the same weight, against T13. The result of a tablet is multiplied by the share of its queries whose list has the right piece; tablets without such a query are zero for everybody.
- **What differs:** everything between a reader and a program: the model reads words and knows about Hittite texts, the programs compare signs, places and habits. The test does not say which of these helps.
- **Sizes:** 21,141 pieces are searched. Tuning part: 100 lists drawn at random and 59 tablets without the right piece, the same share as in the whole part. Held-out part: 184 lists and 99 tablets without. Together 442 tablets. Pieces of tablets locked for later tests were taken out of the lists (696 pieces). One wording of the task, not tuned.
- **Two stages.** First the tuning lists. Stop if the model beats K6 there by no more than 0.03 inside the lists, or if the mixed signs fail. Only then the held-out lists.
- **Success if** all of this holds for both parts together: the gain over T13 is at least 0.05 and its lower end above 0; the lower end of the gain over K6 is above 0; the controls below hold; at least 90% of the answers are there.
- **Failure if:** stop after the first stage, or the upper end of the gain over T13 is below 0.05. Everything else is *not proven*.
- **Who counts:**
  - A refusal, an unreadable answer, another model or tools within reach count as wrong and are not asked again. A lost connection is no answer and is tried again, three times at most.
  - Intervals: resampling of tablets, 10,000 times; beside it, resampling of whole compositions. `verify.py` uses 2,000, so ends of intervals may differ in the third digit.
- **What this test can detect:** the whole rule comes out in 0.84 of the runs if the true gain over T13 is 0.10, in 0.41 at 0.07, in 0.14 at 0.05 and in 0.02 at 0.03. Worked out with the real weights of the tablets; how often the model loses a list was taken from an earlier Babylonian try. The script is not published.
- **Controls:**
  - *Mixed signs:* in 30 of the tuning lists the signs of all candidates are mixed among them. 7 or more hits cancel the test. The first draft said "more than 3", which would have cancelled an honest test in 0.26 of the cases; it was changed before the first call, after the traces of layout had been measured.
  - *Memory:* the model sees one text and is asked for its number, its CTH number and its joins. Without the tablets it knows, and without lists whose reason has a number of an edition, the lower end of the gain over T13 must stay above 0.
  - *Copies* are counted apart. *Lists without the right piece,* 30, only to look: they decide nothing.
- **Leaks:** the pieces were edited after they had been joined. Hidden from the model: restored signs, all numbers, names of sides, numbers of lines, marks of damage. Lines without a surviving sign are dropped in every text: left in, they give the right piece away in 0.284 of the lists. The reading of every sign is chosen by a program from its neighbours, not by the editor. A program that sees layout and size but no signs must not find the right piece in more than 0.10 of the lists.
- **Variants:** one.

## Changes to the rule

- **2026-12-27, before the first call.** The layout program first gave 0.116 [0.082; 0.154], above the limit. The marks of damage were then removed and it gave 0.086 [0.055; 0.120]. The limit stayed, but the texts were changed after a measurement and measured again on the same tablets. The trace is weaker, not gone.
- **2026-12-27, after 6 of the first 130 answers.** The rule "only Claude Opus 5.6 may appear in the list of models" marked all six as bad. The other model in that list, Claude Haiku 5.5, had only made up a name for the session, in a separate request of Claude Code. The new rule: "another model" means a note of a replacement, or any message of the main answer from another model. The side request was then switched off. The six answers were read again from the saved text, not asked again. For them the model follows from the recorded use, not from a label on each message. Nobody had compared them with the right answers. Four calls that were cut off when the program stopped were asked again.
- **2026-12-27, after the tuning part and before the held-out one.** Two side counts were added; they decide nothing. (a) Without tablets where the two halves of one line stand apart on the two pieces: the verifier had found that such lines had not all been removed, although the task says so. The task was not changed. (b) Without lists whose reason names a work, a king or an edition.
- **After the result.** The count without rightly named CTH numbers and the worst case. They are marked as such wherever they are quoted.

## Reviewers

All three roles must have seen the published form before this is merged. That has not happened yet.

- **Critic,** 2026-12-27, before the first call, on the private plan and code: first "go after changes", then "go". Asked for the two stages, the milder limit for mixed signs, intervals by composition and one rule for bad answers. Also judged the change after 6 answers, without looking at who was right.
- **Code reviewer:** none apart from the critic, who read the private code too. The published code is an English rewrite. Run on the private working files, it gives the same texts, lists, order of candidates and scores of K6, and the same counts.
- **Verifier,** 2026-12-27, after each of the two stages, with their own code from the saved answers: the same counts, a gain over K6 of 0.143 [0.104; 0.183] and over T13 of 0.193 [0.153; 0.234]. The same verdict.

## Result

- **Right piece first:** 144 of 284 lists, K6 71, T13 49. Over all 442 tablets +0.143 [0.105; 0.183] over K6 and +0.193 [0.153; 0.233] over T13.
- **Held out alone:** 97, 51 and 35 of 184.
- **Controls:** mixed signs 2 of 30. Without known tablets +0.174 [0.134; 0.216] over T13. No bad answer and no refusal among 628.
- **Worst case, after the result:** +0.031 [0.001; 0.058] over K6 from the published table, 111 lists free of doubt. The verifier's own version, with 113 such lists, gave [0.002; 0.060].
- **How it wins:** the verifier read 25 of the 55 held-out wins over K6, drawn at random. In 12 the model had rightly seen where the piece belongs in the text, checked against the edition. 5 rested on rare names and words, 3 on common formulas, 4 were weak guesses with a stated chance below 0.2, and 1 had a wrong reason.
- **Verdict: holds,** for lists in which the right piece is known to be.
- **Weak points:** [T14](../hypotheses/T14/README.md).
- **To repeat:** `python verify.py T14` recounts the table. The lists come from `python src/hit_judge.py`, after the steps of T13 and K6. They will not be quite the same as ours: our search had also learned from joins that we cannot pass on, and 15 more pieces were kept out for another test. Asking the model costs 628 calls, and it never gives exactly the same answers.

## What would settle more

1. Several hundred lists without the right piece: only they can tell how far a stated chance can be trusted in a real search.
2. Pieces edited apart, whose join was published after the model had been trained. That tests memory and the trace of the edition at once.

## Sources used

[TLHdig 0.4](../SOURCES.md#tier-2-text), the eBL text snapshot of 2023 (the search of T13 learned from it), Claude Opus 5.6 through Claude Code. No articles.
