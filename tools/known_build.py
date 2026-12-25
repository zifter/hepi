"""Builds known-joins/ from the open downloads. Needs `src/fetch.py`, `src/fetch.py text --only cdli` and `src/fetch.py text --only tlhdig`.

Usage: known_build.py [--date YYYY-MM-DD]     the date on which the sources were read (default today)

One rule for all: every join a source states goes in, in the order of the piece numbers. Nothing is left out by hand and nothing is marked: our own doubts stand beside the
lists, in known-joins/contradicted.csv, which is written by hand and not touched either. A line that the
parser does not fully understand goes to unresolved.csv with a reason, not into the list. known-joins/hepi/links.csv is written by hand and not touched."""

import csv, html, io, os, re, sys, time, zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
import known as K

DATA = Path(os.environ.get("JOINS_DATA") or ROOT / "data").expanduser()
MAX = 280_000  # bytes per file, below the limit of check_repo.py
GAP, UNSPEC = "same tablet (gap)", "same tablet (unspecified)"
order = lambda s: [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in re.findall(r"\d+|[^\d]+", K.key(s))]


def links(chain):
    """[(name, joiner before it, doubtful)] -> [(a, b, relation)]. Each piece is linked to the nearest earlier piece that is certain."""
    out, last = [], None
    for name, joiner, doubt in chain:
        if last is not None and K.key(last) != K.key(name):
            out.append((last, name, "suggested" if doubt else GAP if joiner == "(+)" else "join"))
        if not doubt or last is None:
            last = name
    return out


# ---------- CDLI: the three fields that hold numbers of the object

DATE = r"\d{4}-\d\d-\d\d(?: (?:Bu|Ki|Th|AH|A))?, ?\d{1,5} ?[A-Za-z]?"
NUMBER = re.compile(
    rf"^(?:{DATE}|Rm [24], ?\d+[a-zA-Z]?|Sp(?: [23])?, ?\d+[a-zA-Z]?|\d{{1,5}}/[a-z]{{1,2}}[A-Z]?"  # 1881-02-04, 0210 | Rm 2, 033 | 1562/c
    r"|\d{1,2}N-T ?\d+(?:,\d+)?[a-zA-Z]?"  # 3N-T0900,018
    r"|(?:Ist |NMI |MRAH |AO |OIM )?[A-ZŠṢṬ][A-Za-zŠšṢṣṬṭḪḫ-]{0,8}\.?(?: [A-Z]{1,3})? ?\d+(?:[./,-] ?[A-Za-z]?\d+){0,3}(?:bis|,? ?[a-zA-Z]\d?)?"  # K 06765, Bo 1983/627, W 15833,08
    r"|TM\.\d+\.G\.\d+[a-z]?(?:[+]?)|[A-Z]{1,3}\d+-\d+[a-z]?)$"
)
OPEN = re.compile(r"^(?:|frags?\.?|fragments?|BM —|IM —|[A-Z][A-Za-z]* ?—?|unn\w*\.?(?: fragments?)?(?: ?\(x? ?\d+\))?|—|\.\.\.|…)$")
BARE = re.compile(r"^\d{3,7}[a-z]?$")


def cdli_chain(v, cut):
    """(chain, reasons why something was left out). An unreadable part throws the whole field out; a piece without a number only itself."""
    chain, why, prefix, joiner = [], [], "", ""
    v = re.sub(r"\(\+ ?\?\)", "(+) (?)", v.replace("( +", "(+").replace("+ )", "+)"))
    parts = re.split(r"(\(\+\)|\+)", v)
    if cut:
        why.append("cut off in the catalogue")
        parts = parts[:-2]
    for x in parts:
        if x in ("+", "(+)"):
            joiner = "(+)" if "(+)" in (x, joiner) and joiner != "" else x
            continue
        doubt = "?" in x
        x = re.sub(r"\s+", " ", re.sub(r"\(\?\)|\?", " ", x)).strip()
        x = re.sub(r"^\(([A-Z]+)\) ", r"\1 ", x)  # (SMN) 4030
        if BARE.match(x) and prefix:
            x = f"{prefix} {x}"
        if OPEN.match(x):
            why.append("a piece without a number")
            joiner = ""
            continue
        if not NUMBER.match(x):
            return [], [f"cannot read this part: {x[:40]}"]
        m = re.match(r"^([A-Z][A-Za-z]*) \d+[a-z]?$", x)
        prefix = m[1] if m else ""
        chain.append((K.show(x), joiner, doubt))
        joiner = ""
    return chain, why


