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
ELEMENT = re.compile(r"<AO:(Te?xt?Publ|InvNr|CTH-Nr)\b([^<>]*)>(.*?)</AO:\1>|<AO:(InDirectJoin|DirectJoin)\s*/>|([^<]+)|<[^<>]*>", re.S)  # 'TextPubl' is a slip in the source
SPLIT_JOIN = re.compile(r"\((?:\s|<[^<>]*>)*\+(?:\s|<[^<>]*>)*(\??)(?:\s|<[^<>]*>)*\)")  # '(+ <AO:TxtPubl>) KBo 1.1': a tag cuts the joiner
PART = re.compile(r"(\{[^{}]*\})|(\(\s*\+\s*\??\s*\)\s*\??|\+\s*\??)|([^{}+]+?)(?=\{|\(\s*\+|\+|$)")
PUBLICATION = re.compile(r"(?:KBo|KUB|IBoT|ABoT|VBoT|HT|VSNF|FHL|FHG|CHDS|DAAM|DBH|HKM|UBT|HFAC) ?\d")
NUMBER = re.compile(r"(?:(?:KBo|KUB|IBoT|ABoT|VBoT|HT|VSNF|FHL|FHG|CHDS|DAAM|DBH|HKM|UBT|HFAC|Bo|BM|VAT|AnAr) ?\d[\w./]*|\d+/[a-z][A-Z]?\b)")
BESIDE = re.compile(rf"{NUMBER.pattern}(?: {NUMBER.pattern})+")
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


def stream(xml):
    """The header in reading order: [(kind, value, element)], kind = pub | inv (a number) | mark | join | doubt. Text outside the tags has element None."""
    o = []

    def text(s, kind, e):
        s = html.unescape(re.sub(r"<[^<>]*>", "", s)).split("#")[0]  # after '#' a remark of the editor
        s = re.sub(r"(?<!\{)(€\d+\})", r"{\1", s)  # 'KBo 1.1 €3}': the first bracket is missing
        for m in PART.finditer(s):
            if m[1]:
                n = members(m[1])
                if n and n[0]:
                    o.append(("mark", n[0], e))
            elif m[2]:
                o.append(("join", "(+)" if "(" in m[2] else "+", e))
                if "?" in m[2]:
                    o.append(("doubt", None, e))
            elif name(m[3]):
                o.append((kind, m[3], e))

    h = " ".join(re.findall(r"<AO:Manuscripts>(.*?)</AO:Manuscripts>", xml, re.S))
    h = SPLIT_JOIN.sub(lambda m: "(+)" + m[1] + "".join(re.findall(r"<[^<>]*>", m[0])), h)
    for e, m in enumerate(ELEMENT.finditer(h)):
        if m[1] and m[1] != "CTH-Nr":
            text(m[3], "inv" if m[1] == "InvNr" else "pub", e)
            n = re.search(r'nr="\s*\{?[€A]?(\d+)\}?\s*"', m[2])  # €1, A1, 1 or {€1}
            if n:
                o.append(("mark", int(n[1]), e))
        elif m[4]:
            o.append(("join", "(+)" if m[4] == "InDirectJoin" else "+", e))
        elif m[5]:
            text(m[5], "pub", None)
    # beside numbers, words without a figure are a remark of the editor, unless a mark follows ('Fragment {€2}'); alone they are a name ('Kelly A')
    figure = lambda x: x[0] in ("pub", "inv") and re.search(r"\d", x[1])
    after = [x[0] for x in o[1:]] + [""]
    return [x for x, a in zip(o, after) if x[0] not in ("pub", "inv") or figure(x) or a == "mark"] if any(map(figure, o)) else o


def header(xml):
    """[(name, mark or None, joiner before it: '' | '+' | '(+)', doubtful)] and [other numbers of the same pieces].

    A mark stands after its number ('KBo 1.1 {€1} +') or before it ('{€1} KBo 1.1 +'). It stands before if the element begins with a mark and ends with a number.
    A list of excavation numbers after the list of publications ('KUB 1.1 {€1} + KUB 1.2 {€2}', then 'Bo 1 {€1} + Bo 2 {€2}') names the same pieces again.
    One number may stand there with several marks: it was published as one and edited in parts."""
    S = stream(xml)
    first, last = {}, {}
    for k, _, e in S:
        if k in ("pub", "inv", "mark"):
            first.setdefault(e, k)
            last[e] = k
    P, again, joiner, doubt, cur, second, where = [], [], "", False, None, None, None
    to = P
    for k, v, e in S:
        ahead = e is not None and first.get(e) == "mark" and last[e] != "mark"
        if e != where:
            where, cur, second = e, None, None
        if k == "join":
            # 'A (+){€1} + B': two joiners in a row, the first one is the more careful
            joiner = "(+)" if "(+)" in (v, joiner) else "+"
        elif k == "doubt":
            doubt = True
        elif k == "mark":
            if ahead:
                cur = v
            elif to and to[-1][1] is None:
                to[-1][1] = v
        else:
            if k == "inv" and not joiner and any(x[4] == "pub" for x in P):
                second = e
            to = again if k == "inv" and second == e else P
            n, *more = beside(v)
            again += [[x, None, "", False, "inv"] for x in more]
            to.append([n, cur if ahead else None, joiner if to else "", doubt or "?" in v, k])
            joiner, doubt = "", False
    # a mark that only the second list has: a piece without a publication of its own
    used = {x[1] for x in P}
    P += [x for x in again if x[1] and x[1] not in used]
    again = [x for x in again if not x[1] or x[1] in used]
    marked = {x[0] for x in P if x[1]}
    seen, out = set(), []
    for n, m, j, q, _ in P:  # some files repeat the header, or name a piece once without its mark
        if (n, m) not in seen and (m or n not in marked):
            seen.add((n, m))
            out.append((n, m, j if out else "", q))
    return out, sorted({x[0] for x in again} - {x[0] for x in out})


def beside(s):
    """Numbers that stand side by side without '+': 'KUB 31.9 Bo 4003' is one piece, its publication and its excavation number."""
    n = name(s)
    if not BESIDE.fullmatch(n):
        return [n]
    first, *more = NUMBER.findall(n)
    return [first] + [x for x in more if not PUBLICATION.match(x)]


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
    names, also = header(xml)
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
    alias = also if len({n for n, *_ in names}) == 1 else []  # the numbers of one piece; with more pieces they only tie the tablet together
    merged = bool(re.search(r"<merged?\b", xml[: max(cut, 0) + 1]))
    return dict(file="/".join(p.parts[1:]), cth=m[1] if m else top, project=m[2] if m else "", names=names, alias=alias, also=also, merged=merged, lines=lines)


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
