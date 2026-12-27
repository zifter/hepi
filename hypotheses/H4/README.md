# H4. Can a network learn the scribe's hand?

- **Compared:** a ready-made image network ([DINOv2](../../LITERATURE.md#oquab2023dinov2)) against a layer trained on known tablets; hard copies.
- **Result (tuning):** ready-made 0.720 [0.65; 0.79], trained 0.732 [0.66; 0.80].
- **Control:** the same training with shuffled tablet labels: 0.731 [0.66; 0.80].
- **Verdict: not proven.** Training did not learn the hand on these pairs. **Verdict changed on 2026-12-25**, was "fails": all the hard copies were named by a rule (a copy of a piece is a copy of its partner), nobody looked at the pairs.
- **Weak point:** a small training set.
- **Code:** not published.
