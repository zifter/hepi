# Candidate pairs

Pairs of fragments that **may** belong to one tablet. None of the pairs here is a join until a specialist says so.

To propose one, copy [TEMPLATE.md](TEMPLATE.md) to `candidates/<number>--<number>.md` and open a pull request. A filled-in example, on a pair that scholars joined long ago: [example-K.2159--K.5786.md](example-K.2159--K.5786.md).

- **Status** is always `unverified` when you propose a pair. It changes only in a PR that adds a specialist's verdict: `confirmed` or `rejected`.
- Search the published record first. Run `python known.py A B` and paste its output into the PR; it searches [the list of known joins](../known-joins/README.md). That list is incomplete, so also open the eBL page of both pieces and [CDLI](https://cdli.earth/). If the pair is known, it is not a candidate.
- Links only. No photos, no cut-outs, no drawings from publications.
- Rejected pairs stay here. They are the best test material we can get.

The maintainers have candidates of their own. They are not listed yet: see [P4](../hypotheses/P4/README.md).
