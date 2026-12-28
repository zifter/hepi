<!-- Built by tools/build_site.py from tracks/identify/. Do not edit: change the files there. -->
# Track 2. Identify a fragment

**Question:** which composition is it, and which part of it?

| Question | Best answer so far | Limit | What would settle it |
| --- | --- | --- | --- |
| Which text is it? | On literary pieces from CDLI the right one comes first in 0.903, the measure of eBL gives 0.828 ([I1](../hypotheses/I1/README.md)) | On eBL falls short: the line is right in 0.571, and we asked for 0.85 | More labelled lines for eBL |
| Which line? | Right to within 2 in 0.896 on CDLI | 0.571 on eBL, we asked for 0.85 | The same |
| Can it say "I do not know this text"? | Yes: 0.003 false claims when the text was removed | It claims to know only a third of the known texts | Real pieces that nobody has identified, judged by a specialist |

**Rules that we learned**

- Remove the fragment's own label and every remark that names the text.
- Keep all pieces of one tablet in one half.
- Allow the answer "unknown composition", and measure it.

**Likely trap:** an editor's restorations come from the composition itself, so they give the answer away ([trap 3](../traps/03-restored.md)).

Rules: [AGENTS.md](../AGENTS.md#tracks).
