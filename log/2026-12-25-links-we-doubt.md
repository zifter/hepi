# Links in the registry that the surviving text contradicts

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** joins
- **Result against comparison:** in 843 linked pairs that could be compared, a program found 81 where the same place of the text survives on both pieces. Reading them one by one: 9 pairs look like two different tablets, 3 are open questions, 69 have another explanation, such as one joined text entered under several numbers or a formula. A tenth pair, CDLI P365412, was noticed by hand before
- **Verdict:** none
- **Next step:** a specialist looks at the ten pairs

Nine of the ten pairs rest on remarks in the eBL snapshot as our program read them: a list of the pieces of several tablets was taken for one tablet. All ten are now marked in [contradicted.csv](../known-joins/contradicted.csv), with the lines that show it in [contradicted.md](../known-joins/contradicted.md). The remarks on K.1289 and K.16934 are marked line by line as our reading, and K.4639 with K.16958, where one record says both "non-contiguous join" and "not same tablet". No line of a source was changed or removed: `python known.py A B` prints the mark under it.

**What it changes in the results.** We recounted eight entries on the working half of the data without the nine pairs. No verdict changed: [T7](../HYPOTHESES.md#t7) went from +0.123 to +0.130 [0.083; 0.181] there, [K2](../HYPOTHESES.md#k2) from 0.858 to 0.866. The held-out numbers were not opened again, so the cards keep the published ones.

**A second weak point.** All 89 hard copies in [H3](../HYPOTHESES.md#h3) and [H4](../HYPOTHESES.md#h4), and those in [C2](../HYPOTHESES.md#c2), were named by a rule: a copy of a piece is a copy of its partner. Nobody looked at the pairs. H4 and C2 go from "fails" to "not proven". H3 stays "fails": against 98 other copies it scores 0.710 [0.641; 0.778], and we asked for 0.80.
