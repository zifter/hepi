# Candidate pairs

Pairs of fragments that **may** belong to one tablet. None of the pairs here is a join until a specialist says so.

To propose one, copy [TEMPLATE.md](TEMPLATE.md) to `candidates/<number>--<number>.md` and open a pull request. A filled-in example, on a pair that scholars joined long ago: [example-K.2159--K.5786.md](example-K.2159--K.5786.md).

- **Status** is always `unverified` when you propose a pair. It changes only in a PR that adds a specialist's verdict: `confirmed` or `rejected`.
- Search the published record first. Run `python known.py A B` and paste its output into the PR; it searches [the list of known joins](../known-joins/README.md). That list is incomplete, so also open the eBL page of both pieces and [CDLI](https://cdli.earth/). If the pair is known, it is not a candidate.
- Links only. No photos, no cut-outs, no drawings from publications. The four drawings of the Hittite pairs are our own; they are listed in [docs/media.json](../docs/media.json). So are the photos of the five weaker pairs on the [home page](https://zifter.github.io/hepi/#candidates).
- Rejected pairs stay here. They are the best test material we can get.

## Waiting for confirmation

*Ждём подтверждения.* Four pairs of Hittite fragments, all `unverified`. The order says nothing about their strength.

| Pair | Main doubt |
| --- | --- |
| [DAAM 3.100 + KBo 59.95](DAAM-3.100--KBo-59.95.md) | in 9′/8′ the signs may not belong together |
| [IBoT 2.137 + IBoT 3.20](IBoT-2.137--IBoT-3.20.md) | the text is full of set phrases, so these may be two copies |
| [KBo 54.197 + KBo 52.206](KBo-54.197--KBo-52.206.md) | blank clay where text is expected |
| [ABoT 2.37 + KUB 39.71+, IV 25–33](ABoT-2.37--KUB-39.71.md) | the sign ŠA may be on both pieces |

**The rule:** a pair becomes a result of this project only after it is confirmed. Either the [Konkordanz](https://hethport.net/hetkonk/) lists it, or a specialist confirms it in writing and agrees to be mentioned. Until then it stays here as `unverified`, and we do not count it anywhere as a result.

For tablets from Nineveh the catalogue that counts is the [eBL](https://www.ebl.lmu.de/): the pair must be listed there as a checked join, or a specialist confirms it in writing, as above.

## Weaker, not sent to specialists

*Слабее, специалистам не отправляли.* Four pairs from Nineveh, all `unverified`. We tried to reject them and could not. That does not mean that they belong together: for each of them a copy, or another partner, explains what we see about as well. They are weaker than the four above, and no specialist has been asked. In two of the four the pieces do not touch.

| Pair | Do they touch? | Main doubt |
| --- | --- | --- |
| [K.10896 + K.9003](K.10896--K.9003.md) | perhaps | K.9003 may belong to another piece, K.5919 |
| [K.11133 + K.10162](K.11133--K.10162.md) | perhaps | K.11133 has no word that tells its place in the text |
| [K.10525 + K.13339](K.10525--K.13339.md) | no | only the layout and a stock formula link them |
| [1879,0708.343 + K.14064](1879,0708.343--K.14064.md) | no | the text between them is known only from restorations |

AI agents studied 17 pairs in this way on 25 and 26 December 2026: 6 were rejected, 6 became weaker, and 5 could not be rejected. One of the 5, 1880,0719.330 + K.12401, we withdrew while preparing these pages: according to eBL, the edition puts the two pieces into different recensions of the text, which is a strong reason against one tablet. The other 4 are in the table. An older list of 21 pairs is not published: see [P4](../hypotheses/P4/README.md).
