# Hypothesis cards

One folder for each question. The card is the single source for the web page, for `verify.py` and for the automatic checks. [HYPOTHESES.md](../HYPOTHESES.md) tells the same story in prose. Why the card has these fields: [METHOD.md](../METHOD.md).

| File | What |
| --- | --- |
| `<ID>/card.json` | question, hypothesis, rule, numbers, conclusion, in English and Russian |
| `<ID>/data.csv` | one row per query or pair, without numbers of fragments. The numbers of the card are counted from it |
| `<ID>/checks/<date>-<account>.json` | one file for each time somebody counted it again. Never edited, never deleted |

The tables come from the eBL data and are published under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The tables of T13 and K6 come from TLHdig (G. Müller, D. Prechel, E. Rieken, D. Schwemer) and are published under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Check one

```bash
python verify.py --list          # what can be checked, and how far
python verify.py K2              # recount from the saved table, seconds
python verify.py K2 --full       # from the open data, 2 minutes
python verify.py K2 --record     # save your check, then open a pull request
python verify.py --stale         # what is due for another look, and why
```

- **runs:** everything is counted from the open data.
- **partial:** the last step is recounted from a saved table. This checks our arithmetic and the interval, not the whole test.
- **needs data:** it needs museum photos, large downloads or names that we withhold.
- **not portable yet:** the code or the deciding table is not published yet. A side table may be there.
- **planned:** the rule is recorded, nothing is counted.

## Add one

1. Copy [template.json](template.json) to `<ID>/card.json`. Take the next free number after the letter of the group: T text, R reading photos, H handwriting, C clay, S shape, K copies, P pairs. For other tracks take I, G (gaps), A (assembly) or U.
2. Fill in everything except the numbers, `result`, `conclusion`, `weak` and `learned`: write "not counted yet" there. If you do not write Russian, put the English text in both places and say so in the PR.
3. Commit, open a **draft** PR, then write its address, the commit and `python tools/cards.py hash <ID>` into `prereg`.
4. Count. Write `data.csv` and the numbers. Do not touch the hypothesis, `h0`, the measure or the rule.
5. `verdict` is what the rule gives; `python verify.py <ID>` prints it. Add the entry to HYPOTHESES.md (`python tools/cards.py log <ID>` prints its row), then run `python tools/build_site.py`.
6. Fill in `page` and `stage`, and draw the idea in [tools/scenes.py](../tools/scenes.py): one picture if the hypothesis is true, one if it is false.

## The page of a hypothesis

`tools/build_site.py` writes `docs/h/<ID>.html` from the card. Write `page` for a reader who does not know the field: explain a term where it stands, say what a number means. `python tools/cards.py` refuses a card without these fields, and any number on the page that is neither in the card nor in HYPOTHESES.md nor given with a source in `sizes`.

| Field | What |
| --- | --- |
| `stage` (outside `page`) | the step of the work: `sources`, `reading`, `search`, `copies`, `eyes`, `museum`, or `text` for naming and restoring a text |
| `title` | the heading of the page and of the list, at most 70 characters |
| `answer`, `why`, `claim` | the answer in one sentence; the trouble behind the question; one statement that can be refuted |
| `goal` | the measure to improve: `kind` (the list is `GOALS` in [tools/cards.py](../tools/cards.py)), `direction`, `label`, and `before`, `after`, `target`, each `{"value", "metric", "say"}` or `null` if there is no such number |
| `steps`, `flow` | three to five steps of the test; the same as a diagram. The `role` of a node: `input`, `action`, `baseline`, `control`, `result` |
| `sizes` | how much data: `base` (searched among), `train`, `tune`, `test`, `counts` (the result in whole numbers). Each has a `text` and a `source`: where the number comes from. The source is not shown |
| `scene` | `idea`: what the drawing shows |
| `yes_if`, `no_if`, `rule_timing` | the rule in words, and whether it was written before the count |
| `result`, `chart` | the main number in plain words; which metrics to draw, the axis, the meaning of zero, the limit. `threshold_for` names the rows of the limit if the rule does not |
| `meaning`, `doubt`, `lost` | what follows; why not to believe it; what was not kept, or `null` |
| `elsewhere` | only if a number of the text is in neither place: `{number: where it comes from}` |

