# The judge of T14 on lists without the right piece, and in a first trial search

- **Date:** 2026-12-28
- **Who:** @zifter, with an AI agent
- **Kind:** test, two later runs of T14
- **Track:** joins
- **Result against comparison:** no new join proven. On 237 lists without the right piece the model alone was sure of a wrong piece in 27, and in 4 if K6 had to put the same piece first. On 99 known joins edited apart this stricter rule found 12 and named a wrong piece in 2
- **Verdict:** none; T14 stays as it was. By their own rules, written in private notes: the model alone not proven, model and K6 together fit for a trial search; the trial then ended with "stop"
- **Next step:** bring the right piece into the first 50 more often (now 129 of 228 groups), and find a check that loses fewer right answers than the agreement with K6

**Read this before using it.** The 99 joins have been known for a long time, so the model may remember them. It put the right piece first in 58 of them and K6 in 35, but this was compared after the decision and was not the main measure. The model alone was sure in 8 of 170 random lists; these answers are not settled yet, so nothing is claimed about them. Details and limits: [T14](../hypotheses/T14/README.md#two-later-runs).

**Corrected on the same day:** our program had lost some headings of entries when it read the PDF of the Concordance. One of the 100 known joins was not real, so its list is left out; 129 of 228 groups replaces 117 of 222. The decision "stop" is the same.

**Why not a new entry:** the model, the task and the way of building the lists are those of T14, and the runs ask how far its answers can be trusted. Only totals are published, so no table was added.

**Sources:** TLHdig 0.4 (G. Müller, D. Prechel, E. Rieken, D. Schwemer), [Zenodo 24373727](https://zenodo.org/records/24373727); S. Košak, [Konkordanz der hethitischen Keilschrifttafeln](https://hethport.net/hetkonk/), edition of 2025-02-18; the CDLI catalogue of August 2022. Claude Opus 5.6 (claude-opus-5-6), effort high, through Claude Code.
