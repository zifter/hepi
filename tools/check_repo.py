"""Checks what may be in the repository: no photos (drawings as assets/*.svg are fine), no large or binary files except those named in docs/media.json, no local paths or e-mail addresses, and well-formed candidate files, log entries, hypothesis cards and lines of known-joins/.

Usage: check_repo.py. Looks at every file git knows about or would add. Exit code 1 if something is wrong."""

import csv, hashlib, json, posixpath, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
sys.dont_write_bytecode = True
import build_site, cards, known

MAX = 300_000  # bytes per file
# The only photos, pictures and 3D models allowed here: each file is named with its checksum, licence, author and source. Another file, or another
# picture under a listed name, is refused. Only the maintainer adds a line, after reading the licence at the source.
MEDIA = ROOT / "docs/media.json"
MEDIA_TYPES, MEDIA_MAX = {".webp", ".bin"}, 1_000_000
MEDIA_DIRS = (("docs", "depth-networks"), ("docs", "candidates"), ("docs", "cuneiform"))
MEDIA_FIELDS = ("file", "sha256", "what", "author", "licence", "licence_url", "source", "changes")
TEXT = {".md", ".py", ".c", ".csv", ".txt", ".toml", ".yml", ".yaml", ".json", ".bib"}
NAMES = {"LICENSE", ".gitignore"}
PAGE = {".html", ".css", ".js"}  # only in docs/, for GitHub Pages
BAD = {
    "local path": re.compile(r"(?:/Users/|/home/|[A-Z]:\\Users\\)(?!runner\b)[\w.-]+"),
    "e-mail address": re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I),
    # an image link may only point to a drawing in assets/; an HTML image tag also to a CC0 photo in docs/cuneiform/, listed in docs/media.json
    "embedded image": re.compile(
        r"data:imag[e]/(?!svg)|<imag[e]\b|!\[[^\]]*\]\((?!(?:\.\./)*assets/[\w./-]+\.svg\))|<im[g]\b(?![^>]*\bsrc=[\"'](?:(?:\.\./)*assets/[\w./-]+\.svg|docs/cuneiform/[\w-]+\.webp)[\"'])",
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


ADDRESS = {
    "tlhdig": r"https://zenodo\.org/records/24373727",
    "cdli": r"https://cdli\.earth/P\d{6}",
    "ebl-2023": r"https://www\.ebl\.lmu\.de/library/\S+",
    "hepi": r"https://\S+",
}
DAY = re.compile(r"\d{4}-\d\d-\d\d")


def marks(R):
    """Problems of known-joins/contradicted.csv: every mark needs evidence and a link that is really in the list."""
    if not R or R[0] != known.MARKS:
        return ["wrong heading, it must be " + ",".join(known.MARKS)]
    out, reg, seen = [], known.Registry(), set()
    for n, r in enumerate(R[1:], 2):
        if len(r) != len(known.MARKS):
            out.append(f"line {n}: {len(r)} cells instead of {len(known.MARKS)}")
            continue
        d = dict(zip(known.MARKS, r))
        p = reg.pair(d["a"], d["b"])
        file, _, place = d["evidence"].partition("#")
        page = ROOT / file
        heads = re.findall(r"^#+ (.*)$", page.read_text(encoding="utf8"), re.M) if page.is_file() else []
        same = (frozenset((known.key(d["a"]), known.key(d["b"]))), d["status"], d["source_id"])
        for bad, what in (
            (d["status"] not in known.STATUS, f"unknown status {d['status']}"),
            (place not in {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in heads}, "the evidence must be a heading in this repository"),
            (p["verdict"] == "none", "the registry has no such link"),
            (d["source_id"] and d["source_id"] not in {x["source_id"] for x in p["lines"]}, "no line of this pair has this source_id"),
            (not DAY.fullmatch(d["checked_on"]), "checked_on must be a date"),
            (same in seen, "the same line twice"),
        ):
            if bad:
                out.append(f"line {n}: {what}")
        seen.add(same)
    return out


def registry(path, text):
    """Problems of one table in known-joins/."""
    p = Path(path)
    src = p.parent.name
    R = list(csv.reader(text.split("\n")[:-1]))
    if p.name == "contradicted.csv":
        return marks(R)
    if src not in known.SOURCES or len(p.parts) != 3:
        return [f"unknown source {src}: add it to known.SOURCES, with its licence in known-joins/README.md"]
    if p.name.startswith("unresolved"):
        want = ["source_id", "as_written", "reason", "url"]
        return [f"line {n}: needs {len(want)} filled cells" for n, r in enumerate(R, 1) if len(r) != len(want) or not all(r)] + (
            [] if R and R[0] == want else ["wrong heading"]
        )
    if not R or R[0] != known.COLUMNS:
        return ["wrong heading, it must be " + ",".join(known.COLUMNS)]
    out, seen = [], set()
    for n, r in enumerate(R[1:], 2):
        if len(r) != len(known.COLUMNS):
            out.append(f"line {n}: {len(r)} cells instead of {len(known.COLUMNS)}")
            continue
        d = dict(zip(known.COLUMNS, r))
        a, b = known.key(d["a"]), known.key(d["b"])
        same = (frozenset((a, b)), d["relation"], d["source_id"])
        for bad, what in (
            (not re.search(r"\d", a) or not re.search(r"\d", b), "a piece has no number"),
            (a == b, "both pieces are the same"),
            (known.show(d["a"]) != d["a"] or known.show(d["b"]) != d["b"], "spelling differs from known.show()"),
            (d["relation"] not in known.RELATIONS, f"unknown relation {d['relation']}"),
            (d["source"] != src, f"source {d['source']} in the folder {src}: licences must not be mixed"),
            (not d["source_id"], "no source_id"),
            (not re.fullmatch(ADDRESS[src], d["url"]), "the address does not belong to the source"),
            (not DAY.fullmatch(d["checked_on"]), "checked_on must be a date"),
            (d["stated_date"] and not re.fullmatch(r"\d{4}(-\d\d){0,2}", d["stated_date"]), "stated_date must be a date or empty"),
            (same in seen, "the same line twice"),
        ):
            if bad:
                out.append(f"line {n}: {what}")
        seen.add(same)
    return out


def media():
    """{path inside the repository: line of docs/media.json}"""
    return {f"docs/{x['file']}": x for x in json.loads(MEDIA.read_text(encoding="utf8"))["files"]}


def media_problems(path, data, line):
    """Problems of a listed photo, picture or model."""
    p = Path(path)
    out = [f"docs/media.json: {k} missing" for k in MEDIA_FIELDS if not str(line.get(k) or "").strip()]
    if p.suffix not in MEDIA_TYPES or p.parts[:2] not in MEDIA_DIRS:
        out.append(f"a listed file must be {' or '.join(sorted(MEDIA_TYPES))} in {', '.join('/'.join(d) + '/' for d in MEDIA_DIRS)}")
    if len(data) > MEDIA_MAX:
        out.append(f"larger than {MEDIA_MAX // 1000} kB")
    if hashlib.sha256(data).hexdigest() != line.get("sha256"):
        out.append("not the file whose licence was checked: the checksum in docs/media.json differs")
    if not all(str(line.get(k, "")).startswith("https://") for k in ("licence_url", "source")):
        out.append("docs/media.json: licence_url and source must be links")
    return out


def without_listed(path, text, listed):
    """A page without its links to listed pictures: any other picture is still found."""
    here = Path(path).parent

    def one(m):
        src = re.findall(r"""[\s"'/]((?:[\w-]+-)?src(?:set)?)\s*=\s*["']?([^"'\s>]*)""", m[0], re.I)
        return "" if len(src) == 1 and src[0][0].lower() == "src" and (here / src[0][1]).as_posix() in listed else m[0]

    def drawn(m):  # a photo inside an SVG drawing
        src = re.findall(r"""[\s"'/]((?:[\w-]+[:-])?(?:href|src))\s*=\s*["']?([^"'\s>]*)""", m[0], re.I)
        return "" if len(src) == 1 and src[0][0].lower() == "href" and (here / src[0][1]).as_posix() in listed else m[0]

    return re.sub(r"<imag[e]\b[^>]*>", drawn, re.sub(r"<im[g]\b[^>]*>", one, text))


def without_listed_md(path, text, listed):
    """A Markdown file without its links to listed pictures: any other picture is still found."""
    here = posixpath.dirname(path)
    return re.sub(
        r"!\[[^\]]*\]\(([^()\s]+)\)", lambda m: "" if posixpath.normpath(posixpath.join(here, m[1])) in listed else m[0], text
    )


def problems(path, data, listed=None):
    """Problems of one file, given its path inside the repository and its bytes."""
    p = Path(path)
    listed = media() if listed is None else listed
    if path in listed:
        return media_problems(path, data, listed[path])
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
    if page:
        text = without_listed(path, text, listed)
    if p.suffix == ".md":
        text = without_listed_md(path, text, listed)
    for n, line in enumerate(text.split("\n"), 1):
        out += [f"line {n}: {what}" for what, rx in BAD.items() if rx.search(line)]
    if p.parts[0] == "candidates" and p.suffix == ".md" and p.name != "README.md":
        out += candidate(p.name, text)
    if p.parts[0] == "log" and p.name != "README.md":
        out += log_entry(p.name, text)
    if p.parts[0] == "known-joins" and p.suffix == ".csv":
        out += registry(path, text)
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
    for f in media():
        if f not in files:
            print(f"docs/media.json: {f} is not there")
            bad += 1
    for x in cards.all_problems():
        print(x)
        bad += 1
    try:
        stale = build_site.old(build_site.pages())
    except (KeyError, TypeError, ValueError) as e:  # a card without a field that the page needs; still an error
        print(f"the pages cannot be built: {type(e).__name__} {e}")
        bad += 1
    else:
        if stale:
            print("built files are out of date, run python tools/build_site.py:", *(p.relative_to(ROOT) for p in stale[:9]), "..." * (len(stale) > 9))
            bad += 1
    print(n, "files checked,", bad, "problems")
    sys.exit(bool(bad))