def cdli():
    csv.field_size_limit(10**9)
    out, bad = [], []
    with open(DATA / "cdli" / "cdli_cat.csv", encoding="utf8", errors="replace", newline="") as h:
        R = [(r["id_text"], {f: (r[f] or "").strip() for f in ("museum_no", "accession_no", "excavation_no")}) for r in csv.DictReader(h)]
    longest = {f: max(len(r[f]) for _, r in R) for f in R[0][1]}
    full = {f: n for f, n in longest.items() if sum(len(r[f]) >= n - 1 for _, r in R) > 1}  # the catalogue cuts long fields
    for p, r in R:
        p = "P" + p.zfill(6)
        url = f"https://cdli.earth/{p}"
        for f, v in r.items():
            if "+" not in v:
                continue
            if "&" in v:  # tablet & envelope, mixed with a join
                chain, why = [], ["mixes + and &"]
            else:
                chain, why = cdli_chain(v, f in full and len(v) >= full[f] - 1)
            L = links(chain)
            out += [(a, b, rel, "cdli", f"{p} {f}", url) for a, b, rel in L]
            bad += [(f"{p} {f}", v, w, url) for w in dict.fromkeys(why)]
            if not L and not why:
                bad.append((f"{p} {f}", v, "fewer than two different numbers", url))
    return out, bad, dict(records=len(R), cut=full)


# ---------- TLHdig: the header of each file lists the pieces of one tablet

NAME = re.compile(
    r"^(?:[A-ZÄÖÜŠ][A-Za-zÄÖÜäöüßŠš.]*(?: [A-Za-z.]+){0,2} ?[\dIVX]+(?:[./_, -]{1,2}\d+)*(?:[./,]? ?[a-zA-Z]{1,2}\d?)?(?:[+-][a-zA-Z])?|\d+/[a-z]{1,2} ?[A-Za-z]?)$"
)
ZENODO = "https://zenodo.org/records/24373727"


def tlh_chain(h, both=False):
    raw = h
    h = re.sub(r"<note\b[^>]*/?>|</note>|<AO:CTH-Nr>.*?</AO:CTH-Nr>", " ", h, flags=re.S)
    pub = "".join(re.findall(r"<AO:Te?xt?Publ\b[^>]*>(.*?)</AO:Te?xt?Publ>", h, re.S))
    if "+" in pub and not both:  # a second list under inventory numbers repeats the first
        h = re.sub(r"<AO:InvNr\b[^>]*>[^<]*\+[^<]*</AO:InvNr>", " ", h)
    h = re.sub(r"<AO:InDirectJoin\s*/>", " (+) ", h)
    h = re.sub(r"<AO:DirectJoin\s*/>", " + ", h)
    h = re.sub(r"<AO:InvNr\b[^>]*>", " \x01", h)
    h = re.sub(r"<AO:\w+[^>]*>", " \x02", h)
    h = html.unescape(re.sub(r"<[^>]*>", "", h))
    h = re.sub(r"\{[^{}]*\}", " \x03 ", h)
    h = re.sub(r"\(\s*\+\s*[\x01-\x03\s]*(\??)\s*\)", r" (+)\1 ", h)
    chain, joiner = [], ""
    for x in re.split(r"(\(\+\)|\+)", h):
        if x in ("+", "(+)"):
            joiner = "(+)" if "(+)" in (x, joiner) and joiner else x
            continue
        doubt = "?" in x
        names = [
            (m[0] if m[0] in "\x01\x02" else "", re.sub(r"[\s\x01-\x03?]+", " ", m).strip()) for m in re.split(r"(?=[\x01\x02])", x) if m
        ]
        names = [(t, n) for t, n in names if n]
        if not names:
            continue
        if len(names) > 1 and any(t == "\x01" for t, _ in names[1:]):  # publication number, then the inventory number of the same piece
            names = names[:1] + [z for z in names[1:] if z[0] != "\x01"]
        if len(names) != 1:
            return [], f"two numbers without a sign between them: {' | '.join(n for _, n in names)[:60]}"
        n = names[0][1].replace("_", "/")  # some headers use the spelling of the file names, Or. 90_1600
        if not NAME.match(n):
            return [], f"cannot read this part: {n[:40]}"
        chain.append((K.show(n), joiner, doubt))
        joiner = ""
    if joiner and not both:  # "A +" and nothing after it: the second list went on where the first stopped
        return tlh_chain(raw, True)
    return chain, "a sign with no number after it" if joiner else "" if len(chain) > 1 else "fewer than two numbers"


