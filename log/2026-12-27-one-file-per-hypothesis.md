# One file for each hypothesis, so that two pull requests do not conflict

- **Date:** 2026-12-27
- **Who:** @zifter
- **Kind:** process
- **Track:** all
- **Result against comparison:** none; no number, rule or verdict changed
- **Verdict:** none
- **Next step:** if GitHub Pages is switched to publishing from a workflow, the built files need not be in git at all

HYPOTHESES.md held 52 entries, a summary table and hand-written totals, and almost every pull request changed it. Now:

- Each entry is `hypotheses/<ID>/README.md`, word for word, beside its card. Each trap is a file in `traps/`. Each question of a track is a file in `tracks/<track>/`.
- `hypotheses/SUMMARY.md` and the pages of the tracks 1 to 3 are built from these files by `python tools/build_site.py`, and the checks refuse them if they are out of date. They hold no totals: two pull requests would both change those.
- HYPOTHESES.md stays as the first page. Old links to its entries and traps still work.
- A newer drawing is a file in `tools/drawings/`.
- A program compares the verdict of each entry with its card. All 52 agree. Before the table was removed, all its cells agreed with the cards too.
- The README said that 31 entries can be recounted from a saved table and 8 cannot be decided here yet. By the cards it is 32 and 7. The sentence now has no numbers and points to the summary.
- Four links from the web page to traps led nowhere (`h/TRAP-RESTORED.html` and the like). They now open the trap.
- One sentence is new, in the weak point of [G1](../hypotheses/G1/README.md): how often the program is sure on real losses, and that nobody has tested whether it is right there. Its card says the same since [the correction of the same day](2026-12-27-g1-real-losses.md). No other text of an entry changed.
