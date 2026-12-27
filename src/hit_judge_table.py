"""T14: from the answers of hit_judge.py to the tables of the card. Reads the keys; asks nobody anything.

  hit_judge_table.py stage     after `ask dev`: may the test part be asked? Only if the judge beats K6 by more than 0.03 inside the lists, and mixed signs give fewer than 7 of 30
  hit_judge_table.py table     after all four rounds -> work/results/T14.csv, T14-mixed.csv, T14-none.csv, T14-confidence.csv, T14-compositions.csv
The tables hold no numbers of tablets or pieces, no names of candidates and no reasons of the model. The rows stand in a random order that is not kept,
so each run gives another order. Rows may still be linked to tablets, by the weights and the sizes of the compositions."""

import csv, random, re, sys, unicodedata
import numpy as np
from hit_read import OUTER, WORK
import hit_judge as J

GATE, LEAK = 0.03, 7
BINS = (0, 0.2, 0.4, 0.6, 0.8, 1.01)
norm = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())
NUMBER = re.compile(r"\b(?:KUB|KBo|KBoT|IBoT|ABoT|HKM|VBoT|FHL|FHG|CHDS|DAAM|HFAC|Bo|CTH)\.?\s*\d", re.I)
# Names in the reasons of the model, without marks on the letters. Written after the tuning part was read and before the test part was asked. Wide on purpose.
KINGS = r"mur[s]h?ili|hattus(?:h)?ili|s(?:h)?uppiluli|muwatt?all|tudh?aliy|arnuwanda|hantili|zidanta|ammuna|huzziya|alluwamna|\blabarna i\b|pithana|\banitta\b|puduhep|tadu-?hep|danuhep|tasmisarri|tasmi-sarri|asmunikal|nikkalmati|tawananna|urhi-?tes|kurunta|kupanta|manapa-tarhunt|alaksandu|madduwatta|\bmita of\b|ulmi-tes|targasnalli|sunas+ura|sat+iwaza|aziru|duppi-tes|tuppi-tes|niqmad|sausgamuwa|piyamaradu|tawagalawa|kadasman|ram[ae]sses|naram-?sin|sargon|hattus(?:h)?a-ziti|huqqana|artatama|tusratta"
WORKS = r"kumarbi|ullikummi|telepinu|telipinu|illuyanka|hedammu|gilgames|enkidu|huwawa|atrahasis|appu\b|kessi|elkunirsa|zalpa|song of|hittite laws|\blaws\b|treaty|\bannals\b|apology|autobiography|plague prayer|\bedict\b|proclamation|bel madgalti|instructions? (?:for|of|to)|ki\.?lam|an\.?tah\.?sum|nuntarriyas|purulli|hisuwa|(?:moon and )?thunder festival|salli[sy]|royal funerary|babilili|itkalzi|itkahi|mastigga|tunnawi|papanikri|allaitur|salasu|ammihatna|kuliwisna|walliwalliya|witass|zarpiya|anniwiyani|pis+uwatti|ashella|uhhamuwa|hantitassu|kikkuli|horse-training|royal couple|foundation ritual|zaparwa|nin\.?dingir festival|kagal|\bkizzuwatna treaty\b"
EDITIONS = r"\bcth\b|\b(?:kub|kbo|kbot|ibot|abot|hkm|vbot|fhl|fhg|chds|daam|hfac|vsnf|kusa|kut|bo|rs|vat|ht|tlhdig|privat)\.?\s*\d|\b\d{1,4}/[a-z]\b"
NAMES = re.compile("|".join((KINGS, WORKS, EDITIONS)))


def named(s):
    """Does the reason name a work, a king or an edition? The name can often be read in the text itself, so this does not prove memory."""
    p = "".join(c for c in unicodedata.normalize("NFD", (s or "").replace("ı", "i")) if not unicodedata.combining(c)).lower()
    return bool(NAMES.search(p) or NUMBER.search(s or ""))


def line_number(lab):
    """"{€1} Vs. II 17′a" -> (17, 1): the number of the line and its strokes. None if there are two countings or no number."""
    t = lab.split("}")[-1]
    m = re.findall(r"(\d+)\s*([′″‴'\"]*)", t)
    return (int(m[0][0]), sum({"″": 2, "‴": 3, '"': 2}.get(c, 1) for c in m[0][1])) if len(m) == 1 and "/" not in t else None


