"""docs.pkl -> text of single fragments, in the format of the joins track: work/hittite/parse.pkl, fragments.json and tablets.json.

Only what survives on ONE fragment counts. Editorial traces that could give a joined tablet away are removed here:
restored text, line numbers, column names, spelling of the transliteration (one fixed reading per sign), publication numbers, project folder.
They stay in tablets.json, which is for checks only and is never read by a search."""

import collections, json, pickle, time
from hit_read import WORK
from common import PARSER, save_parse
import parse, parse_old


class UF(dict):
    def f(s, x):
        while s.setdefault(x, x) != x:
            s[x] = s[s[x]]
            x = s[x]
        return x

    def u(s, a, b):
        s[s.f(a)] = s.f(b)


def readings(D):
    """Reading -> cuneiform sign(s), learned from the sign row that TLHdig gives for each line. Deterministic, so no editor can be recognised by it."""
    f = WORK / f"readings-{PARSER}.pkl"
    if not f.exists():
        P = {}
        for k, d in enumerate(D):
            P[k] = [
                dict(toks=t, sg=l["cu"], hint={})
                for l in d["lines"]
                if l["cu"]
                for t in [[[t[0], None, t[2]] for t in l["toks"] if t[0] not in ("...", "x")]]
                if t and abs(len(t) - len(l["cu"])) <= 8
            ]
        C = parse_old.learn(P) if PARSER == "old" else parse.learn(P)[0].C
        best = {}
        for r, c in C.items():
            if not c:
                continue
            s, n = c.most_common(1)[0]
            if s and n >= 0.5 * sum(c.values()):
                best[r] = s
            elif sum(c.values()) >= 20 and (r.isdigit() or r.isupper() and r.strip("X")):
                best[r] = (r,)  # SIG₅, EZEN₄, 15: no agreed sign in the row, the reading itself serves as a sign
        pickle.dump(best, open(f, "wb"))
    return pickle.load(open(f, "rb"))


def runs(ls, strict=False):
    """Chains of neighbouring surviving signs. strict: damaged signs do not count either."""
    out = []
    for k, x in enumerate(ls):
        cur = []
        for r, s, z, *_ in x["toks"]:
            if r == "..." or z > (0 if strict else 1) or not s or "X" in s:
                if cur:
                    out.append((k, tuple(cur)))
                cur = []
            else:
                cur += s
        if cur:
            out.append((k, tuple(cur)))
    return out


def size(ls, strict=False):
    return sum(len(s) for _, s in runs(ls, strict))


def triples(ls):
    return {s[j : j + 3] for _, s in runs(ls) for j in range(len(s) - 2)}


def neutral(toks, best, canon):
    """Only what the clay shows: signs, with one fixed reading per sign; every lost stretch becomes one '...', so neither the restored text nor its length is kept."""
    out = []
    for r, _, z, w, _ in toks:
        if r == "..." or z >= 2:
            if not (out and out[-1][0] == "..."):
                out.append(["...", (), 2, w, ""])
            continue
        s = best.get(r, ("X",))
        out.append([canon.get(s, "x"), s, z, w, ""])
    return out


def canonical(D, best):
    C = collections.defaultdict(collections.Counter)
    for d in D:
        for l in d["lines"]:
            for r, *_ in l["toks"]:
                if r in best:
                    C[best[r]][r] += 1
    return {s: min(c, key=lambda r: (-c[r], r)) for s, c in C.items()}


def pieces(d, best, canon):
    """{mark: lines}. Lines on several fragments become empty lines of each of them."""
    marks = sorted({k for l in d["lines"] for k in l["on"]} - {0})
    out = {k: [] for k in (marks if len(marks) > 1 else [0])}
    side = {k: (None, -1) for k in out}
    for l in d["lines"]:
        on = l["on"] if len(marks) > 1 else [0]
        mine = len(on) == 1 and not (len(marks) > 1 and l["twice"])
        for k in on:
            if k not in out:
                continue
            old, n = side[k]
            if mine and l["side"] != old:  # a new side or column starts: keep the break, drop its name
                side[k] = (l["side"], n + 1)
            toks = neutral(l["toks"], best, canon) if mine else [["...", (), 2, 0, ""]]
            m = side[k][1]
            out[k].append(
                dict(
                    surf="s%d" % m, col=0, num=len(out[k]) + 1, prime=True, lab="", rule=l["rule"] if mine else 0, toks=toks,
                    lb=bool(toks) and toks[0][2] == 2, rb=bool(toks) and toks[-1][2] == 2, shared=not mine, side=l["side"],
                )
            )
    return out


