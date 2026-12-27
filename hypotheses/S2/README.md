# S2. Do six photo views give enough 3D shape?

- **Compared:** shape rebuilt from photos against 42 real scans; then 16 touching joins with edges photographed on both pieces.
- **Result (tuning):** error 0.40 mm from outlines, 0.36–0.39 mm from a [depth network](../../LITERATURE.md#yang2024depth). A break needs about 0.2–0.3 mm. Thickness against hard copies: 0.637 [0.39; 0.92]; other features are near 0.5.
- **Correction (2026-12-25):** those errors mix broken edges with the smooth edges of complete tablets. On the 56 edges of 14 broken pieces the error is 0.66 mm [0.53; 1.01] from outlines and 0.73 [0.55; 1.02] from the depth network.
- **Control:** opposite views show the same outline, so six views are really three.
- **Verdict: fails.** On broken edges even the lower end is above 0.3 mm.
- **Weak point:** only 16 suitable joins. Which scans are broken pieces was judged by eye. Not recalculated after the scale fix.
- **Code:** not published.
