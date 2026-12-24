# Do the old verdicts follow from their rules?

- **Date:** 2026-12-25
- **Who:** @zifter, with an AI agent
- **Kind:** correction
- **Track:** joins
- **Result against comparison:** 7 of 44 verdicts disagreed with the rule in their card. Five verdicts changed: T6, S1, S4, K4 from fails to not proven, H3 from holds to fails (0.704 [0.63; 0.77] against the target of 0.80; the difference itself is there). Two rules were wrong and changed: T3 and S2
- **Verdict:** none
- **Next step:** larger tests for T6, S1 and K4

The two rules. **T3:** the question names combined signals and the encoder, but the rule judged only the encoder. It now judges both together, +0.135 [0.086; 0.187]; the control without restored signs was never run, so the verdict stays *not proven*. **S2:** the rule averaged broken edges with the smooth edges of complete tablets, and the interval took the four sides of one scan as independent. On broken edges alone the error is 0.73 mm [0.55; 1.02], so the verdict stays *fails*. Both corrections were made after the numbers were known, and both happen to return the old verdict: please look at them with that in mind.
