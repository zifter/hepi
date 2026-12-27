# How we reason

Every question goes through the same steps, and each has a field in its [card](hypotheses/README.md). The aim is simple: make it hard to fool ourselves, and easy for others to catch us. A card should take about 15 minutes.

| Step | What to write | Who checks it |
| --- | --- | --- |
| Observation and question | What made you wonder | a person |
| Hypothesis | **One** statement that a number could prove wrong | a person |
| Prediction | What you will see if it is true, and what if it is not | a person |
| H0 and H1 | "No effect", and its opposite | a person |
| Other explanations | What else would give the same number: a copy, a leak, the photo. One control for each | script: the controls hold; person: none is missing |
| Plan | Data, what counts as independent (usually a tablet), the number that decides, the smallest effect that matters, what the test can detect, how many variants | script and person |
| Rule | Conditions for success, for failure, and for the controls | script |
| Result and verdict | The numbers. The verdict follows from the rule | script |
| Repeats | Who counted again, when, with what outcome | script |
| What changed | What we now believe, and the weak point | a person |

**The verdict is computed.** *Holds:* every success condition and every control is met. *Fails:* a failure condition is met. Everything else is *not proven*, also when a number is missing. A small test that finds nothing is *not proven*: finding nothing is not the same as showing that nothing is there.

## One example

[T4](hypotheses/T4/README.md), line layout.

- **Observation.** Two pieces side by side share lines: where one breaks off, the other goes on.
- **Hypothesis.** Knowing the layout of the lines puts the true partner first more often.
- **H0.** Once restored signs are removed, layout adds nothing.
- **Other explanation.** Editors restored the line ends *from the partner*. Control: use surviving signs only.
- **Rule.** Success: the lower end of the gain on surviving signs is above 0. Failure: its upper end is below 0.05.
- **Result.** With restored signs +0.056 [0.026; 0.090], which looks like a success. On surviving signs +0.007 [−0.004; 0.019].
- **Verdict.** The upper end, 0.019, is below 0.05: *fails*. Most of the gain came from the restorations.

Written as data, the rule is `{"metric": "gain_clean", "bound": "ci_low", "op": ">", "value": 0}`.

## The rule comes first

1. Commit the card without numbers and open a **draft** pull request.
2. Write the address of the draft, the full commit id and the checksum of the rule (`python tools/cards.py hash <ID>`) into `prereg`.
3. Count. The automatic check then looks at the recorded commit. It must come before the result, hold no numbers, and have the same hypothesis, H0, measure and rule. A squash merge drops the commits of a branch, but GitHub keeps them under `refs/pull/<number>/head`, and the check fetches them from there.

**This proves** that the rule stood in a public pull request before the numbers did, and did not change. **It does not prove** that nobody had counted in private before. Dates inside commits can be forged; the time at which GitHub shows the draft as opened is better evidence. If the pull request is gone, the check says that it cannot tell.

## Three reviewers

Before the count a **critic** attacks the hypothesis and the method. Before the final run a **code reviewer** checks that the code does what the plan says. After it a **verifier** recounts the result with their own code and compares the text with what was measured. None of them took part in the work: [REVIEWERS.md](REVIEWERS.md). The commit that you record in `prereg` already holds the critic's "go".

## How strong is it

The level is computed too.

- **Exploratory:** no public record of the rule from before the result, or the rule changed, or many variants were tried without a correction, or their number is unknown.
- **Preregistered:** recorded first, unchanged, variants counted.
- **Independently repeated:** also came out with new data, or with someone else's own code. Running our code again checks our arithmetic, not the claim.

**The first 49 entries are exploratory;** the first preregistered one is [S6](hypotheses/S6/README.md). [S7](hypotheses/S7/README.md) and [S8](hypotheses/S8/README.md) are exploratory too: their rules stood in private notes. Some of the rules of the 49 were written before counting, but in private notes, so nobody outside can check that. For the others the rule was put into this form afterwards; the card says which. We applied one common rule to these and did not adjust it to the old verdicts. Where the two disagree, the card shows both.

## Time to look again

`python verify.py --stale` lists entries in this order: the data, code or rule changed after the last check; the last check did not match; the entry rests on an error corrected since; a known trap touches it; the test was too weak; there are new data or methods; the language model has a newer version; its version was not recorded; nobody rechecked it; the last check is older than 180 days.

## What it was made with

Every card says what a repeat needs: programs with versions, datasets with version and md5, the random seed, and the hardware if it changes the numbers. If a language model judged pieces, read photos or took texts apart, the card names the exact model, the effort, the program and its version, the prompt and its checksum, the tools, the number of calls, the date, and whether another model answered in its place. A model that helped to write code is not part of the test and is not listed.

What nobody wrote down at the time is given as "not recorded". We do not guess. New entries must record everything.

The newest models we know of are in [tools/models.json](tools/models.json), a list kept by hand. An older model does not cancel a verdict; it asks for another count. A count with another model or another effort is a new test: it gets its own file in `checks/` and never counts as "does not match".

## What a script cannot tell

It checks the order, the arithmetic and that nothing is left out. It cannot tell whether the data are right, whether this is the right measure, or whether an explanation was forgotten. That is what [the three reviewers](REVIEWERS.md) are for.

## Is the pair already known?

Every pair that a method puts forward goes through `python known.py A B` before anyone hears of it, and its output goes into the PR. For a list, use `python known.py --file pairs.csv`. It searches [joins stated by others](known-joins/README.md) and always names the source.

- **"Not found in these sources" is the strongest answer it gives.** The list is incomplete, so a person still opens the eBL pages of both pieces.
- **An empty field is not an answer.** The `joins` field of the eBL snapshot of 2023 is empty for all 23,288 pieces. We took that for "no join known" and overlooked an old one.
- **Use it after the search, never inside it.** Training on the list, or choosing settings with it, spoils every later test.

## Background

Claims must be open to refutation: Popper, *The Logic of Scientific Discovery* ([edition of 2005](https://doi.org/10.4324/9780203994627)). Rule first: [Wagenmakers and others 2012](https://doi.org/10.1177/1745691612463078), [Nosek and others 2018](https://doi.org/10.1073/pnas.1708274114). Small tests mislead: [Button and others 2013](https://doi.org/10.1038/nrn3475). Many tries produce false finds: [Simmons and others 2011](https://doi.org/10.1177/0956797611417632), [Benjamini and Hochberg 1995](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x). We checked these records in Crossref and have not read the works in full for this page.
