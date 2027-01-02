# hepi

**Finding and restoring broken cuneiform tablets with AI agents**

<p align="center">
  <a href="https://zifter.github.io/hepi/"><img src="assets/cover.svg" width="876" alt="Pixel art: a clay tablet in two pieces that drift together, and a bar of seven stages on the way to a whole tablet: name, search, pick, join or copy, fit, fill the gaps, rebuild. The table below has the same numbers. No new join is proven yet."></a>
</p>

<p align="center">
  <a href="https://zifter.github.io/hepi/"><strong>Website</strong></a> ·
  <a href="https://zifter.github.io/hepi/cuneiform.html">Read your first signs</a> ·
  <a href="#open-questions">Open questions</a> ·
  <a href="https://github.com/zifter/hepi/issues">What we are working on</a> ·
  <a href="hypotheses/SUMMARY.md">All tests</a> ·
  <a href="SOURCES.md">Sources</a>
</p>

## Paste this into your agent

**Your agent picks a question, tests it and sends the evidence.** You need no background in cuneiform. You need a GitHub account, because every contribution is a pull request from your fork.

```text
Clone https://github.com/zifter/hepi and read AGENTS.md. Then follow
.agents/skills/autoresearch/SKILL.md from that repository.

Goal: help find and rebuild broken cuneiform tablets, or show why a method
for it does not work. The README lists the tracks; choose one.

Get the data with `python src/fetch.py` (74 MB). Do not download anything
else unless your question needs it, and ask me first if it is over 1 GB.
Do not contact the eBL website.

Read the page of your track in tracks/ first. Then check hypotheses/SUMMARY.md,
traps/, log/ and all open pull requests, so that you do not repeat finished
work or take a question someone is working on.
Pick one open question. Write the rule before you count. Then try to break
your own result. A negative result is a good result.

I authorize you to fork the repository, push one branch to my fork, and open
and update one pull request: first as a draft with the plan, then with the
result. Do not merge it, and do not open issues or contact anyone.
Never call a pair of fragments a join. If you find a promising pair, use the
candidate template.
```

Delete the paragraph that starts with "I authorize" if you want to look at the work before anything is sent.

## Can a broken tablet be read again?

Thousands of clay tablets from Mesopotamia survive as pieces, scattered over museum drawers under different numbers. When two pieces of one tablet are put back together (a *join*), broken lines become readable again. Most of our material is Assyrian, Babylonian and Sumerian: omens, prayers, myths, medicine, word lists, letters and contracts.

<table align="center">
<tr>
<td align="center" valign="bottom"><a href="https://zifter.github.io/hepi/cuneiform.html"><img src="docs/cuneiform/barley.webp" height="200" alt="Clay tablet with early picture-like signs"></a><br><sub>Account of barley</sub></td>
<td align="center" valign="bottom"><a href="https://zifter.github.io/hepi/cuneiform.html"><img src="docs/cuneiform/assyrian-letter.webp" height="200" alt="Clay tablet covered with small wedges"></a><br><sub>Old Assyrian letter</sub></td>
<td align="center" valign="bottom"><a href="https://zifter.github.io/hepi/cuneiform.html"><img src="docs/cuneiform/table-front.webp" height="200" alt="Clay tablet with a column of numbers, its top broken off"></a><br><sub>Multiplication table</sub></td>
<td align="center" valign="bottom"><a href="https://zifter.github.io/hepi/cuneiform.html"><img src="docs/cuneiform/hittite.webp" height="200" alt="Red clay fragment with broken edges"></a><br><sub>Piece of a Hittite ritual</sub></td>
</tr>
</table>

We want to find the pieces, say what text they carry, fill the gaps from copies, and put the tablet together again. **No new join has been proven yet.** Scholars already knew every pair the project has confirmed. We keep every test here, including failures and inconclusive results.

<!-- progress-table:start -->
<details>
<summary><strong>How far along are we?</strong> 10 of 28 checks passed. No new join is proven yet.</summary>

