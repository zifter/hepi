"""Checks the links in all Markdown files: files inside the repository and headings they point to.

Usage: check_links.py [--external]. With --external it also opens web links, except eBL pages, which we do not query, and pages of this repository."""

import re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SKIP = re.compile(r"ebl\.(lmu|badw|uni-muenchen)\.|github\.com/zifter/hepi")


def anchors(text):
    """Heading names as GitHub makes them, plus explicit <a id>."""
    out = set(re.findall(r'<a id="([^"]+)"', text))
    for h in re.findall(r"^#+ (.+)$", re.sub(r"```.*?```", "", text, flags=re.S), re.M):
        s = re.sub(r"[^\w\- ]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).strip().lower()).replace(" ", "-")
        n = s
        k = 0
        while n in out:
            k += 1
            n = f"{s}-{k}"
        out.add(n)
    return out


def check(path, text, root=ROOT):
    """(broken local links, web links) of one file."""
    bad, web = [], []
    for t in LINK.findall(re.sub(r"```.*?```", "", text, flags=re.S)):
        if t.startswith(("http://", "https://")):
            web.append(t)
            continue
        name, _, a = t.partition("#")
        target = (path.parent / name).resolve() if name else path
        if root not in (target, *target.parents) or not target.exists():
            bad.append(f"no such file: {t}")
        elif a and (target.suffix != ".md" or a not in anchors(target.read_text())):
            bad.append(f"no such heading: {t}")
    return bad, web


if __name__ == "__main__":
    files = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "*.md"],
        cwd=ROOT,
        capture_output=True,
        check=True,
        text=True,
    ).stdout.split("\0")
    n = 0
    web = {}
    for f in filter(None, files):
        b, w = check(ROOT / f, (ROOT / f).read_text())
        n += len(b)
        [print(f"{f}: {x}") for x in b]
        [web.setdefault(x.split("#")[0], f) for x in w]
    if "--external" in sys.argv:
        for u, f in sorted(web.items()):
            if SKIP.search(u):
                print("skipped", u)
                continue
            try:
                urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "link-check"}), timeout=30).close()
            except urllib.error.HTTPError as e:
                if e.code in (308, 403, 429):
                    print("open by hand,", e.code, u)
                    continue
                print(f"{f}: {u}: {e.code}")
                n += 1
            except Exception as e:
                print(f"{f}: {u}: {getattr(e, 'code', e)}")
                n += 1
            time.sleep(1)
    print(len(web), "web links,", n, "problems")
    sys.exit(bool(n))
