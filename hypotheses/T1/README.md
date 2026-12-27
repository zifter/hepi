# T1. Can an agent pick the join from a list of 50 candidates?

- **Compared:** 55 queries, one per tablet group, each with the true partner among 50 candidates. Agent (Opus) against a [logistic regression](../../LITERATURE.md#cox1958regression) trained on tuning data and plain sign search.
- **Result (held-out):** first place 33, 16 and 11 of 55. Against the regression the agent won 21 and lost 4, p = 0.0009 ([McNemar's test](../../LITERATURE.md#mcnemar1947note), exact). Top-10: 53 against 47, p = 0.07, not proven.
- **Control:** with editors' restorations removed, 34 of 55. Asked from memory, the model named the fragment's own number once in 55 and the partner once in 55.
- **Verdict: holds**, for this narrow task.
- **Weak point:** the true partner reaches the top 50 in only 49% of cases (243 queries). The agent was told a partner exists. Its confidence is too high: at a stated 0.8 or more, 23 of 34 were right.
- **Code:** [agent.py](../../src/agent.py), [stress.py](../../src/stress.py), [score.py](../../src/score.py), [rerank_simple.py](../../src/rerank_simple.py).
