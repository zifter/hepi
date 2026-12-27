# Start here: one page per track

Each page says what we know, what was tried, and what would settle the open questions. Read the page of your track first, then the entries it links to.

| Track | Page |
| --- | --- |
| 1. Joins | [joins.md](joins.md) |
| 2. Identify a fragment | [identify.md](identify.md) |
| 3. Restore lost text | [restore.md](restore.md) |
| 4. Reassemble a tablet | [reassemble.md](reassemble.md) |
| 5. Undeciphered scripts | [undeciphered.md](undeciphered.md) |

## Keeping a page honest

- A page is a guide, not evidence. Every number links to the entry it comes from, and the entry wins if they differ.
- Read an entry in full before you sum it up. Titles and summary rows sound more certain than the entries are.
- Keep *fails* and *not proven* apart. "We could not tell" is not "no".
- Change a page only when your result changes an answer, a limit or the next test. Do not add a note for every pull request.
- Keep it to one screen or two. Details belong in [the entry](../hypotheses/SUMMARY.md) or in the plan.
- **Joins, identify and restore are built** by `python tools/build_site.py`. Edit the files in the folder of the track: `page.md` holds the text around the table, and every question has a file of its own, `<number>-<name>.md`. The numbers only set the order; a new question takes a free one between its neighbours. The other two pages are edited directly.
