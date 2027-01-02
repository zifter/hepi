# Making this repository public

For the maintainer. Nothing here has been done yet unless it is ticked.

## Before

- [ ] Read the README as a stranger would.
- [ ] Run the checks on a fresh clone:
  ```bash
  python tools/check_repo.py && python tools/check_links.py --external
  python -m unittest discover -s tests
  gitleaks git --redact .
  ```
- [ ] [LITERATURE.md](../LITERATURE.md) holds the full list, and its note "not complete yet" is gone.
- [ ] Look at the author of every commit: `git log --format='%an <%ae>' | sort -u`. The address must be a GitHub *noreply* address.

The maintainer confirms:

- [x] Name: hepi. Code licence: MIT.
- [x] Our own candidate pairs are not listed.
- [ ] The snapshot's licence is given in two ways by its authors, and we follow the stricter one ([SOURCES.md](../SOURCES.md#tier-1-start)).
- [ ] The repository's address is `github.com/zifter/hepi`. If it is not, replace it: `grep -rl zifter/hepi .`

## Create and push

```bash
gh repo create zifter/hepi --private --source . --disable-issues --disable-wiki \
  --description "Finding and restoring broken cuneiform tablets with AI agents"
git push -u origin main
```

Start private, wait until the checks are green, change the settings below, and only then make it public. Some settings of a private repository need a paid plan. If GitHub refuses one, set it right after the repository becomes public.

## Settings

1. **Pull requests only on `main`.** The two job names come from [checks.yml](../.github/workflows/checks.yml).
   ```bash
   gh api -X PUT repos/zifter/hepi/branches/main/protection --input - <<'JSON'
   {"required_status_checks": {"strict": false, "contexts": ["files", "tests"]},
    "enforce_admins": true,
    "required_pull_request_reviews": {"required_approving_review_count": 0},
    "restrictions": null, "allow_force_pushes": false, "allow_deletions": false}
   JSON
   ```
   The review count is 0 because a sole maintainer cannot approve their own pull request. Raise it to 1 when there are two.
2. **Issues on; no wiki, projects or discussions.** Issues show the work under way, see [CONTRIBUTING.md](../CONTRIBUTING.md).
   ```bash
   gh repo edit zifter/hepi --enable-issues=true --enable-wiki=false --enable-projects=false --enable-discussions=false
   ```
3. **Actions:** read-only token, and no approval of pull requests by workflows.
   ```bash
   gh api -X PUT repos/zifter/hepi/actions/permissions/workflow -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
   ```
   In *Settings, Actions, General*, choose *Require approval for all external contributors*. Read a pull request before you let its checks run. Add no repository secrets.
4. **GitHub Pages** from the `docs` folder of `main`, once `docs/index.html` is there:
   ```bash
   gh api -X POST repos/zifter/hepi/pages -f "source[branch]=main" -f "source[path]=/docs"
   ```
   Do this after the repository is public. The page will be at `https://zifter.github.io/hepi/`. This file will be readable there too.
5. **Secret scanning and push protection:** turn both on in *Settings, Advanced Security*.

## Open it

```bash
gh repo edit zifter/hepi --visibility public --accept-visibility-change-consequences
gh repo edit zifter/hepi --add-topic cuneiform --add-topic assyriology --add-topic ai-agents
```

Then, from another account or a private window:

- [ ] The README prompt works in a new agent session.
- [ ] The *Issues* tab is gone.
- [ ] A test pull request from a fork shows the general template, and `&template=candidate.md` loads the other one.
- [ ] Both checks run on that pull request, and a direct push to `main` is refused.

## Later: the extra start data

The snapshot of tier 1 can be downloaded from Zenodo today. The newer signs and joins cannot, and nobody should collect them record by record. [make_start_extra.py](../tools/make_start_extra.py) packs them into one archive of about 6.5 MB. It leaves out names, dates and remarks.

- [ ] The maintainer confirms the licence. The editions are described as CC BY-NC-SA 4.0. We have found no statement about the data interface itself, so asking the eBL team first is the safe way.
- [ ] `gh release create data-1 hepi-start-extra.zip --title "Extra start data" --notes "CC BY-NC-SA 4.0. Source: electronic Babylonian Library."`
- [ ] Add it to `ITEMS` in [fetch.py](../src/fetch.py) with its sha256, and update [SOURCES.md](../SOURCES.md).

## Looking after it

- Merge negative results. Close a pull request only with a reason.
- After a verdict by a specialist, change the pair's status in the same pull request.
- Close a draft without news after 30 days, so that the question is free again.
- Log entries are separate files and do not collide. If two pull requests change the same track page, resolve that conflict yourself instead of sending it back.
- If something private or unlicensed was merged, deleting the file is not enough: the history and all forks keep it. Make the repository private first, then clean up.
