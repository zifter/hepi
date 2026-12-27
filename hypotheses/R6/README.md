# R6. Does a rare-sign classifier help find copies?

- **Compared:** the new reading with and without the classifier ([DeiT III](../../LITERATURE.md#touvron2022deit)); 217 pieces, 211 tablets, target is a known **copy**.
- **Result (tuning pieces, rule written first):** top-10 0.553 → 0.641. Top-10 plus mean reciprocal rank: +0.128 [0.066; 0.190].
- **Control:** with all copies removed from the language model: +0.120 [0.059; 0.182].
- **Verdict: holds, for copies only.**
- **Weak point:** an earlier attempt missed its own condition (0.836 of signs right, 0.87 required), so a new rule was written for other pieces.
- **Not recounted:** counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
