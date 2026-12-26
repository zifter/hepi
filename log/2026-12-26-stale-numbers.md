# Old numbers in the text now follow the cards

- **Date:** 2026-12-26
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** all
- **Result against comparison:** none; nothing was counted anew
- **Verdict:** none; no verdict, hypothesis, rule, limit or main number changed
- **Next step:** none

Some places kept numbers from before [the parser was corrected](2026-12-25-a-bar-read-as-a-sign.md), or disagreed with the card or its table.

| Where | Was | Now | Source |
| --- | --- | --- | --- |
| METHOD.md, example T4 | +0.052 [0.023; 0.080]; on surviving signs +0.013 [0.000; 0.025] | +0.056 [0.026; 0.090]; +0.007 [−0.004; 0.019] | T4, `card.json` and `data.csv` |
| tracks/identify.md, eBL | 0.468 against 0.403, 62 pieces | 0.475 against 0.410, 61 pieces | I1, `card.json` and `data.csv` |
| I1, card: eBL pieces with a line on another tablet | 62 of 310 | 61 of 310 | I1, `data.csv` |
| README.md, track 3 | one gap in ten | one gap in nine | G1: 2,388 of 21,271, 11.2% |
| HYPOTHESES.md, S1, touching joins | 0.431, "no interval recorded" | 0.431 [0.257; 0.622] | S1, `card.json` and `data.csv` |
| K2, card and HYPOTHESES.md | 199 copies from notes, 201 inferred | 202 and 194 | K2, `data.csv` |
| T4, card: number of variants | empty | 6 | T4 in HYPOTHESES.md and on its page |
| H2, card: programs | Python, numpy | also scipy, scikit-learn, opencv, torch and transformers | the unpublished code of the test imports them; versions: see below |
| H6 and H7, cards: data and sources | the eBL text snapshot was listed | removed | the unpublished code does not read it: H6 reads the W3Dge scans and their table of series, H7 the HeiCuBeDa scans and their catalogue |

**The versions in H2 were not recorded with the run.** They come from the `uv.lock` committed on 2026-12-23 at 09:02, before the count; the files of the count are from 19:54 to 19:59 the same day. So they are almost certainly the versions used, but no direct record exists. The page of H2 says so too.
