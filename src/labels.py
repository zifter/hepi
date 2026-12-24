"""Labels -> work/labels.json. The rules were tuned on dev only; test goes through the same code.

kind: join = one tablet, copy = one composition, DIFFERENT tablets. type (joins): contact | gap | unknown.
doubt: reason for doubt or ''; source: where the claim comes from; split; group: tablet group of a (group_b of b); wide: group by any claim; comp: composition group.
shared_text: own (both have their own text) | part | shared (one record repeats the other) | short (too few surviving signs to judge) | none (no text)."""

import collections, json
from claims import claims
from common import WORK, halves, load
from shared_text import Text

OLD = json.load(open(WORK / "pairs.json"))["pairs"]
LIB = {"K", "Sm", "DT", "Rm", "Rm-II", "BM"}


class UF(dict):
    def f(s, x):
        s.setdefault(x, x)
        while s[x] != x:
            s[x] = s[s[x]]
            x = s[x]
        return x

    def u(s, a, b):
        s[s.f(a)] = s.f(b)


def key(a, b):
    return (a, b) if a < b else (b, a)


def text_state(T, p):
    if min(T.n[x] for x in p) < 3:
        return "none", 0.0
    c, m = T.contain(*p)
    v = T.place(*p, norep=False)
    if m < 5:
        return "short", round(c, 2)
    return "shared" if c >= 0.5 else "part" if c >= 0.25 and v[0] >= 8 or v[0] >= 12 and v[4] >= 0.4 else "own", round(c, 2)