def cut_line(L, q, a):
    """Are the two halves of one line of the edition written apart, one on piece q and one on piece a? Such lines should have been left out, and some were not.
    Three signs of it: neighbours with one number; q, a, q, a in turn with rising numbers; or the shared lines tell how the two countings are shifted."""
    live = lambda l: any(t[0] != "..." and t[2] < 2 for t in l["toks"])
    own = [l["on"][0] if l["on"] in ([q], [a]) and not l["twice"] and live(l) else 0 for l in L]
    N, S = [line_number(l["lab"]) for l in L], [l["side"] for l in L]
    if any({own[k], own[k + 1]} == {q, a} and S[k] == S[k + 1] and N[k] and N[k] == N[k + 1] for k in range(len(L) - 1)):
        return True
    for k in range(len(L) - 3):
        o = own[k : k + 4]
        if set(o[:2]) == {q, a} and o[:2] == o[2:] and len(set(S[k : k + 4])) == 1 and all(N[k : k + 4]) and all(N[j + 2] == (N[j][0] + 1, N[j][1]) for j in (k, k + 1)):
            return True
    num = lambda s: (int(m[-1]), re.sub(r"\d.*", "", s).strip()) if (m := re.findall(r"\d+", s)) else None
    shift = set()
    for l in L:
        if q in l["on"] and a in l["on"] and "}" in l["lab"]:
            h, t = l["lab"].split("}", 1)
            o, p = [int(x) for x in re.findall(r"\d+", h)], [num(x) for x in t.split("/")]
            if len(o) == len(p) and all(p) and q in o and a in o:
                x, y = p[o.index(q)], p[o.index(a)]
                shift.add((x[0] - y[0], x[1], y[1]))
    R = {m: {num(l["lab"].split("}", 1)[-1]) for l, w in zip(L, own) if w == m} - {None} for m in (q, a)}
    return any(s == u and (i - d, v) in R[a] for d, u, v in shift for i, s in R[q])


def remembered(r, k):
    """From one text alone the model named the number of the piece or of a piece joined to it. No readable answer counts as remembered, against us."""
    if "bad" in r:
        return True
    a = r["answer"]
    j = a.get("joins") or []
    own, joined = {norm(x) for x in k["names"]}, {norm(x) for x in k["joins"]}
    return norm(a.get("number")) in own or bool({norm(a.get("number")), *map(norm, j if isinstance(j, list) else [j])} & joined)


def answers(part, arm):
    """[(answer, key)] of one kind of question; all of them must be there."""
    K = J.read(J.OUT / f"key-{part}.json")
    ids = [z["id"] for z in J.read(J.OUT / f"items-{part}.json")["items"] if z["arm"] == arm]
    lost = [i for i in ids if not (J.RAW / f"{i}.json").exists()]
    if lost:
        sys.exit(f"{part}, {arm}: {len(lost)} of {len(ids)} questions are not asked yet; nothing is counted before all are")
    R = [J.read(J.RAW / f"{i}.json") for i in ids]
    assert all(r["prompt_sha"] == J.prompt_sha() for r in R)
    return [(r, K[i]) for r, i in zip(R, ids)]


first = lambda r: None if "bad" in r else r["items"][0][0]


def main_lists(part):
    """{tablet: (answer, key, first of the judge, of K6, of T13)}"""
    V = J.read(J.OUT / f"v8-{part}.json")
    return {k["tablet"]: (r, k, first(r), max(sorted(k["b"]), key=lambda i: V[k["q"]][i]), k["b"][0]) for r, k in answers(part, "main")}


def mixed():
    """A bad answer counts as a hit, against us."""
    return [int("bad" in r or first(r) in k["answers"]) for r, k in answers("dev", "mix")]


def stage():
    """May the test part be asked?"""
    M, x = main_lists("dev").values(), mixed()
    j, v, t = (sum(z[n] in z[1]["answers"] for z in M) for n in (2, 3, 4))
    print(f"lists {len(M)}, right piece first: judge {j}, K6 {v}, T13 {t}; mixed signs {sum(x)} of {len(x)}")
    ok = (j - v) / len(M) > GATE + 1e-9 and sum(x) < LEAK
    print("go on" if ok else "stop")
    return ok


