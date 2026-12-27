# Three reviewers for every hypothesis

Nobody checks their own work. Every new hypothesis passes three reviewers, in this order. Each one is a person or an agent in a **fresh session** that wrote no part of what it reviews, and no two roles go to the same reviewer.

| Order | Reviewer | When | Looks at | Must be able to say |
| --- | --- | --- | --- | --- |
| 1 | **Critic** | before anything is counted | the hypothesis, the rule and the method | "This test can prove the claim wrong, and it tests this claim and no other" |
| 2 | **Code reviewer** | after the code is written, before the final count | the code and the plan | "The code does what the plan says" |
| 3 | **Verifier** | after the count, before anyone hears the result | the saved table, the numbers and the text | "I got the same numbers with my own code, and the text claims no more than was measured" |

**Any of them can stop the work.** Each objection is written down with an answer. If the rule, the code or the table changes afterwards, that review no longer counts and is done again: the card keeps a checksum of what the reviewer saw.

**Why.** [T7](hypotheses/T7/README.md) was described as "search through other copies of the text helps". The test compared two programs that differed in seven groups of clues, so it could not show which of them helped. A critic would have asked this before the count.

## Give the reviewer

The plan, the card, and the code or the table for its step. **Do not give your own opinion of the result, and do not say what you hope for.** Never give it the answers of a held-out set.

## 1. Critic

> You did not write this plan. Find out why it could mislead us. Read the plan, the card, METHOD.md and the closest earlier test. Nothing has been counted yet; do not count it either. Answer each question:
>
> 1. What exactly differs between the two sides of the comparison? If more than one thing differs, the claim must name them all, or each needs its own comparison.
> 2. Is the hypothesis one statement that this number can prove wrong? Do H0, the rule and the measure speak of the same thing as the hypothesis?
> 3. What else would give the same number: copies, leaks, restored signs, the photo, the size of a piece, the way pairs were chosen? Is there a control for each?
> 4. How many pieces are searched, how many cases train the program, how many choose its settings, how many test it? Is one tablet kept out of two of these sets? Can a test of this size see the smallest effect that matters?
> 5. Where do the right answers come from? Did a person check them, or did a rule assign them?
> 6. Was it tested before, here or in print?
>
> End with "go" or "stop", and the list of objections.

## 2. Code reviewer

> You did not write this code. Decide whether it does what the plan says, no more and no less. Read the plan first and write down what you expect, then read the code line by line.
>
> 1. Name each quantity the code computes and compare it with the words in the plan: what is measured, on which pieces, between what.
> 2. Follow the data: does an answer, a restored sign, a remark or the partner's text reach a feature? Does a tablet stand on both sides of a split?
> 3. Check what is dropped or filled in silently: missing values, failed cases, ties, duplicates.
> 4. Run it on a small case whose answer you worked out by hand, and on shuffled answers, where the effect must vanish.
> 5. Check that the seed, the versions and the number of variants are recorded.
>
> End with "go" or "stop", what you ran, and the list of findings. Do not run the final count.

## 3. Verifier

> You did not take part in this test. Do not trust the summary. Start from the saved table and the rule.
>
> 1. Write **your own** short code for the deciding number, its interval and the controls. Do not import the author's code.
> 2. Work out the verdict from the rule yourself.
> 3. Compare every sentence of the claim, the result and the conclusion with what was compared. Does the text name a cause that was not tested apart from the others?
> 4. Check that each "per 100" stands beside the real counts, such as 160 of 347, and that the sizes are given: searched, trained, tuned, tested.
> 5. Look at 20 cases, right and wrong ones.
>
> End with your numbers, your verdict, "go" or "stop", and the list of findings.

## In the card

Field `reviewers`, one block for each role: `by`, `kind` (`person` or `model`), for a model also `model`, `effort` and `program_version`, then `date`, `decision` (`go` or `stop`), `saw`, `findings` (each with `what` and `answer`; an empty list means that nothing was found). The code reviewer adds `ran`. The verifier adds `numbers` and `verdict`. `python tools/cards.py saw <ID>` prints the checksums for `saw`.

The script checks that all three are there, that they are three different reviewers, that they came in this order, that they saw the present rule, code and table, and that the numbers of the verifier agree. **It cannot check** that a reviewer was truly independent or careful.

The first 49 entries are older than this rule. A new entry cannot skip it.
