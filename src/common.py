"""Shared helpers: paths, loading the eBL snapshot, removing hints from the text.

Two folders, both outside git:
  JOINS_DATA  downloaded inputs, read only (default ./data)
  JOINS_WORK  everything the scripts compute (default ./work)

JOINS_PARSER  "new" (default): the corrected reading of the text, src/parse.py. "old": src/parse_old.py, with which the published numbers were counted;
              verify.py --full and --add set it themselves. Set it for all steps of a run: a text read by the other parser is refused."""

import hashlib, json, os, pickle, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("JOINS_DATA") or ROOT / "data").expanduser()
WORK = Path(os.environ.get("JOINS_WORK") or ROOT / "work").expanduser()
WORK.mkdir(parents=True, exist_ok=True)
RESULTS = WORK / "results"
RESULTS.mkdir(exist_ok=True)
PARSER = os.environ.get("JOINS_PARSER") or "new"
if PARSER not in ("new", "old"):
    raise ValueError(f"JOINS_PARSER must be new or old, not {PARSER}")
JOBS = int(os.environ.get("JOINS_JOBS", 2))  # parallel processes


def load():
    """{fragment number: record}. One number occurs twice in the snapshot, so always number fragments through this function."""
    return {f["_id"]: f for f in json.load(open(DATA / "fragments.json", encoding="utf8"))}


def save_parse(P, folder, parser=PARSER):
    """parse.pkl, and beside it which parser read the text. The label goes first and comes last: a broken run leaves none."""
    label = folder / "parse-by.txt"
    label.unlink(missing_ok=True)
    with open(folder / "parse.pkl", "wb") as f:
        pickle.dump(P, f, 4)
    label.write_text(parser + "\n")


def load_parse(folder):
    """The text that parse.py or hit_pieces.py left in this folder, if it was read by the parser of this run."""
    label = folder / "parse-by.txt"
    was = label.read_text().strip() if label.is_file() else "unknown"
    if was != PARSER:
        raise SystemExit(
            f"{folder / 'parse.pkl'} was read by the {was} parser, and this run wants the {PARSER} one. "
            "Set JOINS_PARSER to old (published numbers) or new, the same for all steps, and start again with src/parse.py."
        )
    with open(folder / "parse.pkl", "rb") as f:
        return pickle.load(f)


def clean_atf(atf):
    """Drops comment lines (#note, //parallels): scholars write the answer there."""
    keep = [l for l in atf.split("\n") if l.strip() and not l.startswith(("#", "//", "$", "&"))]
    return "\n".join(re.sub(r"@(?:bib|url)\{[^}]*\}(?:\{[^}]*\})?", "", l) for l in keep)


def sign_lines(f):
    return [l.split() for l in f["signs"].split("\n") if l.strip()]


def ngrams(f, ns=(1, 2, 3)):
    out = set()
    for t in sign_lines(f):
        for n in ns:
            for i in range(len(t) - n + 1):
                g = tuple(t[i : i + n])
                if "X" not in g:  # X = unreadable sign
                    out.add(g)
    return out


def halves(ids):
    """{fragment number: "dev" or "test"}. The halves were frozen before any result was seen: a seeded coin toss per group of possibly-one-tablet.
    splits/ lists both halves as the first 10 hex digits of the sha256 of the numbers; the held-out list also has pieces that are not in the snapshot.
    A piece in neither list has no half until JOINS_DATA/roles.json gives it one ({number: "dev" or "test"}): it never slips into the tuning half unseen."""
    test, dev = (set((ROOT / "splits" / f"{n}-sha256.txt").read_text().split()) for n in ("heldout", "tuning"))
    roles = json.loads((DATA / "roles.json").read_text(encoding="utf8")) if (DATA / "roles.json").is_file() else {}
    out, lost = {}, []
    for i in ids:
        h = hashlib.sha256(i.encode()).hexdigest()[:10]
        frozen = "test" if h in test else "dev" if h in dev else None
        given = roles.get(i)
        if given not in (None, "dev", "test") or frozen and given and given != frozen:
            raise ValueError(f"roles.json gives {i} the half '{given}'" + (f", but it was frozen as '{frozen}'" if frozen else ""))
        out[i] = frozen or given
        if not out[i]:
            lost.append(i)
    if lost:
        raise ValueError(
            f"{len(lost)} pieces, such as {lost[0]}, are not in the snapshot of 2023 and belong to no half. "
            "To add new material use: python verify.py ID --add FOLDER --to train|test|search"
        )
    return out
