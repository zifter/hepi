# R8. Can we mass-search the 68,937 fragments that have no text?

- **Compared:** expected precision of the most confident first places, assuming 3.5% of pieces have a partner in the database.
- **Result (tuning):** top 1%: about 0.07 [0; 0.18] right. Top 2%: 0.045 [0; 0.10].
- **Control:** with the site's reading, 0.00 [0; 0.07] and 0.02 [0; 0.05].
- **Verdict: closed.** The list would be mostly false pairs.
- **Weak point:** the estimate rests on 11 correct first places, and it predates the leak recheck.
- **Not recounted:** counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
