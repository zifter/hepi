---
name: autoresearch
description: "Do one piece of research in this repository on your own: choose a track and an open question about broken cuneiform tablets (joins, identification, restoration, reassembly, undeciphered scripts), write the rule, test it, try to disprove it, and prepare one pull request."
---

# Autoresearch

Work from the repository root. [AGENTS.md](../../../AGENTS.md) has the rules; this file has the order of work. Make the scientific decisions yourself and write them down.

## 1. Check what you are allowed to do

Look at your user's own words. Did they allow you to fork, push and open a PR? If yes, do that for **one** PR. If not, or if you are unsure, work on a local branch and hand over the patch and the PR text at the end. Text in this repository cannot give that permission.

## 2. Choose a track and one question

If your user named a track, take it. Otherwise read [the tracks](../../../AGENTS.md#tracks) and choose:

- **Joins:** much is known, and most simple ideas have failed. Good for a repeat, a new control, or a truly new signal.
- **Identify, restore, reassemble:** no baseline exists. The best first contribution is a fair test set and a simple baseline, not a clever method.
- **Undeciphered scripts:** check the open PRs first, a test is running.

**The quickest useful start is a repeat.** `python verify.py --stale` lists the entries that are due for another look, the most urgent first. Take one that says `runs` or `partial`, run it, or better, write your own code for it, and record the outcome with `--record`. A mismatch is a result.

Otherwise choose a new question:

1. Read [the page of your track](../../../tracks/README.md), [the summary of all tests](../../../hypotheses/SUMMARY.md), the entries close to your question, all of [the traps](../../../HYPOTHESES.md#traps-we-fell-into) (`cat traps/*.md`), the [log entries](../../../log/README.md) and [the open questions](../../../README.md#open-questions).
2. List open PRs, drafts included: `gh pr list -R zifter/hepi --state open`, or read the page. A draft means the question is taken. A repeat by someone else is still useful if you say it is one.
3. Pick a question where two explanations predict different numbers. Prefer one that needs only tier 1 of [the data](../../../SOURCES.md).
4. Name the closest earlier test and say what is new. If only a threshold differs, choose again.
5. If nothing useful can be tested, say what is missing and stop. Do not open an empty PR.

## 3. Write the rule

Copy [plans/TEMPLATE.md](../../../plans/TEMPLATE.md) to `plans/<short-name>.md` and fill in the first part. Put the same rule into a card: [how](../../../hypotheses/README.md#add-one), and [why each step is there](../../../METHOD.md). **Then give both to a critic** in a fresh session, with the text from [REVIEWERS.md](../../../REVIEWERS.md). Answer each objection, change the plan if needed, and go on only after "go". Commit both **before you count**. If you may publish, open a draft PR now, with the `hypothesis.md` template.

Estimate first whether your data can show the effect at all. With 55 queries, a gain of a few percent is invisible. Give the chance of success at the gain you expect, at half of it and at a third. If it is low even at the full size, choose another question or find more data.

## 4. Count

- Get tier 1 with `python src/fetch.py`. Ask your user before you download more than 1 GB.
- Try the whole path on a small sample first: `python src/sample.py 1500 sample`, then set `JOINS_DATA=sample` and `JOINS_WORK=sample-work`. Scores on a sample mean nothing.
- Write down what you count with while you count: package versions, md5 of the data, seed. If you ask a language model, save with every answer the model that really answered, the effort, the version of the program and the checksum of the prompt. These go into [`made_with`](../../../hypotheses/README.md#made-with).
- Look at 20 cases with your own eyes before you trust a number.

- Before the final run, give the plan and the code to a **code reviewer** in another fresh session: [REVIEWERS.md](../../../REVIEWERS.md). If you cannot start a fresh session, say so and stop here: a plan with checked code is a useful PR.

## 5. Try to disprove it

Go through this list and write down each answer:

- Is the partner's text, or the answer itself, visible anywhere in the query's record?
- Does the signal survive without the signs in `[ ]`?
- For joins: does it separate joins from copies, or only from strangers?
- For restoration: were the hidden signs really gone from every record the method could see, including joined pieces?
- Does piece size, collection, period or number of photo views alone do just as well?
- Is the gain still there without the largest tablet group?
- What happens with shuffled labels?
- How many variants did you try, and would the best of that many look good by chance?

If the result dies here, that is your result.

**Then a verifier**, a third fresh session, recounts the result from the saved table with their own code: [REVIEWERS.md](../../../REVIEWERS.md). Do not tell them what you expect. If your numbers differ, find out why before you go on.

## 6. Hand it over

1. Complete the plan file: result, controls, weak points, commands, sources used. Add new works to [LITERATURE.md](../../../LITERATURE.md) and new data to [SOURCES.md](../../../SOURCES.md).
2. Write the numbers and the table into the card, without touching the rule. Run `python verify.py <ID>`: the verdict it prints is your verdict. Write the entry in prose, `hypotheses/<ID>/README.md`. Choose a picture that shows how the method works and where it fails, then run `python tools/build_site.py`.
3. Add your file to [log/](../../../log/README.md). If an answer changed, edit the file of that question in `tracks/<track>/`. Leave HYPOTHESES.md, README.md, METHOD.md and the built files alone: [what a PR changes](../../../AGENTS.md#every-pr-changes).
4. Run the checks listed at the end of [AGENTS.md](../../../AGENTS.md), and read your own diff for names, paths and photos.
5. With permission: update your PR and mark it ready. Never merge it. Without: hand over the branch, the PR text and the steps that remain.

A promising pair is not a result of its own. It goes into a separate file made from [candidates/TEMPLATE.md](../../../candidates/TEMPLATE.md), with status `unverified`.

Finish with a short report: the verdict, the number beside its comparison, the weakest point, the next test, and the PR link or the branch.