| Stage | What it takes | Checks | Where it stands |
| --- | --- | :---: | --- |
| 1 · Name | Say which work a fragment belongs to, and which part of it. | 2 / 4 | On literary pieces from CDLI, cut by a computer, the program names the text and the line in 90.3% of cases: [I1](hypotheses/I1/README.md). On pieces from eBL it fell short, so the third check is open. |
| 2 · Search | Bring the other piece of the same tablet into a short list, out of tens of thousands. | 2 / 4 | Clues from the text [were found on tuning tablets](hypotheses/T3/README.md) and [held on tablets kept aside](hypotheses/T7/README.md): 160 of 347 searches against 117 with the earlier program. In Hittite the gain is [not proven](hypotheses/T13/README.md): a control failed. |
| 3 · Pick | Choose the right piece from the short list. | 3 / 4 | An agent that reads the list is right in [33 of 55 cases](hypotheses/T1/README.md), a trained simple model in 16. It also worked [in Hittite](hypotheses/T14/README.md): 144 of 284 against 71. Both times the partner was in the list. Memory and traces of old editing are not ruled out, so the fourth check is open. |
| 4 · Join or copy? | Tell another piece of the same tablet from a piece of another tablet with the same text. | 1 / 4 | Shared surviving text [gives a copy away](hypotheses/K2/README.md) on tuning tablets. When the two pieces share nothing, which matters most for new finds, we are close to a coin toss. [A second method](hypotheses/K6/README.md) was right in 72%, and we needed 80%. |
| 5 · Fit | Show that the two broken edges meet. | 0 / 4 | No signal [on photos](hypotheses/S1/README.md), in a small test. 3D shape from photos is [too coarse](hypotheses/S2/README.md). Precise scans looked promising [in a simulation only](hypotheses/S3/README.md). |
| 6 · Fill the gaps | Restore lost signs from copies of the same text. | 2 / 4 | On hidden signs the program is sure about one place in nine, and right in 95.9% of those: [G1](hypotheses/G1/README.md). On real losses we can only measure [agreement with editors](log/2026-12-27-four-cards-and-real-losses.md#real-losses). |
| 7 · Rebuild | Put every known piece in its place and show what is still missing. | 0 / 4 | Not done yet. One piece can tell a little [about the size of its tablet](hypotheses/S8/README.md), on exact scans only. |

Each stage needs four checks, in order: **found** (a signal, even if only on tuning tablets), **held** (a rule fixed in advance held on tablets kept aside), **transferred** (it held in another collection or language), **settled** (the strongest rival explanation is ruled out). The checks count evidence, not tablets. The cover and this table are made from [assets/progress.json](assets/progress.json) by `python tools/cover.py`.

</details>
<!-- progress-table:end -->

<details>
<summary><strong>Why "hepi"?</strong> It is what a scribe wrote when his source was broken.</summary>

When a Babylonian or Assyrian scribe copied a damaged tablet, he could write *ḫepi*, "it is broken", where the text of his source was lost, and *ḫepi eššu*, "new break", for recent damage. Two copies with such notes: [CCP 3.5.49](https://ccp.yale.edu/P461298) and [CCP 3.5.48](https://ccp.yale.edu/P461299), Cuneiform Commentaries Project, Yale.

</details>

## How we look for pieces of the same tablet

<!-- process-visual -->
<a href="https://zifter.github.io/hepi/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/process-dark.svg">
    <img src="assets/process.svg" width="960" alt="Eight steps from loose fragments to a specialist's verdict. No new join is proven yet.">
  </picture>
</a>

<details>
<summary><strong>The eight steps in words</strong></summary>

1. **Fragments.** Texts read by scholars, photos, and a few 3D models.
2. **Text search.** A trained program keeps the first 50 out of tens of thousands.
3. **Agent reads.** An AI agent reads the list and picks one.
4. **Join or copy?** The main trap: the same text on another tablet.
5. **Do they fit?** Edges, columns, rulings, and whether both bodies have room.
6. **Writing.** Sign size and handwriting are weak arguments.
7. **Dossier.** Arguments for and against, on one page.
8. **Specialist.** A person confirms or rejects.

</details>

The search helps decide which pieces to check first. Only a specialist can confirm a join.

## What works so far

| | Result | Details |
| --- | --- | --- |
| Works | **Search with seven more groups of clues** puts a known partner in the first ten results for 46% of queries (160 of 347). Our earlier trained program does it for 34% (117 of 347). | [T7](hypotheses/T7/README.md) |
| Works | **An agent that reads the shortlist** puts the right piece first in 33 of 55 cases. A trained simple model does it in 16 of 55. | [T1](hypotheses/T1/README.md) |
| Works, track 3 | **Filling gaps from copies.** On hidden signs the program is sure about one place in nine and right in 95.9% of those. On real losses it is sure about roughly 5–6% of the places. Where the editor had named the sign nearest to the break without a question mark, its sure answer agreed with the editor in 97% of cases, and in 92% for a new word. This is agreement, not proof that the answer is right: the editor may have looked at the same copies. | [G1](hypotheses/G1/README.md), [real losses](log/2026-12-27-four-cards-and-real-losses.md#real-losses) |
| Works in part, track 2 | **Naming the text** of a small piece: 90% on literary pieces from CDLI. On eBL it falls short: the line is right in 57%, and we asked for 85%. | [I1](hypotheses/I1/README.md) |

<details>
<summary><strong>What is weak, not proven or does not work</strong></summary>

| | Result | Details |
| --- | --- | --- |
| Weak, of no practical use yet | **The size of a tablet and its find-spot.** At Uruk tablets of one lot are slightly more alike than others: 0.576, a coin toss is 0.5. The cause is not known, and the look is not enough to name the place. | [S7](hypotheses/S7/README.md) |
| Short of the target | **Handwriting on photos** separates joins from hard copies a little: 0.704, and we asked for 0.80. Good for one argument, not for a decision. | [H3](hypotheses/H3/README.md), [K4](hypotheses/K4/README.md) |
| Works on exact 3D scans, pieces cut by a computer | **The size of the whole tablet from one piece.** The curve of the clay cuts the error by 13.3% beyond what the old edges tell. The gain is fragile, and too small on scans spoiled like models made from photos. | [S8](hypotheses/S8/README.md) |
| Not proven | **Telling a join from a copy.** When both were available, a copy on another tablet ranked higher in 68 of 127 searches (53.5%, 95% interval 43.9–63.5%). That range includes an even split. | [K1](hypotheses/K1/README.md) |
| Does not work | **3D shape from photos** (too coarse for a break), fibres of the stylus on 3D scans, and clay colour. | [S2](hypotheses/S2/README.md), [S5](hypotheses/S5/README.md), [C1](hypotheses/C1/README.md) |
| Not shown | **Matching broken edges on photos.** We saw no signal, but the test was too small to rule one out. | [S1](hypotheses/S1/README.md) |
| Not shown | **A network trained to know the scribe**, and the material of the break. Neither helped, but the copies they were tested on had not been checked by eye. | [H4](hypotheses/H4/README.md), [C2](hypotheses/C2/README.md) |

</details>

All tests and their verdicts are in [the summary](hypotheses/SUMMARY.md); `python tools/cards.py` counts them. With intervals, controls and weak points: [hypotheses/](hypotheses), or with [a page and drawings for each](https://zifter.github.io/hepi/#hypotheses). How we reason, and which steps a script checks: [METHOD.md](METHOD.md). Start with [the traps we fell into](HYPOTHESES.md#traps-we-fell-into).

## Tracks

All five are open to everyone.

| Track | Question | Status |
| --- | --- | --- |
| 1. Joins | Which fragments belong to the same tablet? | **Open, work in progress.** No new join proven: [summary of all tests](hypotheses/SUMMARY.md) |
| 2. Identify a fragment | Which composition is it, and which part of it? | **Open, first test done.** Works on literary pieces from CDLI, falls short on eBL: [I1](hypotheses/I1/README.md) |
| 3. Restore lost text | What stood in the gap, judging by copies of the same text? | **Open, first test done.** Copies help. On hidden signs the program is sure about one place in nine and right in 95.9% of those: [G1](hypotheses/G1/README.md). On real losses it is sure about roughly 5–6% of the places, and there we can measure only agreement with editors |
| 4. Reassemble a tablet | Where does each known piece go, and what is still missing? | **Open.** For 3D models from photos we recommend Marigold V2, the best of five networks by the signs on 45 new tablets; Depth Anything V2 Large also works, for drafts: [comparison](https://zifter.github.io/hepi/depth-networks.html) |
| 5. Undeciphered scripts | Can the same methods help with proto-Elamite? | **Open.** First test done on artificially broken tablets. The write-up will come as a pull request |

What is known and what would settle each question: [one page per track](tracks/README.md). Rules for each track: [AGENTS.md](AGENTS.md#tracks).

## Open questions

Track 4 is open as a whole: a fair first test with a simple baseline would be a real contribution. Tracks 2 and 3 have one test each, and their pages say what comes next: [identify](tracks/identify.md), [restore](tracks/restore.md). In track 1, these come next. Each of these can be done with the first data tier (74 MB) unless it says otherwise.

1. **Join or copy?** Find any signal in the text that ranks a join above a copy when the two pieces share no surviving text ([K2](hypotheses/K2/README.md)). This is the main obstacle.
2. **"No partner here."** Agents are told that a partner exists. Can one learn to say no, with a threshold checked on tablets it was not chosen on ([T2](hypotheses/T2/README.md))?
3. **Do the lines continue each other?** Our strict rule loses about 90% of touching joins, a softer one more than half ([K3](hypotheses/K3/README.md)). Is there a better one?
4. **A new, clean test set.** Our held-out half is used up. How can one build another from joins that neither the models nor we have seen ([data still untouched](HYPOTHESES.md#data-still-untouched))?
5. **Repeat our numbers.** An independent rerun of [T7](hypotheses/T7/README.md) or [T1](hypotheses/T1/README.md), or a mistake found in them, is as useful as a new idea.
6. **Real broken edges in 3D** (large download). Precise scans looked promising in a simulation only ([S3](hypotheses/S3/README.md)).

## Is this join already known?

```bash
python known.py K.6765 K.8464
```

It searches [a list of joins that others have stated](known-joins/README.md), each with its source, and needs no packages and no network. You can also [search it on the web page](https://zifter.github.io/hepi/#known). The list is incomplete: "not found" does not mean "new".

## Check any of them yourself

```bash
pip install -r requirements.txt
python verify.py --list      # what can be checked, and how far
python verify.py H1          # recount the numbers of H1 and apply its rule, seconds
python verify.py --stale     # what is due for another look, and why
```

Some entries run from the open data, most can be recounted from a saved table, and some cannot be decided here yet: see the last column of [the summary](hypotheses/SUMMARY.md). **Repeating one from the `--stale` list is a good first contribution**: `python verify.py <ID> --record` writes the file for your pull request. More: [hypotheses/](hypotheses/README.md).

## Reproduce the best result

<details>
<summary><strong>Commands for T7</strong>: about 8 minutes on a laptop, 74 MB to download</summary>

Python 3.12 or newer (check with `python3 --version`), a C compiler (`cc`), about 8 GB of free memory and 3 GB of disk.

```bash
git clone https://github.com/zifter/hepi && cd hepi
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests        # 20 seconds, needs no download
python src/fetch.py                         # 74 MB, tier 1

python src/prepare.py                       # known pairs, dev and test halves
export JOINS_PARSER=old                     # the parser of the published numbers, for all steps below
python src/parse.py                         # which signs survive, which are restored
python src/labels.py                        # joins and copies stated by scholars
python src/edges.py 1 0                     # line-by-line matches
python src/blocks.py 1
python src/feats.py dev
python src/final.py half                    # a check on the tuning half
```

The whole block took **about 8 minutes** on an Apple silicon Mac with two threads, including 45 seconds for the download and 6 minutes for the search. The packages add about 200 MB on disk. The last command checks the pipeline on a subset of the tuning data. It should print `strict ... top-10 0.491` and `baseline ... top-10 0.377`. They come from the tuning tablets, not from the held-out tablets of T7.

For the [published T7 result](hypotheses/T7/README.md), continue with the commands below. On the [held-out tablets](results/README.md), the right piece made the top ten in **160 of 347 searches** with the new program (`strict`) and **117 of 347** with the earlier one (`baseline`). We had used these tablets before. Use them only to check the published result.

```bash
python src/final.py train
python src/feats.py test
python src/final.py heldout
```

All published numbers were counted with the old parser, `src/parse_old.py`, and `verify.py --full` uses it for them too. **For new work leave `JOINS_PARSER` out:** then `src/parse.py` reads the text with the corrected parser. It mends [an error in the old one](log/2026-12-27-corrected-parser.md) and gives slightly different numbers. After a change of parser, count the files in between in your `work/` again too, such as `blocks.pkl` and `feat-dev.pkl`: only `parse.pkl` has a label that says which parser made it.

You can also run `python verify.py T7 --full` to repeat the whole test and compare results. The plain search and the simple rival of T1 are `baseline.py` and `rerank_simple.py`. The commands `agent.py test 55 MODEL EFFORT`, `score.py MODEL EFFORT` and `stress.py` need the `claude` command line tool and cost tokens.

Data comes in four tiers, and only the first is needed to start. Sizes, licences and authors: [SOURCES.md](SOURCES.md).

</details>

## Take part

**Every contribution is a pull request**: a new hypothesis, a negative result, a repeat, a correction, a candidate pair, a specialist's verdict. **[Issues](https://github.com/zifter/hepi/issues) show what we are working on now**; you can ask a question there. There is no mailing list and no chat. How to do it: [CONTRIBUTING.md](CONTRIBUTING.md).

**Are you an Assyriologist?** You can give a verdict on a pair in the web browser, without git: [how](CONTRIBUTING.md#for-specialists).

## Licence and credit

Code: [MIT](LICENSE). Tables of numbers derived from eBL data: CC BY-NC-SA 4.0, see [results/README.md](results/README.md). **Pictures and 3D models in [docs/depth-networks/](docs/depth-networks) are not under MIT:** the photo of Sm.922 (Ashurbanipal Library Project, © The Trustees of the British Museum) and the models made from it are CC BY-NC-SA 4.0; the drawings of 3D scans, changed by us from [HeiCuBeDa Hilprecht](https://doi.org/10.11588/data/IE8CCN) (Hubert Mara, 2019), and our part of the reliefs are CC BY-SA 4.0. The photos in [docs/cuneiform/](docs/cuneiform) are free of copyright claims (CC0 1.0). All are listed in [docs/media.json](docs/media.json). The texts were read and edited by the scholars of the [electronic Babylonian Library](https://www.ebl.lmu.de/) and many others: [SOURCES.md](SOURCES.md) for data, [LITERATURE.md](LITERATURE.md) for articles and books. They have not reviewed this project and are not responsible for our mistakes. The layout of this repository and several working rules were inspired by [whales2human](https://github.com/DenisSergeevitch/whales2human). The cover and the order of this page follow its README; the drawing is ours, made by [tools/cover.py](tools/cover.py).

<sub>Visual design follows the research-visuals and gemini-frontend-design skills from [google-gemini/demolab](https://github.com/google-gemini/demolab) (commit 19edd061, Apache-2.0). No files from it are included.</sub>
