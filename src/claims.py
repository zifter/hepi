"""Join, rejected-join and copy statements in the records: notes, introduction, description, publication, #note and // lines.

claims() -> list of dict(kind join|copy, a, b, type, doubt, neg, source, line). Used ONLY to build labels, never as features."""

import re

CANON = {
    "k": "K",
    "sm": "Sm",
    "dt": "DT",
    "rm": "Rm",
    "bm": "BM",
    "rm-ii": "Rm-II",
    "rm.ii": "Rm-II",
    "rm ii": "Rm-II",
    "si": "Si",
    "th": "Th",
    "im": "IM",
    "nd": "ND",
    "vat": "VAT",
    "cbs": "CBS",
    "ybc": "YBC",
    "nbc": "NBC",
    "ni": "Ni",
    "um": "UM",
    "hs": "HS",
    "mma": "MMA",
    "u": "U",
}
RX = re.compile(
    r"""(?P<rm2>\bRm\.?\s?(?:2|II)[.,]\s?(?P<r2>\d+))
 |(?P<acc>\b(?P<y>1[89]\d\d),(?P<md>\d{4})\.\s?(?P<n>\d+))
 |(?P<old>\b(?:Bu\.?\s?|Th\.?\s?)?(?P<oy>(?:1[89])?\d\d)-(?P<om>\d{1,2})-(?P<od>\d{1,2})\s?[,.]\s?(?P<on>\d+))
 |(?P<std>(?<![A-Za-z@{])(?P<p>Rm-II|K|Sm|DT|Rm|BM|Si|Th|IM|ND|VAT|CBS|YBC|NBC|Ni|N|UM|HS)(?:\.\s?|\s)0*(?P<m>\d+)(?P<suf>\.[A-Za-z0-9]{1,2}(?![A-Za-z0-9])|[a-dA-D](?![A-Za-z0-9]))?)""",
    re.X,
)
BARE = re.compile(r"\s*0*(\d{2,6})(?![\d,'′.-]|\s*[:'′])")


def ids_in(s, low):
    """[(start, end, number, is it in the snapshot)]"""
    out = []
    for m in RX.finditer(s):
        if m["rm2"]:
            c = "Rm-II." + m["r2"]
        elif m["acc"]:
            c = f"{m['y']},{m['md']}.{int(m['n'])}"
        elif m["old"]:
            c = f"{m['oy'] if len(m['oy']) == 4 else '18' + m['oy']},{int(m['om']):02d}{int(m['od']):02d}.{int(m['on'])}"
        else:
            c = f"{m['p']}.{int(m['m'])}"
            e = m.end()
            if m["suf"] and m["suf"][0] != ".":  # a trailing letter marks a separate piece: K.1a is K.1.A
                x = c + "." + m["suf"].upper()
                out.append((m.start(), e, low.get(x.lower(), x), x.lower() in low))
                continue
            if m["suf"]:
                if (c + m["suf"]).lower() in low:
                    out.append((m.start(), e, low[(c + m["suf"]).lower()], True))
                    continue
                e = m.start("suf")
            out.append((m.start(), e, low.get(c.lower(), c), c.lower() in low))
            continue
        out.append((m.start(), m.end(), low.get(c.lower(), c), c.lower() in low))
    return out


PAREN = re.compile(r"\((?!\+|\?|\s*\+)[^()]*\)|\[[^\]]*\]|\{[^}]*\}")
CONN = re.compile(r"^[\s!?().…]*\+[\s+/!?().…]*$")
HEDGE = re.compile(
    r"does not match|\bposs\b|perhaps|maybe|\bmay\b|might|could|possib|prob\b|prob\.|probabl|likely|eventual|appears|seems|apparent|\bcheck\b|\bor\b",
    re.I,
)
NEG = re.compile(r"\bnot\b|\bno\b|n't|unlikely|cannot|\bnicht\b|\bkein|against|disproved|wrong|lapsus|\bneither\b", re.I)
JOINV = re.compile(
    r"\bjoin(?:s|ed|ing)?\b(?:\s+(?:to|with|directly|indirectly|the|fragment|by))*|\bsame\s+tablet\s+(?:as|with)?|\bbelongs?\s+to\s+(?:the\s+)?(?:same\s+tablet\s+(?:as|of)\s+)?|\bpart\s+of\b",
    re.I,
)
IND = re.compile(r"indirect|non-contig|non-physical|same\s+tablet|belongs?\s+to|part\s+of", re.I)
COPY = re.compile(r"\bdupl?\b\.?|\bduplicat\w*|//", re.I)
WEAK = re.compile(r"\bcf\b|\bsee\b|compare|similar|parallel|\bvgl\b", re.I)


