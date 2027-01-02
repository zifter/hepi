# Hypothesis cards

One folder for each question. The card is the single source for the web page, for `verify.py` and for the automatic checks. The entry beside it, `<ID>/README.md`, tells the same story in prose. All of them in one table: [SUMMARY.md](SUMMARY.md), built from the cards. Why the card has these fields: [METHOD.md](../METHOD.md).

| File | What |
| --- | --- |
| `<ID>/card.json` | question, hypothesis, rule, numbers, conclusion, in English and Russian |
| `<ID>/README.md` | the entry in prose: what was compared, result, controls, verdict, weak point, code. [How to read it](../HYPOTHESES.md#how-to-read-this-page) |
| `<ID>/data.csv` | one row per query or pair, without numbers of fragments. The numbers of the card are counted from it |
| `<ID>/checks/<date>-<account>.json` | one file for each time somebody counted it again. Never edited, never deleted |
| `<ID>/checks/<date>-<account>-added-<name>-<mode>.json` | one file for each count [with new material](#new-material) |

The tables come from the eBL data and are published under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The tables of T13, K6 and T14 come from TLHdig (G. Müller, D. Prechel, E. Rieken, D. Schwemer) and are published under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). So are the tables of S6 and S8, derived from HeiCuBeDa: Mara, Hubert, 2019, "HeiCuBeDa Hilprecht - Heidelberg Cuneiform Benchmark Dataset for the Hilprecht Collection", [https://doi.org/10.11588/data/IE8CCN](https://doi.org/10.11588/data/IE8CCN), heiDATA, V2.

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

For a full run, list the input files and how to get them in `needs.files`. The eBL snapshot is included by default. Set `"snapshot": false` in `needs` if the test uses no snapshot, as in [S7](S7/card.json). The report and the check record give the md5 of each declared input. For T13 and K6, keep only the listed archive in `data/tlhdig/`. The [reader](../src/hit_read.py) takes the first `TLHbasis*.zip` in name order.

## New material

Found new pieces, joins or copies? Put them into a folder and count an old question again:

```bash
python tools/addition.py my-joins                              # is the format right? prints the md5 of every file
python verify.py T7 --add my-joins --to test --plan            # only say what would change
python verify.py T7 --add my-joins --to test --by your-account # say it, then count
```

| `--to` | What the new material is for | What it can show |
| --- | --- | --- |
| `train` | more cases to learn from; the check stays the same, row for row | does more training help? No new proof, the check was used before |
| `test` | new tablets to test on; program and settings are frozen | an **independent check**, if there are at least 30 new tablets. Independent means that no match with old or tested tablets was found, by number or by text; short, changed or cut texts can be missed. New and old tablets are shown apart, never as one number |
| `search` | more pieces to search in; the program is frozen and both sides of the comparison are counted again | does the result hold in a larger collection? No new proof |

The folder holds `addition.json` and at least one kind of data:

```json
{"name": "my-joins", "version": "1", "date": "2027-01-31", "licence": "CC BY 4.0",
 "source": "Who published it, where", "url": "https://example.org",
 "files": {"fragments.json": "<md5>", "pairs.csv": "<md5>"}}
```

- `fragments.json`: a list of pieces, each written like a record of the eBL snapshot. Remarks such as "+ K.123" are read as joins, as in the snapshot.
- `pairs.csv`: `a,b,kind,type,sure,source`. `kind` is `join` or `copy`; `type` of a join is `contact`, `gap` or `unknown`, of a copy empty; `sure` is `yes` or `no`; `source` says who stated it. Example: `K.123,K.456,join,gap,yes,Smith 2027 p. 5`.
- `cdli.atf` and `cdli_cat.csv`: tablets in the format of CDLI. Only I1 and G1 read them, and those two do not read `pairs.csv` for cases, only to learn which pieces are one tablet.

Keep the folder outside git, for example in `data/additions/my-joins`: there `python verify.py --stale` sees it and names the cards that were not counted with it yet. If you change a file, raise the version.

**What the program guards.**

- A tablet never trains and tests. Pieces tied by any stated join, old or new, sure or not, are one tablet; so are pieces with the same CDLI number, if one of them is new, and the museum numbers that one CDLI row names together. A pair or a piece that is thrown out gives no case, but what it says about "one tablet" is still used. If this ties a tuning tablet to a tablet of the check, the tuning tablet leaves the training (`train`), or the other one leaves the check, before and now (`test`, `search`).
- An old tablet under a new number is no new tablet. Museum numbers, accession numbers and CDLI numbers are compared part by part, without leading zeros. Then the texts are compared by their rows of three signs, if both have at least 10. A new piece is thrown out if twice the common rows, divided by the sum of the rows of both texts, is at least 0.55; or if at least 90% of its own rows are in one old text and both have at least 20 rows. This is far from sure: see below.
- A tablet counts as new only if no piece of it was in the tuning half or in the old check. A test on new tablets uses up all their pieces and every number in its pairs, for every card. If a later test has one of these pieces, by its number or by its text, the whole later test is not independent.
- **Fewer than 30 new tablets give no verdict**, only "not proven", and no independent check. Every number in the rule of the card needs 30. Where a number compares two kinds of pairs, as in K2, each kind needs 30, and thirty copies of one tablet count once. The code review proposed the 30 (`FEWEST` in `tools/cards.py`); @zifter confirmed it on 2026-12-26.
- "Before" and "now" are compared only on questions that count on both sides; the program shows the size of each side. If a new join names an old piece as the partner of an old question, that piece is no candidate on either side.
- Old answers and old halves stay as they are. A piece that is in no half stops the program instead of slipping into the tuning half.
- Doubles, unclear pairs and pieces whose signs do not look like those of the snapshot are thrown out, and the program says how many and why. A record of the snapshot is never replaced.
- The file in `checks/` is written before the numbers are known, and the program counts the runs. **Do not try several additions and keep the best:** the old check is used, so name them all.

**What it cannot see.**

- **A deleted record.** Whoever deletes a file in `checks/` before the pull request hides that run, and nothing notices.
- **Which tablets others have tested.** The list of tested pieces and their texts stays on your computer, in `work/tested/`: with short checksums anybody could find the museum numbers by trying them all. The public file has only the length of the list and one checksum of all of it. So keep `work/tested/`, and ask the authors of earlier tests for their lists. If a list is missing, the program says so, and the new test is not called independent.
- **Many old tablets under new numbers.** Of 97 tablets that eBL and CDLI both have, the text gives away 67 if only surviving signs are compared: 23 are too short, 7 read too differently. For new eBL pieces the program reads the field `signs`, which has restored signs too; there it is 58 of 97. The program says how many new pieces are too short to compare.
- **A part of an old piece.** If the known doubles are cut to a quarter of their lines, 78% pass, if cut to half, 58%. These were read by two teams; a part copied sign for sign is caught if it has 20 rows.
- **A changed text,** by a new reading or on purpose. Of 41 real tuning tablets under new numbers 3 pass if one sign in ten is changed, 25 if one in five, 39 if three in ten.
- **Good copies thrown out by mistake:** 10% of the comparable eBL records of the snapshot would be, and 11% of eBL and CDLI together. [How all this was measured](../log/2026-12-25-count-again-with-new-material.md).
- **Signs that do not fit the text.** `signs` and `atf` must have the same number of lines, but nobody checks that they say the same.

The published result never changes. The new file keeps the data, the sizes, both sides, the difference with its interval, the rule and the verdict that follows from it; `python tools/cards.py` works the verdict out again. The table of single cases stays in `work/reruns/`.

**Which cards can do it:** T7, K1, I1 and G1 in all three modes, K2 for `test` (it learns nothing and searches nothing). For every other card the program says what is missing; a new card that runs in full says why in `full.no_new_material`. The deciding number of I1 speaks of CDLI literary texts: only CDLI tablets can change or test it, and more training does not touch it, only how sure the program is of its answers. Neither I1 nor G1 has been tried with new material at full size yet.

With data other than those named in the card the run is a trial, and nothing follows from it. The content decides, not the md5: one space more changes nothing. A trial on made-up tablets stays in `work/`. A trial on a part of the open data, or on a changed copy, shows numbers of real tablets, so it is recorded like every other run and marked as a trial.

## Add one

1. Copy [template.json](template.json) to `<ID>/card.json`. Take the next free number after the letter of the group: T text, R reading photos, H handwriting, C clay, S shape, K copies, P pairs. For other tracks take I, G (gaps), A (assembly) or U.
2. Fill in everything except the numbers, `result`, `conclusion`, `weak` and `learned`: write "not counted yet" there. If you do not write Russian, put the English text in both places and say so in the PR. Start the entry, `<ID>/README.md`: the first line is `# <ID>. <question>`, then what will be compared, and "Not counted yet."
3. Commit, open a **draft** PR, then write its address, the commit and `python tools/cards.py hash <ID>` into `prereg`.
4. Count. Write `data.csv` and the numbers. Do not touch the hypothesis, `h0`, the measure or the rule.
5. `verdict` is what the rule gives; `python verify.py <ID>` prints it. Finish the entry with the result, the controls, `**Verdict: holds.**` (or *fails*, or *not proven*), the weak point and the code. If it holds only within limits, say so there, and name the licence of `data.csv` if it is not made from eBL data. Then run `python tools/build_site.py`: it builds the table and the pages. Nothing else has to be edited: not HYPOTHESES.md, not the licences above.
6. Fill in `page` and `stage`, and draw the idea in `tools/drawings/<ID>.py` ([how](../tools/drawings/README.md)): one picture if the hypothesis is true, one if it is false.

## The page of a hypothesis

`tools/build_site.py` writes `docs/h/<ID>.html` from the card. Write `page` for a reader who does not know the field: explain a term where it stands, say what a number means. `python tools/cards.py` refuses a card without these fields, and any number on the page that is neither in the card nor in its entry nor given with a source in `sizes`.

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
| `comparison` | the bars at the top of the page, used instead of `before` and `after`: `bars`, each with a `label` and either `count` (out of `total`; both must stand in the texts of `sizes`, or the bar names the `metric` it must agree with) or `metric`, `halfway` for a mark at one half, and a `note` with the range in plain words |
| `chart.labels` | plain names for the rows of the chart, if the names of the metrics are technical |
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

## The parser

`full.parser` says who reads the text in `--full` and `--add`: `new` is the corrected parser, [src/parse.py](../src/parse.py), `old` is [src/parse_old.py](../src/parse_old.py), with which every card before 2026-12-27 was counted. A card without the field counts as `old`. **A new card that uses `src/parse.py` must say `"new"`**, as the template does. By hand, `JOINS_PARSER=old` before all steps does the same.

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
| `mean_drop` | by what share the average of `column` is smaller than the average of `over`; 0.1 is a tenth less | `column`, `over` |
| `calibration` | average gap between a stated chance and the share right; a row is a group of answers | `column`, `over`, `weight` |
| `above` | share of rows above `limit` | `column`, `limit` |
| `is` | share of rows with one of `words` | `column`, `words` |

`where` keeps only some rows. `"per": "group"` averages inside each tablet first, so that every tablet counts once; `against` then subtracts other rows of the same tablet. Several columns in a list are averaged. A number without `compute` is quoted from our notes and marked so.
`tolerance` is the allowed difference at the ends of an interval (0.015 if not given: resampling is random). `varies` is the allowed difference of a number in a full run, for tests that train a network. It is never used for a saved table.
`from_table` marks numbers that were first counted for the card and are not in the entry.
