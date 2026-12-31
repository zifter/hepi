# Candidate pairs

Pairs of fragments that **may** belong to one tablet. None of the pairs here is a join until a specialist says so.

To propose one, copy [TEMPLATE.md](TEMPLATE.md) to `candidates/<number>--<number>.md` and open a pull request. A filled-in example, on a pair that scholars joined long ago: [example-K.2159--K.5786.md](example-K.2159--K.5786.md).

- **Status** is always `unverified` when you propose a pair. It changes only in a PR that adds a specialist's verdict: `confirmed` or `rejected`.
- Search the published record first. Run `python known.py A B` and paste its output into the PR; it searches [the list of known joins](../known-joins/README.md). That list is incomplete, so also open the eBL page of both pieces and [CDLI](https://cdli.earth/). If the pair is known, it is not a candidate.
- Links only. No photos, no cut-outs, no drawings from publications. The four drawings below are our own; they are listed in [docs/media.json](../docs/media.json).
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

The maintainers have 21 older candidates, which are not among these four. They are not listed yet: see [P4](../hypotheses/P4/README.md).
