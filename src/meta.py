"""Features that need no line alignment: catalogue data, museum numbers, tablet format, scribal habits.

Larger = more join-like. NaN = cannot be computed."""

import collections, re
import numpy as np
from scipy.special import gammaln
from scipy.optimize import minimize_scalar


class Meta:
    def __init__(s, F, P):
        s.F, s.P = F, P
        s.ids = sorted(F)
        s.ix = {i: k for k, i in enumerate(s.ids)}
        n = len(s.ids)
        f = [F[i] for i in s.ids]
        nan = np.nan
        s.w = np.array([x["width"].get("value") or nan for x in f], float)
        s.h = np.array([x["length"].get("value") or nan for x in f], float)
        s.t = np.array([x["thickness"].get("value") or nan for x in f], float)
        # lines: longest side/column in the ATF, and separately from the catalogue description
        s.nl = np.full(n, nan)
        s.nd = np.full(n, nan)
        s.wide = np.full(n, nan)
        s.kept = np.zeros(n)
        s.full = np.full(n, nan)
        for k, i in enumerate(s.ids):
            bl = collections.Counter()
            ws = []
            fu = []
            for x in P[i]:
                if "toks" not in x:
                    continue
                bl[x["surf"], x["col"]] += 1
                kp = sum(max(1, len(t[1] or ())) for t in x["toks"] if t[2] < 2 and t[0] != "...")
                ws.append(kp)
                s.kept[k] += kp
                if x["toks"] and all(t[0] != "..." for t in x["toks"]):
                    fu.append(sum(len(t[1] or ()) for t in x["toks"]))
            if bl:
                s.nl[k] = max(bl.values())
                s.wide[k] = np.quantile(ws, 0.8)
            if len(fu) >= 3:
                s.full[k] = np.median(fu)
            d = F[i]["description"]
            m = re.search(r"(\d+)(?: \+ (\d+))?(?: \+ (\d+))? lines?", d)
            if m:
                s.nd[k] = max(int(v) for v in m.groups() if v)
        g = s.nl >= 3
        s.pitch = np.where(g, 10 * s.h / np.where(g, s.nl, 1), nan)
        g = s.nd >= 3
        s.pitchd = np.where(g, 10 * s.h / np.where(g, s.nd, 1), nan)
        s.dens = np.where(s.wide >= 3, 10 * s.w / s.wide, nan)  # mm per sign
        # museum numbers and acquisition lots
        num = lambda x: int(x) if x.isdigit() else -1
        s.pre = np.array([x["museumNumber"]["prefix"] for x in f])
        s.num = np.array([num(x["museumNumber"]["number"]) for x in f], float)
        lot = lambda x: (
            re.match(r"[^.]+", x["accession"])[0] if x["museumNumber"]["prefix"] == "BM" and x["accession"] else x["museumNumber"]["prefix"]
        )
        s.lot = np.array([lot(x) for x in f])
        s.lotnum = np.array(
            [
                num(x["accession"].split(".")[-1])
                if x["museumNumber"]["prefix"] == "BM" and x["accession"]
                else num(x["museumNumber"]["number"])
                for x in f
            ],
            float,
        )
        s.cdli = np.array([num(x["externalNumbers"].get("cdliNumber", "")[1:]) for x in f], float)
        s.per = np.array([x["script"]["period"] for x in f])
        s.col = np.array([x["collection"] for x in f])
        # description: position on the tablet, script, genre words (final model does not use these columns)
        s.pos = [s.position(x["description"]) for x in f]
        lb = lambda d: 1.0 if re.search(r"Late Babylonian|Neo-Babylonian", d) else 0.0 if "Neo-Assyrian" in d else nan
        s.lb = np.array([lb(x["description"]) for x in f])
        s.gen = [s.genre(x["description"]) for x in f]
        df = collections.Counter(g for x in s.gen for g in x)
        s.gidf = {g: np.log(n / c) for g, c in df.items()}
        s.habits()

    def position(s, d):
        d = d.lower()
        o = set()
        if re.search(r"left[- ](half|side|hand|edge)|(top|bottom|upper|lower) left", d):
            o.add("L")
        if re.search(r"right[- ](half|side|hand|edge)|(top|bottom|upper|lower) right", d):
            o.add("R")
        if re.search(r"upper (portion|half|part|edge|left|right)|top (edge|left|right)", d):
            o.add("T")
        if re.search(r"lower (portion|half|part|edge|left|right)|bottom (edge|left|right)|bottom edge", d):
            o.add("B")
        if re.search(r"middle", d):
            o.add("M")
        return o

    WORDS = (
        "omen",
        "forecast",
        "astrolog",
        "astronom",
        "liver",
        "medical|prescription|sick",
        "incantation|magic",
        "ritual|ceremon|rites",
        "prayer|hymn|litany|religious",
        "bilingual|interlinear|sumerian",
        "letter|report",
        "historical|annals",
        "lexical|list|explanatory|syllabar",
        "mytholog|epic|legend",
        "contract|legal|administrative|economic",
        "birth|izbu",
        "house|city|animal|snake|dream",
        "colophon",
    )

    def genre(s, d):
        d = d.lower()
        return {k for k, w in enumerate(s.WORDS) if re.search(w, d)}

    def habits(s):
        """Counts of scribal habits: choice between homophones, plural marker, start of an omen line, logograms, rulings, language."""
        base = lambda r: re.sub(r"[₀-₉0-9ₓ@].*$", "", r)
        C = collections.defaultdict(collections.Counter)
        for k, i in enumerate(s.ids):
            for x in s.P[i]:
                for r, sg, st, *_ in x.get("toks", ()):
                    if st < 2 and sg and len(sg) == 1 and sg[0] != "X" and r[:1].islower() and "/" not in sg[0]:
                        C[base(r)][sg[0]] += 1
        V = {}
        for b, c in C.items():
            t = sum(c.values())
            al = [g for g, n in c.items() if n >= max(30, 0.02 * t)]
            if t >= 300 and len(al) >= 2 and c[al[0]] / t < 0.99 and sorted(c.values())[-1] / t < 0.97:
                V[b] = {g: q for q, g in enumerate(sorted(al))}
        s.vars = V
        s.cnt = {}

        def add(v, k, a, m):
            s.cnt.setdefault(v, np.zeros((len(s.ids), m), "f4"))[k, a] += 1

        for k, i in enumerate(s.ids):
            for x in s.P[i]:
                if "toks" not in x:
                    continue
                T = [t for t in x["toks"] if t[2] < 2 and t[0] != "..." and t[1]]
                for r, sg, *_ in T:
                    b = base(r)
                    if len(sg) == 1 and r[:1].islower() and b in V and sg[0] in V[b]:
                        add("o:" + b, k, V[b][sg[0]], len(V[b]))
                    if r in ("MEŠ", "ME") and sg[0] != "X":
                        add("w:MEŠ/ME", k, int(r == "ME"), 2)
                    if re.match(r"KAM", r):
                        add("w:KAM", k, {"KAM": 0, "KAM₂": 1}.get(r, 2), 3)
                    if r not in ("x", "X"):
                        add("f:logograms", k, int(r[:1].isupper()), 2)
                if T and not x["lb"] and x["toks"][0][2] < 2:
                    r = T[0][0]
                    add("s:start", k, {"DIŠ": 0, "BE": 1, "šum": 2, "šum₄": 2, "AŠ": 3, "ina": 3, "MUL": 4}.get(r, 5), 6)
                add("f:ruling", k, int(x["rule"] > 0), 2)
                lg = next((t[4] for t in T if t[4]), "")
                add("f:language", k, {"sux": 1, "es": 2, "sb": 0, "akk": 0, "": 0}.get(lg, 3), 4)
                add("f:gloss", k, int(any(t[0] == ":" for t in T)), 2)
        # within-fragment consistency: maximum likelihood over all Kuyunjik fragments, no join labels used
        ky = np.array([s.F[i]["collection"] == "Kuyunjik" for i in s.ids])
        s.alpha = {}
        for v, c in s.cnt.items():
            a = c[ky & (c.sum(1) >= 2)]
            pi = (c[ky].sum(0) + 1) / (c[ky].sum() + c.shape[1])
            if len(a) < 50:
                continue
            nll = lambda ls: -float(s.dm(a, np.exp(ls) * pi).sum())
            r = minimize_scalar(nll, bounds=(-3, 6), method="bounded")
            s.alpha[v] = np.exp(r.x) * pi

    @staticmethod
    def dm(c, a):
        return gammaln(a.sum()) - gammaln(a.sum() + c.sum(-1)) + (gammaln(a + c) - gammaln(a)).sum(-1)

    def llr(s, k, J, kind):
        out = np.zeros(len(J))
        seen = np.zeros(len(J), bool)
        for v, a in s.alpha.items():
            if v[0] not in kind:
                continue
            c = s.cnt[v]
            if c[k].sum() == 0:
                continue
            m = c[J].sum(1) > 0
            seen |= m
            out += np.where(m, s.dm(c[J] + c[k], a) - s.dm(c[J], a) - s.dm(c[k], a), 0)
        return np.where(seen, out, np.nan)

    def features(s, i, cand):
        """cand: indices into s.ids."""
        k = s.ix[i]
        J = np.asarray(cand)
        lr = lambda a: -np.abs(np.log(a[J] / a[k]))
        o = [lr(s.pitch), lr(s.pitchd), lr(s.dens), lr(s.t), lr(s.full)]
        a = s.pos[k]
        ps = []
        for j in J:
            b = s.pos[j]
            if not a or not b:
                ps.append(np.nan)
                continue
            opp = (("L" in a and "R" in b) or ("R" in a and "L" in b)) + (("T" in a and "B" in b) or ("B" in a and "T" in b))
            same = len(a & b & set("LRTB"))
            ps.append(opp - 0.5 * same)
        o.append(np.array(ps, float))
        g = s.gen[k]
        ge = []
        for j in J:
            h = s.gen[j]
            u = g | h
            ge.append(np.nan if not g or not h else sum(s.gidf[x] for x in g & h) / sum(s.gidf[x] for x in u))
        o.append(np.array(ge, float))
        o.append(np.where(np.isnan(s.lb[J]) | np.isnan(s.lb[k]), np.nan, (s.lb[J] == s.lb[k]).astype(float)))
        o.append((s.lot[J] == s.lot[k]).astype(float))
        d = np.abs(s.lotnum[J] - s.lotnum[k])
        o.append(np.where((s.lot[J] == s.lot[k]) & (s.lotnum[J] >= 0) & (s.lotnum[k] >= 0), -np.log1p(d), np.nan))
        o += [s.llr(k, J, "o"), s.llr(k, J, "w"), s.llr(k, J, "s"), s.llr(k, J, "f")]
        sub = lambda v: np.where(
            (s.cnt[v][J].sum(1) > 0) & (s.cnt[v][k].sum() > 0),
            s.dm(s.cnt[v][J] + s.cnt[v][k], s.alpha[v]) - s.dm(s.cnt[v][J], s.alpha[v]) - s.dm(s.cnt[v][k], s.alpha[v]),
            np.nan,
        )
        o += [sub("f:logograms"), sub("f:ruling")]
        return np.array(o, float).T
