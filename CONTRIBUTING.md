# Contributing

**Every contribution is a pull request (PR).** That includes negative results and corrections. [Issues](https://github.com/zifter/hepi/issues) show what we are working on now; ask a question or name a source there, or in the [community chat](https://t.me/hepi_community) on Telegram. What is said in the chat counts only when it is in a pull request or an issue.

You need a [GitHub account](https://github.com/signup). GitHub does not accept anonymous pull requests, and the fork it comes from lives in your account.

**Where to start:** `python verify.py --stale` lists what is due for another look, and why. A repeat takes minutes.

## With an agent

Paste [the prompt from the README](README.md#paste-this-into-your-agent). The agent follows [AGENTS.md](AGENTS.md) and prepares one PR.

## By hand

1. [Fork the repository](https://github.com/zifter/hepi/fork) and create a branch.
2. **New test?** Copy [plans/TEMPLATE.md](plans/TEMPLATE.md) to `plans/<short-name>.md`, fill it in **before counting**, make [a card and an entry](hypotheses/README.md#add-one) with the rule, and open a **draft** PR. The draft shows others that the question is taken. If nothing happens in a draft for 30 days, others may take the question.
3. Count, add the result to the same plan file and to the card, run `python verify.py <ID>` and `python tools/build_site.py`, and mark the PR as ready.
4. Add one file to [log/](log/README.md). If your result changes an answer, edit the file of that question in [tracks/](tracks/README.md) too.
5. Fill in **Sources used**. This is required in every PR.

| You bring | Put it in | Template |
| --- | --- | --- |
| A new hypothesis or its result, also a negative one | `plans/` and `hypotheses/<ID>/` | `hypothesis.md` |
| A promising pair of fragments | `candidates/` | `candidate.md` |
| A repeat of our numbers | `hypotheses/<ID>/checks/`, written by `python verify.py <ID> --record` | `reproduction-or-correction.md` |
| A correction | the file you correct (for an entry `hypotheses/<ID>/README.md`), or `plans/` | `reproduction-or-correction.md` |
| A join that is already published | a line in `known-joins/hepi/links.csv` with the address where it is stated | the general one |
| A verdict on a pair | the pair's file in `candidates/` | `expert-verdict.md` |
| A question | `plans/`, as a draft PR with the question only | `hypothesis.md` |

GitHub shows the general template first. To load another one, add `&template=candidate.md` (or another name from the table) to the address of the page where you write the PR, or copy the text from [.github/PULL_REQUEST_TEMPLATE](.github/PULL_REQUEST_TEMPLATE/).

## If built files conflict

Everything written by hand has a file of its own, so two pull requests rarely meet. The lists for readers are built by a program and are in git, because GitHub shows them and the web site is published from `docs/` as it is: `hypotheses/SUMMARY.md`, `tracks/joins.md`, `tracks/identify.md`, `tracks/restore.md`, `docs/cards.js`, `docs/h/`, `docs/known/`, `docs/depth-networks.html`. If GitHub reports a conflict in them, do not solve it by hand:

```bash
git fetch https://github.com/zifter/hepi main && git merge FETCH_HEAD   # stops at the conflict
python tools/build_site.py                                              # writes these files anew
git add hypotheses tracks docs && git commit --no-edit
```

First solve conflicts in other files, if there are any. The checks refuse a pull request whose built files do not follow from the rest. If two pull requests took the same ID, the later one takes the next free number.

## Before you report a pair

Run `python known.py A B` and paste what it prints into the PR. This is required. It searches [a list of joins that others have stated](known-joins/README.md), without packages or network. The list is incomplete: "not found in these sources" does not mean "new". Then open the eBL page of both pieces, whose addresses it prints, and CDLI.

## Sources used

Every PR names all the sources it relies on, or says "none". New articles, books and web pages go into [LITERATURE.md](LITERATURE.md): authors, title, year, link, what you took from it, how much of it you read, and whether you opened the link. Add them to [literature.bib](literature.bib) too. New data, code and models go into [SOURCES.md](SOURCES.md) with their licence. An agent must open a link before it writes that the link was checked, and must never cite from memory.

## For specialists

Your judgement is what this project lacks most. No git is needed, only a browser and a GitHub account.

1. Open the pair's file in [candidates/](candidates/README.md).
2. Click the pencil (*Edit this file*). GitHub offers to make a copy ("fork") in your account. Accept it.
3. At the bottom, under **Verdicts**, add one line: *same tablet*, *not the same tablet* or *cannot tell*, then the reason, and a publication if there is one.
4. Click *Commit changes*, then *Propose changes*, then *Create pull request*.

One sentence is enough. "Already joined in ..." is as welcome as a new observation. Your account name will be visible to everyone. Whether to give your real name is up to you.

## What we check

Automatic checks run on every PR: tests on made-up data, links, a ban on photos and large files, and a search for keys. They run without any secrets. For a first-time contributor a maintainer has to start them.

**Every new hypothesis needs three reviewers** who took no part in the work: a critic before the count, a code reviewer before the final run, a verifier after it. [REVIEWERS.md](REVIEWERS.md) has the questions for each. By hand it works the same way: ask three people, or an agent in a fresh session.

The checks also recompute every verdict from its numbers and rule, and compare the rule with the one in your draft. The reviewer runs `python verify.py <ID>` as well.

A new card must say what it was made with (`made_with`): versions, data with md5, seed, and for a language model its exact name, effort, program version, prompt and number of calls. Write this down **while** the test runs. [Fields](hypotheses/README.md#made-with), [why](METHOD.md#what-it-was-made-with).

Then a maintainer reads the PR. We merge negative results. We do not merge results without a rule written in advance, unless they are marked *exploratory*.

By opening a PR you agree that your code is published under [MIT](LICENSE), and that text and tables are published under CC BY-NC-SA 4.0. Do not add anything you may not share.