def conn_type(c):
    return "unknown" if "/(+" in c else "gap" if "(+" in c else "contact"


# Known gap, kept because the labels are frozen: a clause ends at ". ", so "dupl. K.1" (dot and space) is not read as a copy statement.
def clause_of(s, a, b):
    l = max(s.rfind(x, 0, a) for x in (";", "\n", ". "))
    r = [x for x in (s.find(";", b), s.find("\n", b), s.find(". ", b)) if x >= 0]
    return s[l + 1 : a], s[b : min(r) if r else len(s)]


def parse_line(line, me, low, src):
    out = []
    T = ids_in(line, low)
    toks = []
    for k, t in enumerate(T):
        toks.append(t)
        e = t[1]
        nx = T[k + 1][0] if k + 1 < len(T) else len(line)  # a number without its prefix: K.1 + 2
        while True:
            m = re.match(r"(?:\+|\s|\(\+\)|\([^()+]*\)|\?)*\+\)?\s*", line[e:nx])
            b = m and BARE.match(line, e + m.end())
            if not b or b.end() > nx or "." not in t[2]:
                break
            c = t[2].split(".")[0] + "." + b[1]
            toks.append((b.start(1), b.end(), low.get(c.lower(), c), c.lower() in low))
            e = b.end()
    chains = []
    for t in toks:  # chains A + B (+) C
        if chains:
            c = PAREN.sub(" ", line[chains[-1][-1][0][1] : t[0]])
            if CONN.match(c) and "//" not in c:
                chains[-1].append((t, c))
                continue
        chains.append([(t, "")])

    def add(kind, a, b, typ, d, n, s=src):  # owner: whose record holds this remark
        if a != b:
            out.append(dict(kind=kind, owner=me, a=a, b=b, type=typ, doubt=bool(d), neg=bool(n), source=s, line=line))

    prev_role = None
    prev_end = 0
    for ch in chains:
        st, en = ch[0][0][0], ch[-1][0][1]
        L, Rr = clause_of(line, st, en)
        tail = PAREN.sub(" ", line[en : en + 25])
        qs = []
        for k, (t, c) in enumerate(ch):
            nxt = ch[k + 1][1] if k + 1 < len(ch) else tail
            qs.append(bool(re.match(r"\s*\+?\s*!?\s*\(?\?", nxt)) or "?" in c)
        head = None
        Lp = PAREN.sub(" ", L)
        lead = re.search(r"(\(\s*\+\s*\??\)|\+)[\s/(+)?]*$", Lp)
        between = line[prev_end:st]
        lead = None if lead and "//" in lead[0] else lead
        near = re.split(r"[,:]", Lp)[-1]
        near = near if re.search(r"[A-Za-z]{3}", near) else Lp
        near = re.sub(r"\bnot\s+(?:yet\s+)?(?:incl|coll|transl|in\b|edited|copied|here)\w*", "", near, flags=re.I)
        tneg = (
            bool(re.search(r"\b(?:wrong|incorrect)", Rr[:25]))
            or bool(re.search(r"(?:–|-|->)\s*no\W*$", Rr))
            or bool(
                re.match(
                    r"\s*\+?\s*(?:->|→|:|\?|–|-)?\s*(?:no\b(?!\s*\d)|not\b(?!\s+(?:yet|incl|coll|transl|in\b|here|edited))|does not)",
                    tail,
                    re.I,
                )
            )
        )
        neg = bool(NEG.search(near)) or tneg
        whole = bool(re.search(r"\?\W*$", Lp))
        photo = bool(re.search(r"photo|picture|image|folio|copy|\bif\b", L, re.I))
        hed = bool(
            HEDGE.search(Lp)
            or HEDGE.search(PAREN.sub(" ", Rr)[:30])
            or lead
            and "?" in lead[0]
            or re.search(r"true\s*\?|\)\s*\?|^\W*\?", Rr[:40])
            or re.match(r"[\s+]*\?", PAREN.sub(" ", Rr))
        )
        cp = [m for m in COPY.finditer(Lp)]
        jv = [m for m in JOINV.finditer(Lp) if len(Lp) - m.end() <= 14]
        wk = bool(WEAK.search(Lp))
        role = None
        if cp and not lead:
            role = "copy"
        elif lead and not cp and not re.search(r"[A-Za-z]\s*$", Lp[: lead.start()].replace("joins", "")):
            role = "join"
            typ = conn_type(lead[0])
        elif lead and not cp:
            role = "join"
            typ = conn_type(lead[0])
            hed = True
        elif jv:
            role = "join"
            typ = "gap" if IND.search(Lp) or IND.search(Rr[:15]) else "contact"
            hed |= "?" in Lp[jv[-1].start() :]
        elif prev_role and re.fullmatch(r"\s*\+?\s*(?:,|and|&|und|,\s*and)\s*", PAREN.sub(" ", between)):
            role = prev_role[0]
            typ = prev_role[1]
            hed |= prev_role[2]
            neg |= prev_role[3]
        have_me = any(t[2] == me for t, _ in ch)
        other = (
            [t for t in toks if t[0] < st and t[0] >= st - len(L) and t[2] != me]
            if role == "join" and not (prev_role and role == prev_role[0])
            else []
        )
        direct = other and not re.search(r"[,;:]|//", PAREN.sub(" ", line[other[-1][1] : st]))
        if other and not direct:
            other = []
        if other:
            head = other[-1][2]  # K.1 joins K.2: the remark is not about the record's own fragment
        else:
            head = me
        seq_pos = [t[:2] for t, _ in ch]
        seq = [(t[2], c, q) for (t, c), q in zip(ch, qs)]
        for i in range(len(seq)):  # pairs inside a chain
            for j in range(i + 1, len(seq)):
                ty = [conn_type(c) for _, c, _ in seq[i + 1 : j + 1]]
                typ_ = "gap" if "gap" in ty else ty[0] if j == i + 1 else "unknown"
                add(
                    "join",
                    seq[i][0],
                    seq[j][0],
                    typ_,
                    any(q for _, _, q in seq[i : j + 1])
                    or (hed and (have_me or bool(lead)))
                    or whole
                    or (role == "copy" and "[" in line[seq_pos[i][1] : seq_pos[j][0]]),
                    tneg,
                    src + ":chain",
                )
        if role == "join" and not have_me:
            hed |= photo or whole
            for j, (x, c, q) in enumerate(seq):
                ty = [typ] + [conn_type(c) for _, c, _ in seq[1 : j + 1]]
                add(
                    "join",
                    head,
                    x,
                    "gap" if "gap" in ty else typ if j == 0 else "unknown",
                    hed or wk or any(q for *_, q in seq[: j + 1]),
                    neg,
                    src + (":plus" if lead else ":verb"),
                )
        if role == "copy" and not have_me and not other:
            kind = ("dup" if re.search(r"dup", cp[-1][0], re.I) else "par") if cp else typ
            if not (kind == "par" and re.search(r"//\s*(cf|compare|see)", Lp)):
                for x, c, q in seq:
                    add("copy", me, x, "", hed or wk or q, neg, src + ":" + kind)
        prev_role = (
            (role, typ if role == "join" else ("dup" if re.search(r"dup", cp[-1][0], re.I) else "par") if cp else typ, hed, neg)
            if role
            else None
        )
        prev_end = en
    return out


