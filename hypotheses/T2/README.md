# T2. Can an agent also say "there is no join here"?

- **Compared:** 28 queries, each shown once with the partner in the list and once without.
- **Result (tuning):** at threshold 0.5, 16/28 correct, 5/28 wrong piece, 5/28 false alarms when no partner was present. At 0.9: 8, 4 and 2. Separation score 0.826; no interval was recorded.
- **Control:** the same query without its partner.
- **Verdict: not proven.** The threshold was never checked on held-out data.
- **Weak point:** very small sample.
- **Code:** not published.
