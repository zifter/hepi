<!-- Built by tools/build_site.py from tracks/identify/. Do not edit: change the files there. -->
# Track 2. Identify a fragment

**Question:** which composition is it, and which part of it?

| Question | Best answer so far | Limit | What would settle it |
| --- | --- | --- | --- |
| Which text is it? | On literary pieces from CDLI the right one comes first in 0.903, the measure of eBL gives 0.828 ([I1](../hypotheses/I1/README.md)) | On eBL falls short: the line is right in 0.571, and we asked for 0.85 | More labelled lines for eBL |
| Which series does a real piece belong to, if nobody has named it? | On pieces that eBL named after 2023 a program was sure of 58 of 441, and 53 of these names were right: 91.4% [81.0; 97.1] ([I2](../hypotheses/I2/README.md)) | Not proven as a whole. The list passed with nothing to spare, the first choice is right in only 46.2%, and the right series was always in the library | Sure names for pieces that have none, judged by a specialist, and more than 58 of them |
| Which line? | Right to within 2 in 0.896 on CDLI | 0.571 on eBL, we asked for 0.85 | The same |
| Can it say "I do not know this text"? | Yes: 0.003 false claims when the text was removed, on pieces cut by a computer. On real pieces, with the series removed, more: 6 of 441 (1.4%), accepted only by a limit made milder before the count ([I2](../hypotheses/I2/README.md)) | It claims to know only a third of the known texts | Real pieces that nobody has identified, judged by a specialist |

**Rules that we learned**

- Remove the fragment's own label and every remark that names the text.
- Keep all pieces of one tablet in one half.
- Allow the answer "unknown composition", and measure it.

**Likely trap:** an editor's restorations come from the composition itself, so they give the answer away ([trap 3](../traps/03-restored.md)).

Rules: [AGENTS.md](../AGENTS.md#tracks).
