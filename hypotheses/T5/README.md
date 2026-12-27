# T5. Does it help if two pieces rank each other highly?

- **Compared:** baseline against baseline plus reciprocity, with copies left among the candidates.
- **Result:** tuning, 324 queries: top-10 +0.056 [0.025; 0.088], but on newly added queries only +0.021 [−0.006; 0.051]. Held-out, 347 queries: 0.337 → 0.383, +0.046 [0.009; 0.082].
- **Repeated:** the tuning numbers come from the published code. The first script gave the same gain, and +0.021 on the new queries.
- **Control:** old and new queries reported separately. An earlier +0.085 was inflated by choosing the feature on the same data.
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: +0.050 [0.019; 0.082], new queries +0.019 [−0.009; 0.050], held-out +0.046.
- **Verdict: not proven** as a claim of its own. The held-out number is encouraging, but the written rule named it a side number.
- **Weak point:** in the held-out half the gain comes from touching joins, not from joins with a gap.
- **Code:** [reciprocal.py](../../src/reciprocal.py) for the tuning half; the `reciprocal` set in [final.py](../../src/final.py) for the held-out half.
