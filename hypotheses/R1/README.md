# R1. Can we search with automatic sign readings from photos?

- **Compared:** 282 queries from 245 tablets. The query text was replaced by the site's automatic reading.
- **Result (tuning, nested):** top-10 0.202 [0.153; 0.254]; with real text 0.585.
- **Control:** another tablet's reading gives 0.007. **Correction:** after removing every query whose reading shares even one triple with the target, 219 remain: 0.146 against 0.009, +0.137 [0.088; 0.190].
- **Verdict: holds, weakly.** It missed our usefulness rule of at least half the text result.
- **Weak point:** only 22% of the sign triples are read correctly.
- **Not recounted:** counted before [an error in reading the text](../../traps/16-bar.md) was corrected.
- **Code:** not published.