def build(F, T):
    C = claims(F)
    S = halves(F)
    J, X, K = (collections.defaultdict(list) for _ in range(3))
    for c in C:
        (K if c["kind"] == "copy" else X if c["neg"] else J)[key(c["a"], c["b"])].append(c)
    for p in list(K):
        if K[p][0]["neg"]:
            K[p] = [c for c in K[p] if not c["neg"]]
    sure = {p for p, v in J.items() if any(not c["doubt"] for c in v) and p not in X}
    G, W = UF(), UF()  # G: reliable joins; W: any join claim, even a doubtful one
    for p in J:
        W.u(*p)
    for p in X:
        W.u(*p)
    for p in sure:
        G.u(*p)
    for i in F:
        G.f(i)
        W.f(i)
    mem = collections.defaultdict(list)
    for i in F:
        mem[G.f(i)].append(i)
    P = {}
    arch = lambda i: (
        any(g["category"][0] == "ARCHIVAL" for g in F[i]["genres"])
        or not F[i]["genres"]
        and i.rsplit(".", 1)[0] not in LIB
        and not i[0].isdigit()
    )
    for p, v in J.items():
        if not (p[0] in F and p[1] in F):
            continue
        ty = {c["type"] for c in v if not c["doubt"]} or {c["type"] for c in v}
        t = "contact" if "contact" in ty else "gap" if "gap" in ty else "unknown"
        if "contact" in ty and "gap" in ty:
            t = "unknown"
        P[p] = dict(
            kind="join",
            type=t,
            doubt="" if p in sure else "join rejected or disputed" if p in X else "doubt in the remark",
            source=sorted({c["source"] for c in v}),
            sides=len({c["owner"] for c in v}),
        )
    for m in mem.values():  # transitive pairs inside one tablet
        for x in range(len(m)):
            for y in range(x + 1, len(m)):
                p = key(m[x], m[y])
                if p not in P:
                    P[p] = dict(
                        kind="join", type="unknown", doubt="join rejected or disputed" if p in X else "", source=["transitive"], sides=0
                    )
                elif P[p]["doubt"].startswith("doubt in"):
                    P[p]["doubt"] = ""
                    P[p]["source"].append("transitive")
    for p, d in P.items():
        d["shared_text"], d["containment"] = text_state(T, p)
        d["place"] = T.place(*p)
    for p, d in P.items():  # both have their own text but the same passage: evidence against one tablet
        if d["shared_text"] == "own" and d["place"][0] >= 12 and min(d["place"][1:3]) >= 2 and d["place"][4] >= 0.4:
            d["doubt"] = d["doubt"] or "both pieces preserve the same passage: looks like a copy"
    cop = {}

    def strong(v):
        return min(v[1:3]) >= 2 and (v[0] >= 20 and v[4] >= 0.4 or v[0] >= 30 and v[4] >= 0.25)

    for p in T.candidates():
        v = T.place(*p)
        if v[0] >= 12 and min(v[1:3]) >= 2 and v[4] >= 0.25 and not arch(p[0]) and not arch(p[1]):
            cop[p] = dict(source=["text"], place=v, doubt="" if strong(v) else "short or loose match: may be a stock phrase")
    for p, cs in K.items():
        if not (p[0] in F and p[1] in F) or not cs:
            continue
        v = cop[p]["place"] if p in cop else T.place(*p)
        d = cop.setdefault(p, dict(source=[], place=v, doubt=""))
        src = {c["source"] for c in cs}
        d["source"] = sorted(set(d["source"]) | src)
        same = v[0] >= 8 or T.place(*p, norep=False)[0] >= 12
        d["doubt"] = (
            ""
            if (same or any(s.endswith(":dup") for s in src)) and any(not c["doubt"] for c in cs)
            else ""
            if "text" in d["source"] and strong(v)
            else "no shared surviving passage"
        )
    base = {}
    for p, d in cop.items():
        a, b = p
        v = d["place"]
        q = "same" if G.f(a) == G.f(b) else ""
        if q:
            continue  # scholars treat these as one tablet
        if v[5] >= 0.5 and v[6] >= 3 or T.same_lines(a, b)[0] >= 0.5 and T.same_lines(a, b)[1] >= 3:
            d["doubt"] = "identical breaks: the same text may be recorded twice"
        elif W.f(a) == W.f(b):
            d["doubt"] = "possibly the same tablet (doubtful join)"
        if p in P and P[p]["kind"] == "join":
            P[p]["doubt"] = P[p]["doubt"] or "there is also evidence for a copy"
            continue
        base[p] = dict(
            kind="copy",
            type="",
            doubt=d["doubt"],
            source=d["source"],
            sides=0,
            shared_text="",
            containment=round(T.contain(a, b)[0], 2),
            place=v,
        )
    P.update(base)
    Q = UF()
    for p, d in base.items():
        if not d["doubt"]:
            Q.u(G.f(p[0]), G.f(p[1]))
    for (a, b), d in base.items():  # a copy of b is also a copy for the other pieces of b's tablet
        if d["doubt"] or d["place"][0] < 12:
            continue
        for u in mem[G.f(a)]:
            for w in mem[G.f(b)]:
                p = key(u, w)
                if p not in P and G.f(u) != G.f(w):
                    P[p] = dict(
                        kind="copy",
                        type="",
                        doubt="possibly the same tablet (doubtful join)" if W.f(u) == W.f(w) else "",
                        source=["transitive"],
                        sides=0,
                        shared_text="",
                        containment=round(T.contain(u, w)[0], 2),
                        place=T.place(u, w),
                    )
    old = {x: p["split"] for s in ("dev", "test") for p in OLD if p["split"] == s for x in (p["a"], p["b"])}
    size = collections.Counter(W.f(i) for i in F)

    def sp(i):
        return S[i] if size[W.f(i)] > 1 or i in old or S[i] != "dev" and any(S[m] == "test" and m in old for m in mem[G.f(i)]) else "free"

    out = []
    for (a, b), d in sorted(P.items()):
        s = {sp(a), sp(b)}
        s = "test" if "test" in s else "dev" if "dev" in s else S[min(a, b)]
        out.append(dict(a=a, b=b, **d, split=s, group=min(mem[G.f(a)]), group_b=min(mem[G.f(b)]), wide=str(W.f(a)), comp=str(Q.f(G.f(a)))))
    return out, C


def overlap(out):
    """Fragments that touch joins and occur in both halves, or moved from the old dev half into test: they never count as held-out answers."""
    half = collections.defaultdict(set)
    J = {x for p in out if p["kind"] == "join" for x in (p["a"], p["b"])}
    T = {x for p in out if p["kind"] == "join" and p["split"] == "test" for x in (p["a"], p["b"])}
    for p in out:
        for x in (p["a"], p["b"]):
            half[x].add(p["split"])
    return sorted({x for x in J if len(half[x]) == 2} | {x for p in OLD if p["split"] == "dev" for x in (p["a"], p["b"])} & T)


if __name__ == "__main__":
    F = load()
    T = Text()
    out, C = build(F, T)
    ex = overlap(out)
    json.dump(out, open(WORK / "labels.json", "w"), ensure_ascii=False, indent=0)
    json.dump(ex, open(WORK / "test-exclude.json", "w"), indent=0)
    print("pairs", len(out), "excluded from the held-out half", len(ex))
    for s in ("dev", "test"):
        o = [p for p in out if p["split"] == s and not p["doubt"]]
        j = [p for p in o if p["kind"] == "join"]
        print(
            f"{s}: reliable joins {len(j)} (own text {sum(p['shared_text'] in ('own', 'part') for p in j)}), reliable copies {len(o) - len(j)}"
        )
