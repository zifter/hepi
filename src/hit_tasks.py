"""Join questions from tablets.json: who is the query, which fragments are the right answers, which must be ignored; the split; the closed part.

Unit = tablet (all records connected by a shared number, a shared text or one document). Split by a hash of the tablet: dev 45%, test 30%, locked 25%.
Artificial cuts: for the main pair of every dev and test tablet a one-fragment text is cut into two pieces of the same sizes, with as many lines
thrown away between them as the real pair has shared lines. The whole text leaves the search pool, the two halves enter it.

The locked part is kept for a later test: its questions are counted and then dropped, nothing about them is written.
Output: work/hittite/{parse.pkl, fragments.json, labels.json, pairs.json, test-exclude.json, tasks.json}"""

import collections, hashlib, json, pickle
from hit_read import WORK
from hit_pieces import UF, fake_record, runs, size, triples

h01 = lambda s: int(hashlib.sha256(s.encode()).hexdigest(), 16) / 2**256
# CTH numbers that are not one composition but a drawer for unplaced fragments
DRAWER = {"208", "209", "210", "211", "212", "213", "214", "215", "275", "276", "458", "470", "500", "530", "582", "670", "790", "791", "819", "825", "832"}


def halves(ls, na, nb, skip):
    """Upper part with na surviving signs, `skip` lines thrown away, then a part with nb signs. None if the text is too short."""
    a, k = [], 0
    while k < len(ls) and size(a) < na:
        a.append(ls[k])
        k += 1
    k += skip
    b = []
    while k < len(ls) and size(b) < nb:
        b.append(ls[k])
        k += 1
    return (a, b) if size(a) >= na and size(b) >= 0.8 * nb else None


def main():
    I = json.load(open(WORK / "tablets.json"))
    P = pickle.load(open(WORK / "parse.pkl", "rb"))
    T = {i: triples(ls) for i, ls in P.items()}
    doc, tab = collections.defaultdict(list), collections.defaultdict(list)
    for i in P:
        tab[I[i]["tablet"]].append(i)
        if I[i]["mark"]:
            doc[I[i]["doc"]].append(i)
    part = lambda t: "locked" if (h := h01("tlh|" + t)) < 0.25 else "test" if h < 0.55 else "dev"
    ans, bad, C = collections.defaultdict(dict), collections.defaultdict(set), collections.Counter()
    for t, v in tab.items():
        for a in v:
            for b in v:
                if a < b:
                    m = min(len(T[a]), len(T[b]))
                    k = I[a]["kinds"].get(b, "order unknown") if I[a]["doc"] == I[b]["doc"] else "other record"
                    same = len(T[a] & T[b]) >= 0.5 * m or b in I[a].get("twin", ())
                    ok = k in ("+", "(+)", "order unknown") and not same
                    C["text of one repeated in the other" if same else k] += 1
                    if ok:
                        ans[a][b] = ans[b][a] = k
                    else:
                        bad[a].add(b), bad[b].add(a)
    Q = []
    for a in sorted(ans):
        t = I[a]["tablet"]
        Q.append(dict(q=a, tablet=t, part=part(t), answers=ans[a], ignore=sorted(bad[a]), n=I[a]["n"], cth=I[a]["cth"], project=I[a]["project"], merged=I[a]["merged"], kind="join"))
    # artificial cuts
    by = collections.defaultdict(set)
    for x in Q:
        by[x["tablet"]].add(x["q"])
    whole = sorted((I[i]["n"], h01("cut|" + I[i]["file"]), i) for i in P if len(tab[I[i]["tablet"]]) == 1 and I[i]["mark"] == 0 and I[i]["n"] >= 25)
    used, cuts = set(), 0
    for t in sorted(by, key=lambda t: h01("order|" + t)):
        if part(t) == "locked":
            continue
        a = max(by[t], key=lambda i: (I[i]["n"], i))
        b = max((x for x in ans[a]), key=lambda i: (I[i]["n"], i))
        if h01("swap|" + t) < 0.5:
            a, b = b, a
        na, nb = I[a]["n"], I[b]["n"]
        skip = min(I[a]["shared"], I[b]["shared"])
        for n, _, i in whole:
            if n < na + nb or i in used:
                continue
            c = halves(P[i], na, nb, skip)
            if c and all(len(triples(x)) >= 5 for x in c):
                used.add(i)
                cuts += 1
                x, y = i + "u", i + "l"
                P[x], P[y] = c
                del P[i]
                for q, o in ((x, y), (y, x)):
                    Q.append(dict(q=q, tablet="cut " + i, part=part(t), answers={o: "cut"}, ignore=[], n=size(P[q]), cth=I[i]["cth"], project=I[i]["project"], merged=False, kind="cut", like=t))
                break
    pickle.dump(dict(sorted(P.items())), open(WORK / "parse.pkl", "wb"), 4)
    json.dump([fake_record(i, P[i]) for i in sorted(P)], open(WORK / "fragments.json", "w"), ensure_ascii=False)
    open_ = [x for x in Q if x["part"] != "locked"]
    json.dump(open_, open(WORK / "tasks.json", "w"), ensure_ascii=False)
    # the same questions in the format of the joins track
    L = {}
    for x in open_:
        for b, k in x["answers"].items():
            L[tuple(sorted((x["q"], b)))] = dict(kind="join", type=k, doubt="", shared_text="own", split=x["part"], wide=x["tablet"])
        for b in x["ignore"]:
            L[tuple(sorted((x["q"], b)))] = dict(kind="join", type="", doubt="not an answer", shared_text="", split=x["part"], wide=x["tablet"])
    json.dump([dict(a=a, b=b, **v) for (a, b), v in sorted(L.items())], open(WORK / "labels.json", "w"))
    json.dump(dict(pairs=[], all_known=[]), open(WORK / "pairs.json", "w"))
    json.dump([], open(WORK / "test-exclude.json", "w"))
    print("pairs inside tablets", dict(C), "| pool", len(P), "| cuts", cuts)
    for p in ("dev", "test", "locked"):
        for k in ("join", "cut"):
            q = [x for x in Q if x["part"] == p and x["kind"] == k]
            print(p, k, "queries", len(q), "tablets", len({x["tablet"] for x in q}))


if __name__ == "__main__":
    main()
