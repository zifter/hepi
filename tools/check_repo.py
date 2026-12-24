"""Checks what may be in the repository: no photos (drawings as assets/*.svg are fine), no large or binary files, no local paths or e-mail addresses, and well-formed candidate files, log entries and hypothesis cards.

Usage: check_repo.py. Looks at every file git knows about or would add. Exit code 1 if something is wrong."""

import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.dont_write_bytecode = True
import build_site, cards
MAX = 300_000  # bytes per file
TEXT = {".md", ".py", ".c", ".csv", ".txt", ".toml", ".yml", ".yaml", ".json", ".bib"}
NAMES = {"LICENSE", ".gitignore"}
PAGE = {".html", ".css", ".js"}  # only in docs/, for GitHub Pages
BAD = {
    "local path": re.compile(r"(?:/Users/|/home/|[A-Z]:\\Users\\)(?!runner\b)[\w.-]+"),
    "e-mail address": re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I),
    # an image link may only point to a drawing in assets/
    "embedded image": re.compile(
        r"data:imag[e]/(?!svg)|!\[[^\]]*\]\((?!(?:\.\./)*assets/[\w./-]+\.svg\))|<im[g]\b(?![^>]*\bsrc=[\"'](?:\.\./)*assets/[\w./-]+\.svg[\"'])",
        re.I,
    ),
}
HEADINGS = ["## For", "## Against", "## Edges and columns", "## Join or copy?", "## Missing", "## Verdicts"]
LOG = ["Date", "Who", "Kind", "Track", "Result against comparison", "Verdict", "Next step"]


def candidate(name, text):
    """Problems of one file in candidates/."""
    out = [f"heading missing: {h}" for h in HEADINGS if not re.search(rf"^{re.escape(h)}\s*$", text, re.M)]
    status = re.search(r"^Status: (.+?)\s*$", text, re.M)
    status = status and status[1]
    if name.startswith("example-"):
        return out + ([] if status == "published" else ["an example must have 'Status: published'"])
    if status not in ("unverified", "confirmed", "rejected"):
        out.append("the status must be 'Status: unverified'")
    verdicts = text.split("## Verdicts")[-1].strip()
    empty = not verdicts or verdicts.startswith("None yet")
    if status in ("confirmed", "rejected") and empty:
        out.append("a status other than unverified needs a specialist's verdict in the file")
    if (
        status == "unverified"
        and name != "TEMPLATE.md"
        and re.search(r"\b(?:is|are|proven|proved|confirmed)\s+(?:a\s+)?(?:new\s+)?join\b", text.split("## Verdicts")[0], re.I)
    ):
        out.append("an unverified pair must not be called a join")
    return out


def log_entry(name, text):
    """Problems of one file in log/."""
    out = [] if re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md", name) else ["name it YYYY-MM-DD-short-name.md"]
    return out + [f"line missing or empty: {x}" for x in LOG if not re.search(rf"^- \*\*{x}:\*\* *\S", text, re.M)]


def problems(path, data):
    """Problems of one file, given its path inside the repository and its bytes."""
    p = Path(path)
    out = []
    if len(data) > MAX:
        out.append(f"larger than {MAX // 1000} kB")
    drawing = p.suffix == ".svg" and p.parts[0] == "assets"
    page = p.suffix in PAGE and p.parts[0] == "docs"
    if p.suffix.lower() not in TEXT and p.name not in NAMES and not drawing and not page:
        out.append("file type not allowed (photos, archives, models and data stay outside)")
    try:
        text = data.decode("utf8")
    except UnicodeDecodeError:
        return out + ["not a text file"]
    if "\0" in text:
        out.append("binary content")
    if drawing and re.search(r"<script|<foreignObject|\bon\w+\s*=|href=[\"'](?!#)", text, re.I):
        out.append("a drawing may not contain scripts or outside links")
    for n, line in enumerate(text.split("\n"), 1):
        out += [f"line {n}: {what}" for what, rx in BAD.items() if rx.search(line)]
    if p.parts[0] == "candidates" and p.suffix == ".md" and p.name != "README.md":
        out += candidate(p.name, text)
    if p.parts[0] == "log" and p.name != "README.md":
        out += log_entry(p.name, text)
    return out


if __name__ == "__main__":
    files = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, check=True, text=True
    ).stdout.split("\0")
    bad = n = 0
    for f in sorted(filter(None, files)):
        p = ROOT / f
        if p.is_symlink():
            print(f"{f}: symbolic links are not allowed")
            bad += 1
            continue
        if not p.exists():
            continue
        n += 1
        for x in problems(f, p.read_bytes()):
            print(f"{f}: {x}")
            bad += 1
    for x in cards.all_problems():
        print(x)
        bad += 1
    if not build_site.OUT.is_file() or build_site.OUT.read_text(encoding="utf8") != build_site.text():
        print("docs/cards.js is out of date: run python tools/build_site.py")
        bad += 1
    print(n, "files checked,", bad, "problems")
    sys.exit(bool(bad))
