"""TLHdig XML -> lines of single fragments, sign by sign.

A document is one tablet. Its header lists the fragments ("KUB 30.42 {€1} + KBo 31.8 {€2}"); every line starts with the fragment it is on
("{€1} Rs. III 5′"). A line on two fragments ("{€1+2} 7′/5′") carries NO mark of where one fragment ends and the other begins, so its text
belongs to nobody here: both fragments get an empty line in its place. Signs in [ ] get state 2 and are never used as evidence.

Everything about the Hittite tablets is computed in work/hittite. The other scripts of the joins track then run there unchanged:
importing this file first points them to that folder. HITTITE_COPY = a folder inside it, for the controls of hit_shuffle.py.
Usage: hit_read.py  ->  work/hittite/docs.pkl"""

import collections, html, os, pickle, re, sys, time, zipfile
from pathlib import Path
import common

OUTER, SOURCE = common.WORK, common.DATA
WORK = OUTER / "hittite" / os.environ.get("HITTITE_COPY", "")
(WORK / "results").mkdir(parents=True, exist_ok=True)
common.WORK = common.DATA = WORK
common.RESULTS = WORK / "results"

TOKEN = re.compile(r"<([^<>]*)>|([^<]+)")
TAG = re.compile(r"/?\s*([\w:]+)")
MARK = re.compile(r"\{([^{}]*)\}")
OPEN, CLOSE = "<\u3008\u2329\u27e8", ">\u3009\u232a\u27e9"  # < > added by the editor, << >> superfluous on the clay: neither is evidence
WORDTAG = {"d", "sGr", "aGr", "num", "c", "ann"}


def is_cuneiform(ch):
    return 0x12000 <= ord(ch) <= 0x1254F


def members(label):
    """Fragments named by a line label or a header mark: '{€1+2} 7′/5′' -> [1, 2]; '{€+}' -> [0] (unreadable mark)."""
    out = []
    for m in MARK.findall(label):
        if "€" in m or re.match(r"\s*A\d", m):
            n = re.findall(r"\d+", m)
            out += [int(x) for x in n] if n and not re.search(r"\+\s*$|^\W*\+", m) else [0]
    return sorted(set(out))


def header(xml):
    """[(name, mark or None, joiner before it: '' | '+' | '(+)', doubtful)]"""
    h = " ".join(re.findall(r"<AO:Manuscripts>(.*?)</AO:Manuscripts>", xml, re.S))
    h = re.sub(r'<AO:\w+ nr="€(\d+)">([^<]*)', r" \2 {€\1} ", h)
    h = re.sub(r"<AO:InDirectJoin\s*/>", " (+) ", h)
    h = re.sub(r"<AO:DirectJoin\s*/>", " + ", h)
    alias = re.findall(r"<AO:InvNr>([^<{+]*)</AO:InvNr>", h)
    single = len(re.findall(r"<AO:TxtPubl", h)) == 1
    h = re.sub(r"<AO:CTH-Nr>.*?</AO:CTH-Nr>", " ", h)
    if single and "€" not in h and "+" not in re.sub(r"<AO:InvNr>.*?</AO:InvNr>", "", h):  # publication number + excavation number of ONE fragment
        t = re.sub(r"<AO:InvNr>.*?</AO:InvNr>|<[^>]*>", " ", h)
        return [(name(t), None, "", False)], [name(a) for a in alias if a.strip()]
    h = html.unescape(re.sub(r"<[^>]*>", " ", h))
    h = re.sub(r"\(\s*\+\s*(\??)\s*\)", r" (+)\1 ", h)
    out, join, doubt = [], "", False
    for p in re.split(r"(\(\+\)\??|\+\s*\??|\{[^{}]*\})", h):
        p = p.strip()
        if not p:
            continue
        if p[0] == "{":
            m = members(p)
            if m and out:
                out[-1][1] = m[0]
        elif "+" in p:
            # 'A (+){€1} + B': two joiners in a row, the first one is the more careful
            join = "(+)" if "(" in p or join == "(+)" else "+"
            doubt = doubt or "?" in p
        elif name(p):
            out.append([name(p), None, join if out else "", doubt or "?" in p])
            join, doubt = "", False
    seen, uniq = set(), []
    for x in out:  # some files repeat the header
        if x[0] not in seen:
            seen.add(x[0])
            uniq.append(tuple(x))
    return uniq, []


def name(s):
    return re.sub(r"\s+", " ", re.sub(r"[()?¬]|\{.*?\}", " ", s)).strip(" .,;/")