def tlhdig():
    out, bad, n = [], [], 0
    z = zipfile.ZipFile(next((DATA / "tlhdig").glob("TLHbasis*.zip")))
    for f in z.namelist():
        if not f.endswith(".xml") or "__MACOSX" in f:
            continue
        n += 1
        doc = "/".join(f.split("/")[-2:])
        found = False
        for h in dict.fromkeys(re.findall(r"<AO:Manuscripts>(.*?)</AO:Manuscripts>", z.read(f).decode("utf8", "replace"), re.S)):
            text = re.sub(r"<note\b[^>]*>", " ", h)
            if "+" not in text and "irectJoin" not in text:
                continue
            found = True
            chain, why = tlh_chain(h)
            out += [(a, b, r, "tlhdig", doc, ZENODO) for a, b, r in links(chain)]
            if why:
                bad.append(
                    (
                        doc,
                        re.sub(
                            r"\s+",
                            " ",
                            re.sub(r"<AO:InDirectJoin\s*/>", "(+)", re.sub(r"<AO:DirectJoin\s*/>", "+", text)).replace("><", "> <"),
                        ),
                        why,
                        ZENODO,
                    )
                )
        if not found and doc.endswith("+.xml"):
            bad.append((doc, doc.split("/")[-1][:-4], "the file name has a +, the header names no second piece", ZENODO))
    bad = [(d, re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>|\{[^}]*\}", " ", t))).strip(), w, u) for d, t, w, u in bad]
    return out, bad, dict(records=n)


# ---------- eBL snapshot: what scholars wrote in the remarks. Only numbers are taken over, never the text

WHERE = {"notes": "notes", "intro": "introduction", "descr": "description", "publ": "publication", "atfnote": "note in the text"}

STRUCK = re.compile(r"crossed out|struck|delet|no longer|formerly|previously|erroneous|retract", re.I)


def ebl():
    from claims import claims, ids_in
    from common import load

    F = load()
    low = {i.lower(): i for i in F}
    out, bad, by = [], [], defaultdict(list)
    for c in claims(F):
        if c["kind"] == "join":
            by[c["owner"], c["source"].split(":")[0], c["line"]].append(c)
    for (own, where, text), C in by.items():
        pairs = [(c["a"], c["b"]) for c in C]
        url = f"https://www.ebl.lmu.de/library/{own}"
        full, after = {}, {}
        for _, end, i, _ in ids_in(text, low):
            m = re.match(r"\.([A-Z])(?![A-Za-z0-9])", text[end:])  # K.3061.A is not in the snapshot; it must not turn into K.3061
            full.setdefault(i, set()).add(i + "." + m[1] if m else i)
            after.setdefault(i, re.split(r"[;,\[\n]", text[end:])[0])
        full = {i: min(v) for i, v in full.items() if len(v) == 1}
        for n, c in enumerate(C):
            a, b = c["a"], c["b"]
            # A + B + C gives A-B, B-C and A-C: the last one follows from the others and is dropped
            if any((a, m) in pairs[:n] and (m, b) in pairs for m in {y for x, y in pairs if x == a} - {b}):
                continue
            verb = c["source"].endswith(":verb") and c["type"] == "gap" and not re.search(r"indirect|non-contig|non-physical", text, re.I)
            either = re.search(r"direct(?:ly)?\s*(?:/|or)\s*(?:\(?in\)?)direct", text, re.I)
            doubt = c["doubt"] or not c["source"].endswith(":chain") and "?" in after.get(b, "")
            a, b = K.show(full.get(a, a)), K.show(full.get(b, b))
            if STRUCK.search(text):  # numbers only: the remark itself stays with its authors
                bad.append((f"{own} {WHERE[where]}", f"{a} + {b}", "the remark was changed or struck out, a person has to read it", url))
                continue
            rel = (
                "rejected"
                if c["neg"]
                else "suggested"
                if doubt
                else UNSPEC
                if verb or either
                else {"contact": "join", "gap": GAP}.get(c["type"], UNSPEC)
            )
            out.append((a, b, rel, "ebl-2023", f"{own} {WHERE[where]}", url))
    return out, bad, dict(records=len(F), pieces=sorted(F, key=order))


def write(folder, name, head, R):
    """One or several files, each below MAX bytes and each with a heading."""
    folder.mkdir(parents=True, exist_ok=True)
    for f in folder.glob(f"{name}*.csv"):
        f.unlink()
    parts, size = [[]], 0
    for r in R:
        b = io.StringIO()
        csv.writer(b, lineterminator="\n").writerow(r)
        n = len(b.getvalue().encode())
        if size + n > MAX:
            parts.append([])
            size = 0
        parts[-1].append(b.getvalue())
        size += n
    for k, p in enumerate(parts, 1):
        (folder / (f"{name}.csv" if len(parts) == 1 else f"{name}-{k:02d}.csv")).write_text(
            ",".join(head) + "\n" + "".join(p), encoding="utf8"
        )


if __name__ == "__main__":
    day = sys.argv[2] if sys.argv[1:2] == ["--date"] else time.strftime("%Y-%m-%d")
    for src, fn in (("tlhdig", tlhdig), ("cdli", cdli), ("ebl-2023", ebl)):
        out, bad, info = fn()
        R = []
        for a, b, rel, s, i, u in dict.fromkeys(out):
            if order(b) < order(a):
                a, b = b, a
            R.append((a, b, rel, s, i, u, "", "", day))
        R = sorted(set(R), key=lambda r: (order(r[0]), order(r[1]), r[4], r[2]))
        write(K.REG / src, "links", K.COLUMNS, R)
        write(K.REG / src, "unresolved", ["source_id", "as_written", "reason", "url"], sorted(set(bad)))
        if src == "ebl-2023":
            (K.REG / src / "pieces.txt").write_text(
                "# All pieces in the eBL snapshot of 2023, one per line. CC BY-NC-SA 4.0\n" + "\n".join(info.pop("pieces")) + "\n",
                encoding="utf8",
            )
        why = Counter(re.sub(r": .*", "", w) for _, _, w, _ in bad)
        print(
            src,
            info,
            "| links",
            len(R),
            dict(Counter(r[2] for r in R)),
            "| pieces",
            len({K.key(x) for r in R for x in r[:2]}),
            "| records",
            len({r[4].split(" ")[0] if src == "cdli" else r[4] for r in R}),
            "| unresolved",
            len(set(bad)),
            dict(why),
        )
