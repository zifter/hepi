# Log entries

One small file for every pull request, so that two pull requests never edit the same lines. Name it `YYYY-MM-DD-short-name.md` and copy this:

```markdown
# <question or change, in one line>

- **Date:** 2026-12-31
- **Who:** @your-github-name
- **Kind:** test | repeat | correction | candidate | verdict | question | process
- **Track:** joins | identify | restore | reassemble | undeciphered | all
- **Result against comparison:** the number, its interval, and what it is compared with; "none" if nothing was counted
- **Verdict:** holds | fails | not proven | exploratory | closed | none
- **Next step:** what would settle the question
```

Change only your own file. When a later pull request corrects your result, it adds its own entry with a link to yours. Read them all with `cat log/*.md`. The first version, of 2026-12-25, collected 44 earlier tests in [HYPOTHESES.md](../HYPOTHESES.md): 9 hold, 18 fail, 11 not proven, 6 closed.