def kinds(d):
    """{(mark, mark): '+' | '(+)' | '?'}: '+' if a chain of direct joins connects the two fragments in the header."""
    o, U = {}, UF()
    n = [(x[1], x[2], x[3]) for x in d["names"]]
    if any(k is None for k, *_ in n):
        return o
    for (a, *_), (b, j, q) in zip(n, n[1:]):
        U.u((a, 0), (a, 0))
        if j == "+" and not q:
            U.u((a, 0), (b, 0))
    doubt = any(q for *_, q in n)
    for a, *_ in n:
        for b, *_ in n:
            if a < b:
                o[a, b] = "+" if U.f((a, 0)) == U.f((b, 0)) else "?" if doubt else "(+)"
    return o


def fake_record(i, ls):
    """The record the joins track expects. Every catalogue field is the same for all fragments, so it cannot help or leak."""
    words = []
    for n, x in enumerate(ls):
        w = collections.OrderedDict()
        for r, s, z, k, _ in x["toks"]:
            if r != "..." and z < 2 and s and "X" not in s:
                w.setdefault(k, []).append("".join(s))
        words.append("%d. %s" % (n + 1, " ".join("-".join(v) for v in w.values())))
    signs = "\n".join(" ".join(g for r, s, z, *_ in x["toks"] if z < 2 for g in s) for x in ls)
    return dict(
        _id=i, signs=signs, atf="\n".join(words), notes=dict(text=""), description="", collection="Kuyunjik", script=dict(period=""), genres=[],
        museumNumber=dict(prefix="H", number="x", suffix=""), accession="", externalNumbers={}, width={}, length={}, thickness={},
    )


def main():
    t = time.time()
    D = pickle.load(open(WORK / "docs.pkl", "rb"))
    best = readings(D)
    canon = canonical(D, best)
    print("readings", len(best), round(time.time() - t), "s", flush=True)
    P, I, own = {}, {}, collections.defaultdict(list)
    U = UF()
    for n, d in enumerate(D):
        ps = pieces(d, best, canon)
        kd = kinds(d)
        nm = {m: x for x, m, *_ in d["names"] if m is not None}
        if len(ps) == 1 and len({x[0] for x in d["names"]}) == 1:
            nm = {0: d["names"][0][0]}
        for k, ls in ps.items():
            i = "%05d.%d" % (n, k)
            P[i] = ls
            I[i] = dict(
                doc=n, mark=k, file=d["file"], name=nm.get(k, ""), alias=d["alias"] if len(ps) == 1 else [], cth=d["cth"], project=d["project"], merged=d["merged"],
                n=size(ls), intact=size(ls, True), lines=sum(not x["shared"] for x in ls), shared=sum(x["shared"] for x in ls),
                kinds={"%05d.%d" % (n, b if a == k else a): v for (a, b), v in kd.items() if k in (a, b)},
            )
            U.u(i, "d%d" % n)
            for x in sorted({I[i]["name"], *I[i]["alias"]} | ({x[0] for x in d["names"]} | set(d["also"]) if k == min(ps) else set())):
                if len(x) > 3:
                    U.u(i, "n" + x)
            for x in sorted({I[i]["name"], *I[i]["alias"]}):
                if len(x) > 3:
                    own[x].append(i)
    # one fragment under two records: keep one. A record cut out of a joined tablet wins, then the longer one
    multi = lambda i: I[i]["mark"] > 0
    drop = set()
    for x, v in own.items():
        v = sorted(set(v), key=lambda i: (-multi(i), -I[i]["n"], i))
        drop |= {i for i in v[1:] if I[i]["doc"] != I[v[0]]["doc"]}
    # the same text recorded twice under different numbers
    T = {i: triples(ls) for i, ls in P.items()}
    line = collections.defaultdict(set)
    for i, ls in P.items():
        if i not in drop:
            for _, s in runs(ls):
                if len(s) >= 7:
                    line[s].add(i)
    cnt = collections.Counter((a, b) for v in line.values() if 2 <= len(v) <= 6 for a in v for b in v if a < b)
    twin = 0
    for (a, b), n in cnt.items():
        m = min(len(T[a]), len(T[b]))
        if n >= 2 and m >= 5 and len(T[a] & T[b]) >= 0.6 * m:
            twin += 1
            I[a].setdefault("twin", []).append(b)
            I[b].setdefault("twin", []).append(a)
            U.u(a, b)
    first = {}
    for i in sorted(I):
        first.setdefault(U.f(i), I[i]["file"] + "|" + str(I[i]["mark"]))
    for i in I:
        I[i]["tablet"] = first[U.f(i)]
        I[i]["pool"] = i not in drop and len(T[i]) >= 5
    keep = [i for i in sorted(P) if I[i]["pool"]]
    save_parse({i: P[i] for i in keep}, WORK)
    json.dump([fake_record(i, P[i]) for i in keep], open(WORK / "fragments.json", "w"), ensure_ascii=False)
    json.dump(I, open(WORK / "tablets.json", "w"), ensure_ascii=False)
    print("fragments", len(P), "second records dropped", len(drop), "twin texts", twin, "in the search pool", len(keep), round(time.time() - t), "s")


if __name__ == "__main__":
    main()