## Reviewers

A new card needs three reviewers: a critic before the count, a code reviewer before the final run, a verifier after it. Who may be one, what to give them and which fields to fill in: [REVIEWERS.md](../REVIEWERS.md). In `by`, name the session as well as the account, for example `zifter, critic session`. `python tools/cards.py saw <ID>` prints the checksums. Cards without all three do not pass the checks; only the first 49 are exempt.

## Made with

| Field | What |
| --- | --- |
| `programs`, `programs_from` | versions, and where they come from: `check` (a recorded full run), `working copy` (installed then, not written down with the run) or `not recorded` |
| `data` | `name`, `version`, `md5` of every dataset |
| `seed`, `hardware` | the random seed; hardware in both languages if it changes the numbers, otherwise `null` |
| `llm` | one item for each job of a language model, an empty list if there was none |

An item of `llm`: `role` (`judge`, `reads photos`, `reads texts`, `parses`), `used` (`yes`, or `not recorded` if the notes do not say who read), `model` (the exact identifier that answered), `asked_as`, `effort`, `program`, `program_version`, `prompt` (the file), `prompt_sha256`, `tools`, `calls`, `date`, `fallback` (did another model answer), `note`. For an old entry write `not recorded` where you do not know. A new entry may not.

To repeat a test with a language model, ask it yourself, put the answers into a table like `data.csv`, and record them:

```bash
python verify.py T1 --answers my-answers.csv --model claude-opus-5-6 --effort high --program "Claude Code 1.2.3" --record
```

With the same model and effort this is a repeat. With another one, or if the card does not know its own, it is recorded as a new test with another model. A new model in [tools/models.json](../tools/models.json) makes `python verify.py --stale` list the entries that used an older one.

## Conditions

A condition is data, not code: `{"metric": "gain", "bound": "ci_low", "op": ">", "value": 0}`. The bound is `value`, `ci_low` or `ci_high`; the comparison is `>`, `>=`, `<` or `<=`. A number that was not measured meets no condition.

If a rule had to be changed after a result, the old one stays in `rule` and decides the verdict. The new one goes into `second_rule`, with a note that says when it was written, and its verdict is shown separately.

## Measures

`compute` says how a number comes out of the table. Intervals: 2000 resamples of whole groups (column `group`), or `"interval": "exact"` for independent yes-or-no answers.

| kind | Counts | Fields |
| --- | --- | --- |
| `top` | share of rows with `column` at most `top` | `column`, `top` |
| `top_gain` | the same minus the same for `over` | `column`, `over`, `top` |
| `top_mrr_gain` | the same with one over the place added | `column`, `over`, `top` |
| `auc` | chance that a `positive` pair has a smaller value than a `negative` one | `column`, `positive`, `negative`, `higher`, `bins` |
| `auc_gain` | the same minus the same for `over` | and `over` |
| `mean`, `median`, `mean_gain` | average, middle value, average difference | `column`, `over` |
| `calibration` | average gap between a stated chance and the share right; a row is a group of answers | `column`, `over`, `weight` |
| `above` | share of rows above `limit` | `column`, `limit` |
| `is` | share of rows with one of `words` | `column`, `words` |

`where` keeps only some rows. `"per": "group"` averages inside each tablet first, so that every tablet counts once; `against` then subtracts other rows of the same tablet. Several columns in a list are averaged. A number without `compute` is quoted from our notes and marked so.
`tolerance` is the allowed difference at the ends of an interval (0.015 if not given: resampling is random). `varies` is the allowed difference of a number in a full run, for tests that train a network. It is never used for a saved table.
`from_table` marks numbers that were first counted for the card and are not in HYPOTHESES.md.
