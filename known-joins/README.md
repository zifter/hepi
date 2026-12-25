# Known joins

Joins that others have already stated, each with its source. The list exists for one reason: **so that nobody reports an old join as a new one.** We did that ourselves once.

```bash
python known.py K.6765              # one piece
python known.py K.6765 "Rm 2, 33"   # a pair
```

No packages and no network needed. The same list can be searched on [the web page](https://zifter.github.io/hepi/#known).

> **An empty `joins` field means nothing.** In the eBL snapshot of 2023 this field is empty for **all 23,288 pieces**, also for pieces joined more than a hundred years ago. That is how the file was exported. We read it as "no join is known" and were wrong: K.6765 looked free, but CDLI lists it with K.8464 and K.18020.

## This list is incomplete

"Not found" means "not found in these sources". It never means "new". What is missing:

- **The joins that eBL shows today.** There are many more than here. We have found no licence for a bulk copy of them and have not asked for permission yet. Please do not collect them for us. Open the pages of both pieces yourself; `known.py` prints the addresses.
- Everything published after the sources were made: CDLI in August 2022, eBL in 2023, TLHdig 0.4.
- Joins named only in books and articles, and joins of pieces without a number.
- CDLI entries where `+` stands in another field than the three with numbers of the object, such as the publication.
- Lines our program could not read with certainty. They are in `unresolved.csv`, with the reason. `known.py` shows them when you ask for a number in them.
- One piece can have several numbers. Hittite pieces have an inventory number (`1562/c`) and a publication number (`KBo 17.42`). Try both.

## Where it comes from

Read on 2026-12-25. One line is one link stated by one source record, so a pair named in two records has two lines.

| Folder | Source | Lines | Joins | With a gap | Contact not stated | Suggested | Rejected | Pieces | Not read | Licence of the folder |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `tlhdig/` | *TLHdig* Beta 0.4, G. Müller, D. Prechel, E. Rieken, D. Schwemer, [Zenodo 24373727](https://zenodo.org/records/24373727): the headers of the files | 3,399 | 2,751 | 647 | 0 | 1 | 0 | 4,913 | 46 | **CC BY-SA 4.0**, the stricter of the two the source names |
| `cdli/` | [Cuneiform Digital Library Initiative](https://cdli.earth), [catalogue of August 2022](https://github.com/cdli-gh/data): museum, accession and excavation numbers with a `+` | 18,300 | 16,380 | 678 | 0 | 1,242 | 0 | 27,800 | 1,480 | **No licence is stated for the catalogue.** The [terms](https://cdli.earth/terms-of-use) allow reuse of texts by fair academic practice, name CDLI as the source, and do not mention the catalogue. We took only numbers, the kind of link and the address of the record |
| `ebl-2023/` | *eBL text snapshot*, Y. Cobanoglu, [Zenodo 10018951](https://zenodo.org/records/10018951): numbers named in scholars' remarks | 4,297 | 2,309 | 583 | 73 | 1,214 | 118 | 4,920 | 9 | **CC BY-NC-SA 4.0**, the stricter of the two the source names. The remarks themselves are not copied |
| `hepi/` | pairs of long-known pieces named in this repository | 2 | 0 | 0 | 2 | 0 | 0 | 4 | 0 | CC BY-NC-SA 4.0 |

Each folder has its own licence. Do not mix the files. The [authors and checksums](../SOURCES.md) are listed with the other data. A credit does not mean that the authors know or support this project.

`ebl-2023/pieces.txt` lists all pieces of that snapshot, so that `known.py` can tell "the piece is there, no remark names a join" from "no record of this piece".

## The columns

`a, b, relation, source, source_id, url, stated_by, stated_date, checked_on`

- **relation**
  - `join`: the source writes `+` or "joins".
  - `same tablet (gap)`: the source writes `(+)`, an indirect join. One tablet, but the pieces do not touch.
  - `same tablet (unspecified)`: one tablet, and the source does not say whether they touch.
  - `suggested`: somebody thought of it, with a question mark, "perhaps", "may join". **Not a known join**, but not your discovery either.
  - `rejected`: somebody looked and said no.
- **source_id**: the record, and the field in it. CDLI: `P396784 accession_no`. eBL: the piece whose record has the remark. TLHdig: the file in the archive.
- **stated_by, stated_date**: empty. CDLI and TLHdig do not say who made a join, or when. Some eBL remarks have initials; we do not put a scholar's name next to an opinion about a pair, so please read the remark at its source.
- **checked_on**: when we read the source.

In a chain `A + B + C` each piece is linked to the one before it, so the lines say A–B and B–C. `known.py` puts the chain together. Neighbours in such a list need not touch each other on the tablet. A link is what the source says, not what we think. Where sources disagree, both lines stay, and `known.py` says so.

The `&` of CDLI (mostly a tablet and its envelope) is not a join and is left out.

## Links that we doubt

`contradicted.csv` marks links that should not be taken for known joins without another look: `a, b, status, source_id, evidence, checked_on`. The lines of the sources stay unchanged beside it. An empty `source_id` means that the mark is for the pair, also when the pair is linked only through other pieces. Otherwise it is for that one line.

- `text contradicts`: the same place of the same text survives on both pieces.
- `source disagrees with itself`: the source also says the opposite.
- `our reading in doubt`: our program read the link out of a list in a remark.

The evidence for each: [contradicted.md](contradicted.md). Licence: CC BY-NC-SA 4.0. **No mark does not mean that a link was checked.** Only 843 linked pairs could be compared.

## Not for training, not for tuning

Do not train on this list, do not choose settings with it, and do not use it to look up the answers of a test. It covers pieces from our held-out half as well: a search that has seen it can no longer be tested on them. The list follows one rule for every source and says nothing about which pairs we use for tests.

## Your own eBL records

If you have single eBL records on your computer, as JSON or JSON.gz files in one folder, `known.py` reads their joins too:

```bash
EBL_RECORDS=path/to/folder python known.py K.6765
```

It says "the record is there and lists no join" or "NO RECORD of this piece", which are different things. It never downloads anything. Keep the records out of this repository.

## How well was it read?

We compared random lines with the source records, one by one. TLHdig: 20 lines, no error. CDLI: 40 lines, no error. eBL remarks are free text and harder: in the first 20 lines we found three errors, corrected the program, and drew 40 new lines. No pair was wrong in those, and two were marked more carefully than the remark deserves (`suggested` instead of `join`). A sample of 40 without an error still allows an error rate of up to about 9%. That comparison asks only whether the line says what the remark says. A later one with the surviving text found remarks that were read too far: see [the links that we doubt](#links-that-we-doubt). An AI agent made both comparisons, not a specialist. If a line matters to you, open its source.

## Build it again

```bash
python src/fetch.py && python src/fetch.py text --only cdli && python src/fetch.py text --only tlhdig
python tools/known_build.py && python tools/build_site.py
```

Found a mistake? If the program misread the source, correct [known_build.py](../tools/known_build.py). If the source is wrong, tell the source. To add a published join, add a line to `hepi/links.csv` with the address where it is stated.