PARL = re.compile(r"^//\s*(cf\.\s*)?F\s+(.*)$")


def claims(F):
    low = {i.lower(): i for i in F}
    out = []
    for i, f in F.items():
        for src, txt in (
            ("notes", f["notes"]["text"]),
            ("intro", f["introduction"]["text"]),
            ("descr", f.get("description") or ""),
            ("publ", f.get("publication") or ""),
        ):
            txt = re.sub(r"@url\{[^}]*\}\{([^}]*)\}", r"\1", txt)
            txt = re.sub(r"@\w+\{[^}]*\}(?:\{[^}]*\})?", " ", txt)
            for l in txt.split("\n"):
                if l.strip():
                    out += parse_line(l, i, low, src)
        for l in f["atf"].split("\n"):
            if l.startswith("#note:"):
                out += [
                    c
                    for c in parse_line(re.sub(r"@\w+\{[^}]*\}(?:\{[^}]*\})?", " ", l[6:]), i, low, "atfnote")
                    if not c["source"].endswith(":verb")
                ]
            m = PARL.match(l)
            if m:
                t = ids_in(m[2], low)
                if t and t[0][2] != i:
                    out.append(
                        dict(
                            kind="copy",
                            owner=i,
                            a=i,
                            b=t[0][2],
                            type="",
                            doubt=bool(m[1]),
                            neg=False,
                            source="atf:F" + ("cf" if m[1] else ""),
                            line=l,
                        )
                    )
    return out