def save(name, head, rows):
    with open(OUTER / "results" / name, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def table():
    D, rows, sure = J.unpickle(WORK / "docs.pkl"), [], []
    for part in J.PARTS:
        M, tabs = main_lists(part), J.read(J.OUT / f"key-{part}.json")["_tablets"]
        mem = {k["tablet"]: (remembered(r, k), "bad" not in r and norm(r["answer"].get("cth")).replace("CTH", "") == norm(k["cth"])) for r, k in answers(part, "memory")}
        for t, x in tabs.items():
            if t not in M:  # the right piece is not in the list: nobody can win
                rows.append(dict(tablet=t, composition=x["group"], part=part, in_list=0, weight=0, **{c: 0 for c in COUNT + SHARE + FLAGS}, copy_in_list="", judge_first="", t13_first=""))
                continue
            r, k, a, b, c = M[t]
            hit = [int(z in k["answers"]) for z in (a, b, c)]
            what = lambda i: "none" if i is None else "right" if i in k["answers"] else "copy" if i in k["copies"] else "same composition" if i in k["same"] else "other"
            q = k["q"].rstrip("ul")
            cut = any(q[:5] == b_[:5] and q != b_ and cut_line(D[int(q[:5])]["lines"], int(q[6:]), int(b_[6:])) for b_ in (i.rstrip("ul") for i in k["answers"]))
            f = dict(remembered=mem[t][0], number_in_reason=bool(NUMBER.search(r.get("reason") or "")), right_cth=mem[t][1], cut_line=cut, name_in_reason=named(r.get("reason")))
            f["known"] = f["remembered"] or f["number_in_reason"]
            f["known_or_cth"] = f["known"] or f["right_cth"]
            f["any_doubt"] = f["known_or_cth"] or f["cut_line"] or f["name_in_reason"]
            w = x["w"]
            rows.append(
                dict(tablet=t, composition=x["group"], part=part, in_list=1, weight=round(w, 4), judge=hit[0], k6=hit[1], t13=hit[2])
                | dict(judge_ten=int(any(i in k["answers"] for i, _ in r.get("items", ()))), t13_ten=int(any(i in k["answers"] for i in k["b"][:10])))
                | {n: round(w * h, 4) for n, h in zip(SHARE, (*hit, min(hit[:2]) if f["any_doubt"] else hit[0]))}
                | {n: int(v) for n, v in f.items()}
                | dict(copy_in_list=int(bool(k["copies"])), judge_first=what(a), t13_first=what(c))
            )
            if "bad" not in r:
                sure.append((r["items"][0][1], hit[0]))
    for c in ("tablet", "composition"):
        names = sorted({r[c] for r in rows})
        new = dict(zip(names, random.SystemRandom().sample(range(1, len(names) + 1), len(names))))  # no seed on purpose: with one, anybody could name the tablets
        for r in rows:
            r[c] = int(new[r[c]])
    rows.sort(key=lambda r: r["tablet"])
    head = ["part", "in_list", "weight", *COUNT, *SHARE, *FLAGS, "copy_in_list", "judge_first", "t13_first"]
    save("T14.csv", ["group", *head], [[r["tablet"], *(r[c] for c in head)] for r in rows])
    save("T14-compositions.csv", ["group", *SHARE[:3]], sorted([r["composition"], *(r[c] for c in SHARE[:3])] for r in rows))
    save("T14-mixed.csv", ["right_first"], [[x] for x in sorted(mixed(), reverse=True)])
    none = sorted((r["items"][0][1] for r, _ in answers("test", "none") if "bad" not in r), reverse=True)
    save("T14-none.csv", ["sure_50", "sure_80", "sure_90"], [[int(p >= t) for t in (0.5, 0.8, 0.9)] for p in none])
    part = [[(p, y) for p, y in sure if a <= p < b] for a, b in zip(BINS, BINS[1:])]
    save("T14-confidence.csv", ["from", "stated", "right", "answers"], [[a, round(float(np.mean([p for p, _ in z])), 4), round(float(np.mean([y for _, y in z])), 4), len(z)] for a, z in zip(BINS, part) if z])
    print("tablets", len(rows), "lists", sum(r["in_list"] for r in rows), {c: sum(r[c] for r in rows) for c in COUNT + FLAGS}, "| mixed signs", sum(mixed()), "| sure without the right piece", [sum(p >= t for p in none) for t in (0.5, 0.8, 0.9)])
    print("sure:", {t: (sum(p >= t for p, _ in sure), sum(y for p, y in sure if p >= t)) for t in (0.5, 0.8, 0.9)})


COUNT = ["judge", "k6", "t13", "judge_ten", "t13_ten"]  # 1: the right piece is first, or among the first ten
SHARE = ["judge_share", "k6_share", "t13_share", "judge_worst_share"]  # the same times the weight; worst: with any doubt a win over K6 becomes a tie and a loss stays
FLAGS = ["remembered", "number_in_reason", "right_cth", "cut_line", "name_in_reason", "known", "known_or_cth", "any_doubt"]


if __name__ == "__main__":
    steps = dict(stage=stage, table=table)
    steps[sys.argv[1]]() if len(sys.argv) == 2 and sys.argv[1] in steps else sys.exit(__doc__)
