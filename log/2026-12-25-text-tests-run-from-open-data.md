# Five text tests can be repeated from the open data

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** repeat
- **Track:** joins
- **Result against comparison:** T3, T4, T5, T6 and K3 now run from the 74 MB snapshot. T6 is the same, 14 and 15 of 40. T5 is the same, on new queries +0.019 instead of +0.021. T3 is the same, +0.135 [0.086; 0.186], and its missing control on surviving signs gives +0.215 [0.146; 0.285]. T4 on surviving signs gives +0.013 [0.000; 0.025] instead of 0.000. K3 keeps 42% [32; 53] of touching joins instead of 61%, because the open labels name other joins
- **Verdict:** T3 changes from not proven to holds; the others stay
- **Next step:** T3 on tablets that had no part in choosing the signals

**T3.** The rule did not change. The control was counted after the main number was known, but the rule already named it. The encoder is not what helps: without restored signs it adds 0.004 [−0.022; 0.028].

**T4.** The features are identical to the first count and the base is identical too. The order of the features was not written down then; five other orders give 0.008 to 0.011. We keep the new number and do not look for the order that returns 0.000.

**K3.** The first count took *touching* and *with a gap* from the eBL website. We cannot pass that list on, so the entry now uses the notes in the snapshot. On the pairs that both lists call touching, the first program also kept 40%.
