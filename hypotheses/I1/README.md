# I1. Can a program name the text and the line of a small literary piece?

Earlier work: [Simonjetz and others 2024](../../LITERATURE.md#simonjetz2024reconstruction). We add the order of the lines, the place in the text, and the answer "I do not know this text".

- **Compared:** pieces of 5 lines and up to 5 signs, cut by the computer from tablets that are already identified, against the measure used by eBL. Labels and restored signs are hidden.
- **Result (held-out), CDLI literary pieces with a line on another tablet (267):** right text in first place 0.903 [0.869; 0.936] against 0.828, gain +0.075 [0.045; 0.109]. The line is right to within 2 in 0.896 [0.855; 0.934] of the named pieces.
- **"I know this text":** right in 0.991 of the cases, but said for only a third of the known texts. With the text removed from the collection, it is said in 0.003.
- **Control:** signs shuffled: 0.061.
- **On eBL: fails.** The line is right in 0.571 [0.400; 0.743], and we asked for 0.85. Right text in first place 0.475 [0.344; 0.607] against 0.410, gain +0.066 [0.016; 0.131], 61 pieces.
- **Repeated:** the published code, run from the two open files, finds the same share of texts and lines as the first count.
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). CDLI: the same. eBL: 0.468 against 0.403 before, on 62 pieces.
- **Verdict: holds**, for literary pieces in CDLI only.
- **Weak point:** pieces cut by a computer are cleaner than real ones, and every text here could already be identified by somebody. eBL has 6,285 labelled lines, CDLI 85,328.
- **Code:** [manuscripts.py](../../src/manuscripts.py), [identify.py](../../src/identify.py).