def line_tokens(body):
    """[[reading, None, state, word, '']]; states: 0 intact, 1 damaged (⸢ ⸣ or a bracket inside the sign), 2 lost [ ], 3 added or erased."""
    first = re.search(r"<del_(in|fin)\s*/>", body)
    lost = bool(first and first[1] == "fin")  # the bracket was opened on the line above
    first = re.search(r"<laes_(in|fin)\s*/>", body)
    hurt = bool(first and first[1] == "fin")
    odd = 0
    toks, cur, word = [], [], 0

    def flush():
        nonlocal cur
        s = "".join(c for c, *_ in cur)
        if s:
            st = 3 if any(o for *_, o in cur) else 2 if all(l for _, l, _, _ in cur) else 1 if any(l or d for _, l, d, _ in cur) else 0
            toks.append([s, None, st, word, ""])
        cur = []

    def gap():
        flush()
        if not (toks and toks[-1][0] == "..."):
            toks.append(["...", (), 2, word, ""])

    for tag, txt in TOKEN.findall(body):
        if tag:
            m = TAG.match(tag)
            t = m[1] if m else ""
            if t == "del_in":
                lost = True
            elif t == "del_fin":
                lost = False
            elif t == "laes_in":
                hurt = True
            elif t == "laes_fin":
                hurt = False
            elif t in ("ras_in", "add_in"):
                odd += 1
            elif t in ("ras_fin", "add_fin"):
                odd = max(0, odd - 1)
            elif t == "w":
                flush()
                word += not tag.startswith("/")
            elif t in WORDTAG:
                flush()
            elif t == "space":
                gap() if lost else flush()
            elif t == "gap":
                gap()
            continue
        for ch in html.unescape(txt):
            if ch == "…":
                gap()
            elif ch in OPEN:
                flush()
                odd += 1
            elif ch in CLOSE:
                flush()
                odd = max(0, odd - 1)
            elif ch in "-. \t\r\n:=\u02fd\u2423":
                flush()
            elif not (ch.isalnum() or ch in "×+/@₊ₓ") or is_cuneiform(ch):
                continue
            else:
                cur.append((ch, lost, hurt, odd > 0))
    flush()
    return toks


def document(path, xml):
    names, alias = header(xml)
    cut = xml.rfind("</AO:Manuscripts>")
    lines = []
    for l in re.split(r"(?=<lb\b)", xml[max(cut, 0) :])[1:]:
        head, _, body = l.partition(">")
        lab = html.unescape((re.search(r'lnr="([^"]*)"', head) or ["", ""])[1])
        cu = (re.search(r'\bcu="([^"]*)"', head) or ["", ""])[1]
        body = body.split("</text>")[0]
        rest = MARK.sub(" ", lab)
        lines.append(
            dict(
                on=members(lab),
                twice="/" in rest,  # '{€1} Vs. 11′/17′/7′': one mark but several line numbers, so signs of another fragment may be inside
                lab=re.sub(r"\s+", " ", lab).strip(),
                side=re.sub(r"\s+", " ", re.sub(r"\d+[a-z]?[′″‴'’]*(?:/.*)?$", "", rest.strip())).strip(),
                toks=line_tokens(body),
                rule=2 if "<parsep_dbl" in body else 1 if "<parsep" in body else 0,
                cu=[c for c in cu if is_cuneiform(c)],
            )
        )
    p = Path(path)
    top = p.parts[1]
    m = re.match(r"CTH ([\d.]+)_XML_(\w+)", top)
    merged = bool(re.search(r"<merged?\b", xml[: max(cut, 0) + 1]))
    return dict(file="/".join(p.parts[1:]), cth=m[1] if m else top, project=m[2] if m else "", names=names, alias=alias, merged=merged, lines=lines)


def archive():
    z = zipfile.ZipFile(next(iter(sorted((SOURCE / "tlhdig").glob("TLHbasis*.zip")))))
    for n in sorted(z.namelist()):
        if n.endswith(".xml") and "__MACOSX" not in n:
            yield n, z.read(n).decode("utf8", "replace")


if __name__ == "__main__":
    t = time.time()
    D = [document(n, x) for n, x in archive()]
    pickle.dump(D, open(WORK / "docs.pkl", "wb"), 4)
    C = collections.Counter()
    for d in D:
        marks = {k for l in d["lines"] for k in l["on"]}
        C["documents"] += 1
        C["lines"] += len(d["lines"])
        C["lines on two or more fragments"] += sum(len(l["on"]) > 1 for l in d["lines"])
        C["unreadable mark"] += sum(0 in l["on"] for l in d["lines"])
        C["documents with two or more marks"] += len(marks) > 1
        C["several names, no marks in lines"] += len(d["names"]) > 1 and len(marks) < 2
        C["marks without a name"] += len(marks) > 1 and bool(marks - {0} - {n[1] for n in d["names"]})
        C["unmarked lines in a marked document"] += sum(not l["on"] for l in d["lines"]) if len(marks) > 1 else 0
    print(dict(C), round(time.time() - t), "s")
