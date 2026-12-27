# T3. Do combined text signals and a neural encoder improve search?

- **Compared:** 237 queries. Sign search alone, a combination of signals, and the combination plus an encoder trained with a [contrastive goal](../../LITERATURE.md#oord2018representation).
- **Result (tuning):** top-50 0.582, 0.696 and 0.717. Everything together over sign search +0.135 [0.087; 0.188], the combination alone +0.114 [0.064; 0.165]. The encoder alone was weaker than plain search (0.392) and adds +0.021 [0.000; 0.043] to the combination.
- **Control:** the same on surviving signs only, with an encoder trained without restored signs. Sign search falls to 0.350, everything together to 0.582: **+0.232** [0.162; 0.303]. The combination alone gives +0.219 [0.153; 0.286], the encoder adds +0.013 [−0.013; 0.042]. All cross-validated by tablet group.
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Both encoders were trained again. Was, on surviving signs only: +0.215 [0.146; 0.285]. The main number is the same.
- **Verdict: holds.** **Verdict changed on 2026-12-25**, was "not proven": the control had never been run. The rule was fixed before the control was counted, but after the main number was known. It judges everything together: the gain belongs to the combined signals. We see no use for the encoder.
- **Weak point:** the signals were chosen on these same queries. [T7](../T7/README.md) is the test on held-out tablets.
- **Code:** [combine.py](../../src/combine.py), [encoder.py](../../src/encoder.py).
