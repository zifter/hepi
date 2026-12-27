"""One old question counted again with added material. verify.py --add calls these steps; nobody needs to call them by hand.

  added.py labels MODE        answers for the new material -> work/labels.json, groups.json, plan.json   (after parse.py)
  added.py before MODE        T7, K1: asks the old questions of the old collection again, if a new join names an old partner   (before search)
  added.py search MODE        T7, K1    (after feats.py)
  added.py copies MODE        K2
  added.py ties MODE          I1, G1: hands all links between tablets to manuscripts.py   (before it)
  added.py texts MODE         I1, G1: the collection of lines with the new tablets behind the old ones   (after manuscripts.py)
  added.py plan-identify MODE | plan-gaps MODE       how many cases there are
  added.py identify MODE | gaps MODE                 I1 | G1
MODE is train, test or search. JOINS_DATA is the snapshot with the new pieces, JOINS_WORK a folder for this run, JOINS_BASE the finished run on the old
data. The programs of the test itself are imported and not changed. Three rules hold everywhere:

  1. Old answers are frozen: every old pair keeps its old label, and prepare.py is not run again (it would deal the halves anew).
  2. A tablet is all pieces tied by any join, old or new, sure or not. train: a tablet with a held-out piece never trains, not even its old cases.
     Links of pairs and pieces that were thrown out count too. test: only tablets without an old case count as new. test, search: an old case tied to a tuning tablet leaves the check, before and now.
  3. test and search use the old model as it is. Only train fits a new one.

  4. What the new material says about an old question holds on both sides: a piece that turns out to be a partner is no candidate, neither before nor now.

Tables go to work/out/<part>/: old-before, old-now (same rows in the same order, same tablet codes) and new."""

import collections, contextlib, copy, csv, io, json, os, pickle, subprocess, sys
from pathlib import Path
import numpy as np
from common import DATA, ROOT, WORK, halves, load, load_parse

sys.path.append(str(ROOT / "tools"))
from addition import LEAST, known, nearest, triples

BASE = Path(os.environ.get("JOINS_BASE", "")).expanduser()
OUT = WORK / "out"
BEFORE = WORK / "before"  # the old collection, with what the new material says about old questions
key = lambda a, b: (a, b) if a < b else (b, a)
read = lambda p: json.loads(p.read_text(encoding="utf8"))
save = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=0), encoding="utf8")
pick = lambda p: pickle.load(open(p, "rb"))


def part(name):
    p = OUT / name
    p.mkdir(parents=True, exist_ok=True)
    return p


# ---------- answers ----------
def queries(entries, split, ex=()):
    """The pieces that feats.py asks about: {piece: tablet}."""
    good = lambda p: p["split"] == split and p["kind"] == "join" and not p["doubt"] and p["shared_text"] in ("own", "part") and not {p["a"], p["b"]} & set(ex)
    return {x: p["wide"] for p in entries if good(p) for x in (p["a"], p["b"])}


def tablets(F, claimed, UF, new=()):
    """Groups of pieces tied by any claim of a join. A new piece is also tied to pieces with the same CDLI number: CDLI numbers whole tablets."""
    W = UF()
    for c in claimed:
        if c["kind"] == "join":
            W.u(c["a"], c["b"])
    of = collections.defaultdict(list)
    for i, f in F.items():
        W.f(i)
        if n := f["externalNumbers"].get("cdliNumber"):
            of[n].append(i)
    for i in new:
        for j in of.get(F[i]["externalNumbers"].get("cdliNumber"), ()):
            W.u(i, j)
    return W


def links(F, info):
    """Every claim of a join in what was thrown out: stated pairs, sure or not, the remarks of dropped pieces, and their CDLI numbers, which stand for whole
    tablets. For the groups only, never a case."""
    from claims import claims

    gone = {f["_id"]: f for f in info["gone"]}
    said = [c for c in claims(F | gone) if c["owner"] in gone and c["kind"] == "join"]
    number = lambda f: known.key(f["externalNumbers"].get("cdliNumber") or "")
    of = collections.defaultdict(list)
    for i, f in [*F.items(), *gone.items()]:
        of[number(f)].append(i)
    lots = [(i, j) for i, f in gone.items() if number(f) for j in of[number(f)] if i != j]
    return [dict(kind="join", a=a, b=b) for a, b in [*info["ties"], *lots]] + said


def labels(mode):
    F, info, K, base = load(), read(DATA / "added.json"), read(BASE / "pairs.json"), read(BASE / "labels.json")
    old = {key(p["a"], p["b"]): p for p in base}
    drop, said = collections.Counter(), []
    for p in info["pairs"]:
        o = old.get(key(p["a"], p["b"]))
        if o and not o["doubt"]:
            drop["pairs already known" if o["kind"] == p["kind"] else "pairs that contradict a sure pair of the old data"] += 1
        else:
            said.append(p)
    K["all_known"] += [[p["a"], p["b"]] for p in said if p["kind"] == "join"]
    save(WORK / "pairs.json", K)
    import labels as L  # reads pairs.json when imported
    import not_copy
    from claims import claims

    new = set(info["pieces"])
    F0 = {i: f for i, f in F.items() if i not in new}
    W0 = tablets(F0, claims(F0), L.UF)
    extra = [
        dict(kind=p["kind"], owner=p["a"], a=p["a"], b=p["b"], type=p["type"], doubt=p["sure"] == "no", neg=False, line="", source="added" + ":dup" * (p["kind"] == "copy"))
        for p in said
    ]
    L.claims = lambda F: claims(F) + extra
    out, C = L.build(F, L.Text())
    link = links(F, info)
    W = tablets(F, C + link, L.UF, new)
    half = halves(F)
    was_joined = {x for p in base if p["kind"] == "join" for x in (p["a"], p["b"])}
    groups = collections.defaultdict(list)
    for i in F:
        groups[W.f(i)].append(i)
    stated = {W.f(p["a"]) for p in said if p["kind"] == "join"}
    changed = {g for g, m in groups.items() if g in stated or new & set(m) or len({W0.f(i) for i in m}) > 1}
    frozen = info["frozen"]  # new pieces whose half was fixed long ago

    def why_not(g):
        """Why this tablet cannot give new cases, or ''."""
        o = [i for i in groups[g] if i not in new]
        if mode == "search":
            return "joins not used: only the collection grows"
        if mode == "train":
            return "joins on a held-out tablet, kept out of training" if any((frozen if i in new else half).get(i) == "test" for i in groups[g]) else ""
        if any((frozen if i in new else half).get(i) == "dev" for i in groups[g]):
            return "joins on a tablet of the tuning half, no independent check"
        return "joins on a tablet that was in the old check" if any(i in was_joined for i in o) else ""

    usable = {g for g in changed if not why_not(g)}
    grow, fresh_pairs = set(), {}
    for p in out:
        k, g = key(p["a"], p["b"]), W.f(p["a"])
        o = old.get(k)
        if o and (p["doubt"] or not o["doubt"] or p["kind"] != o["kind"]):
            continue  # the old label stays
        if p["kind"] == "copy":
            if not p["doubt"] and g == W.f(p["b"]):
                p["doubt"] = "possibly the same tablet (link in the added material)"
                drop["copies that may be one tablet"] += 1
            if {p["a"], p["b"]} & new or any(key(q["a"], q["b"]) == k for q in said):
                fresh_pairs[k] = p
            continue
        if g not in changed:
            continue
        fresh_pairs[k] = p
        if why := why_not(g):
            drop[why] += 1
        elif p["doubt"]:
            drop["joins in doubt"] += 1
        elif p["shared_text"] not in ("own", "part"):
            drop["joins where a piece has too little text of its own"] += 1
        else:
            grow.add(g)
    seen = {key(p["a"], p["b"]) for p in out}
    drop["pairs without a passage that could be compared"] += sum(key(p["a"], p["b"]) not in seen for p in said)
    ex = read(BASE / "test-exclude.json")
    trained, checked = queries(base, "dev"), queries(base, "test", ex)
    leave = []
    for q in trained if mode == "train" else checked:
        g = W.f(q)
        if g not in changed:
            continue
        o = [i for i in groups[g] if i not in new]
        if mode == "train" and why_not(g) or mode != "train" and {W0.f(i) for i in o if half[i] == "dev"} - {W0.f(q)}:
            leave.append(q)
    entries = list(base)
    for k, p in {**old, **fresh_pairs}.items():
        g = {W.f(k[0]), W.f(k[1])}
        p = p | {"wide": str(W.f(k[0]))}
        if g & usable:
            entries.append(p | {"split": "added" if g & grow else "added, no case for a search"})
        if k in fresh_pairs and p["kind"] == "join":
            if mode != "train" and set(k) & set(checked):  # neither right nor wrong: the old question stays the same question
                entries.append(p | {"split": "test", "doubt": "added material"})
            elif not g & usable:
                entries.append(p | {"split": "not used", "doubt": p["doubt"] or "added material"})
    save(WORK / "labels.json", entries)
    save(WORK / "test-exclude.json", ex)
    found = [p for k, p in fresh_pairs.items() if mode != "train" and p["kind"] == "join" and set(k) & set(checked) and not set(k) & new]
    if found:
        BEFORE.mkdir(exist_ok=True)
        save(BEFORE / "labels.json", base + [p | {"split": "test", "doubt": "added material"} for p in found])
    root = {i: str(W.f(i)) for i in F}
    U = L.UF()  # to count tablets: two new pieces with nearly the same text may be one tablet recorded twice
    for i in F:
        U.u(i, W.f(i))
    for a, b in info["twins"]:
        U.u(a, b)
    count = {i: str(U.f(i)) for i in F}
    members = sorted({i for g in usable for i in groups[g]} | new)
    save(WORK / "groups.json", dict(root=root, count=count, leave=sorted(leave), usable=sorted(map(str, usable)), members=members))
    size = lambda q: dict(cases=len(q), tablets=len({count[x] for x in q}))
    added = queries(entries, "added")
    stay = [q for q in checked if q not in leave]
    # the check of a train run is the old one, on the old collection
    pieces = dict(before=len(F0), now=len(F0) if mode == "train" else len(F))
    T7 = dict(unit="pieces with a known partner", collection="pieces", searched=pieces, check_before=size(checked), check_now=size(stay), left=len(leave))
    T7["train_before"] = dict(cases=len(trained), tablets=len(set(trained.values())))
    T7["train_now"] = size(set(trained) - set(leave) | set(added)) if mode == "train" else T7["train_before"]
    T7["new"] = size(added) if mode != "search" else None
    judged = lambda P: dict(cases=len(P), tablets=len({count[p["a"]] for p in P}))
    K2 = dict(unit="pairs", collection="pieces", searched=dict(before=len(F0), now=len(F)), left=0, train_before=None, train_now=None)
    K2["check_before"] = K2["check_now"] = judged(old_pairs(base, not_copy))
    fresh = new_pairs(entries, root, usable, not_copy)
    kinds = collections.Counter(not_copy.kind(p) for p in fresh)
    named = kinds["copy, named by scholars"]
    K2["new"] = judged(fresh) | dict(joins=sum(n for k, n in kinds.items() if k.startswith("join")), copies=named)
    save(WORK / "plan.json", dict(T7=T7, K2=K2, dropped={k: n for k, n in drop.items() if n}))


# ---------- T7, K1 ----------
def before(mode):
    if not (BEFORE / "labels.json").is_file():
        return print("no old question changes")
    for p in BASE.iterdir():
        if p.is_file() and p.suffix != ".log" and not p.name.startswith("feat-") and not (BEFORE / p.name).exists():
            (BEFORE / p.name).symlink_to(p.resolve())
    old = os.environ | {"JOINS_DATA": os.environ["JOINS_OLD"], "JOINS_WORK": str(BEFORE)}
    sys.exit(subprocess.run([sys.executable, "src/feats.py", "test"], cwd=ROOT, env=old).returncode)


def search(mode):
    import final as M

    asked = BEFORE if (BEFORE / "feat-test.pkl").is_file() else BASE
    G, D0, model = read(WORK / "groups.json"), pick(asked / "feat-test.pkl"), pick(BASE / "model.pkl")
    leave, held = set(G["leave"]), []
    M.table = lambda K, above, g, both, path: held.append((K, above, both))

    def ranks(m, D, skip=()):
        k = [r for r, q in enumerate(D["Q"]) if q not in skip]
        q = [list(D["Q"])[r] for r in k]
        d = dict(rows=[D["rows"][r] for r in k], wide=[G["count"][x] for x in q])
        with contextlib.redirect_stdout(io.StringIO()):
            M.report(M.predict(m, d["rows"]), d, path=True)
        return q, held.pop()

    def write(name, found, code, order):
        q, (K, above, both) = found
        cols = [n.replace(" ", "_") for n in K]
        with open(part(name) / "T7.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["group", "has_join_and_copy"] + [f"rank_{x}" for x in cols] + [f"copy_above_join_{x}" for x in cols])
            for i in order:
                w.writerow([code[G["count"][q[i]]], int(both[i])] + [K[n][i] for n in K] + [int(above[n][i]) if both[i] else "" for n in K])

    def codes(q):
        rg = np.random.default_rng()
        u = sorted({G["count"][x] for x in q})
        return dict(zip(u, (rg.permutation(len(u)) + 1).tolist())), rg.permutation(len(q))

    if mode == "train":
        D, A = pick(BASE / "feat-dev.pkl"), pick(WORK / "feat-added.pkl")
        skip = leave | set(A["Q"])  # an old query with a new partner is asked again, with both partners
        now = M.train([r for q, r in zip(D["Q"], D["rows"]) if q not in skip] + A["rows"])
        pickle.dump(now, open(WORK / "model.pkl", "wb"))
        a, b = ranks(model, D0), ranks(now, D0)
    else:
        a, b = ranks(model, D0, leave), ranks(model, pick(WORK / "feat-test.pkl"), leave)
        if mode == "test":
            n = ranks(model, pick(WORK / "feat-added.pkl"))
            write("new", n, *codes(n[0]))
    assert a[0] == b[0], "the old questions changed"
    c = codes(a[0])
    write("old-before", a, *c)
    write("old-now", b, *c)


# ---------- K2 ----------
def old_pairs(entries, N):
    return [p for p in entries if p["split"] == "dev" and not p["doubt"] and N.kind(p)]


def new_pairs(entries, root, usable, N):
    """Both tablets must be new: a pair of a new copy with a tuning tablet is no independent case."""
    free = lambda p: root[p["a"]] in usable and root[p["b"]] in usable
    return [p for p in entries if p["split"].startswith("added") and not p["doubt"] and N.kind(p) and free(p)]


def copies(mode):
    import not_copy as N

    G, entries = read(WORK / "groups.json"), read(WORK / "labels.json")
    before, now = (N.features(load_parse(p)) for p in (BASE, WORK))
    rg = np.random.default_rng()
    for P, runs in ((old_pairs(entries, N), (("old-before", before), ("old-now", now))), (new_pairs(entries, G["root"], set(G["usable"]), N), (("new", now),))):
        u = sorted({G["count"][p[x]] for p in P for x in "ab"})
        code, order = dict(zip(u, (rg.permutation(len(u)) + 1).tolist())), rg.permutation(len(P))
        for name, pair in runs:
            with open(part(name) / "K2.csv", "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["group", "kind", "shared_text", "log_size", "group_b"])
                for i in order:
                    s, n = pair(P[i]["a"], P[i]["b"])
                    w.writerow([code[G["count"][P[i]["a"]]], N.kind(P[i]), f"{s:.4g}", f"{n:.4g}", code[G["count"][P[i]["b"]]]])


# ---------- I1, G1 ----------
def ties(mode):
    """manuscripts.py reads pairs.json, but skips a link if the two were ever called copies. So every link goes through a number of its own."""
    K = read(WORK / "pairs.json")
    for n, c in enumerate(links(load(), read(DATA / "added.json"))):
        K["all_known"] += [[c["a"], f"link {n}"], [f"link {n}", c["b"]]]
    save(WORK / "pairs.json", K)


def texts(mode):
    """Old records stay as they are, sign for sign; new ones go behind them, so an old question keeps its place."""
    from gaps import sha

    full = WORK / "manuscripts-all.pkl"
    os.replace(WORK / "manuscripts.pkl", full)
    D, N, info = pick(BASE / "manuscripts.pkl"), pick(full), read(DATA / "added.json")
    new = set(info["pieces"]) | set(info["cdli"])
    v = {c: D["voc"].setdefault(s, len(D["voc"])) for s, c in N["voc"].items()}
    b = {c: D["reads"].setdefault(s, len(D["reads"])) for s, c in N["reads"].items()}
    turn = lambda a, d: np.array([d[x] if x >= 0 else x for x in a.tolist()], "i4")
    known = {r["id"]: r["tab"] for r in D["R"]}
    first = {}  # the halves of gaps.py, from the smallest number of each old tablet
    for i, t in known.items():
        first[t] = min(first.get(t, i), i)
    half0 = {t: "check" if sha("restore|" + i) % 2 else "tune" for t, i in first.items()}
    tied = collections.defaultdict(set)
    for r in N["R"]:
        if r["id"] in known:
            tied[r["tab"]].add(known[r["id"]])
    # the same text under another number: eBL and CDLI are written in the same signs here, so all four ways to repeat a tablet are seen
    T = {r["id"]: triples(turn(l[0], v).tolist() for l in r["L"]) for r in N["R"] if r["id"] in new and r["id"] not in known}
    at = {r["id"]: r["tab"] for r in N["R"]}
    twice = {i: j for i, j in nearest({i: t for i, t in T.items() if not tied[at[i]]}, ((r["id"], triples(l[0].tolist() for l in r["L"])) for r in D["R"])).items()}
    for i, j in twice.items():
        tied[at[i]].add(known[j])  # the pieces joined to it lie on the old tablet too
    pair = {}

    def one(x):
        while pair.get(x, x) != x:
            x = pair[x]
        return x

    for i, j in nearest(T, T.items()).items():  # two new records with nearly the same text count as one tablet
        a, c = sorted((one(at[i]), one(at[j])))
        pair[c] = a
    for t in list(tied):
        tied[one(t)] |= tied[t]
    par = {}

    def find(x):
        while par.get(x, x) != x:
            x = par[x]
        return x

    for t in tied.values():
        for x in t:
            a, c = sorted((find(min(t)), find(x)))
            par[c] = a
    code, half = {t: find(t) for t in half0}, collections.defaultdict(set)
    for t, h in half0.items():
        half[code[t]].add(h)
    torn = {t for t, h in half.items() if len(h) == 2}  # new material ties a tuning tablet to a tablet of the check
    half = {t: "check" if "check" in h else "tune" for t, h in half.items()}
    if any(code[t] != t for t in code) and mode != "train":  # old tablets that turn out to be one are one on both sides
        BEFORE.mkdir(exist_ok=True)
        with open(BEFORE / "manuscripts.pkl", "wb") as f:
            pickle.dump(D | dict(R=[r | dict(tab=code[r["tab"]]) for r in D["R"]]), f, 4)
    for r in D["R"]:
        r["tab"] = code[r["tab"]]
    free = max(half0, default=-1) + 1
    for r in N["R"]:
        if r["id"] in new and r["id"] not in known and r["id"] not in twice:
            t = code[min(tied[one(r["tab"])])] if tied[one(r["tab"])] else free + one(r["tab"])
            if t not in half:
                half[t] = "not used" if mode == "search" else "added"
            D["R"].append(r | dict(tab=t, L=[(turn(s, v), turn(w, b), z) for s, w, z in r["L"]]))
    for a, y in N["alt"].items():
        D["alt"].setdefault(v[a], {b[x] for x in y})
    D["genre"] = N["genre"] | D["genre"]
    pickle.dump(D, open(WORK / "manuscripts.pkl", "wb"), 4)
    fresh = {r["tab"] for r in D["R"] if half[r["tab"]] == "added"}
    members = sorted({r["id"] for r in D["R"] if r["tab"] in fresh} | new)
    why = {"records with nearly the text of an old one, or a part of it: recorded twice, or a very good copy": len(twice)} if twice else {}
    short = sum(len(t) < LEAST for t in T.values())
    pickle.dump(dict(code=code, half=half, torn=torn, dropped=why, members=members, short=short), open(WORK / "tablets.pkl", "wb"))


def bases():
    """(old collection, collection with the new tablets, {old tablet: tablet now}, tablets that stood in both halves)"""
    t = pick(WORK / "tablets.pkl")
    B0, B = collection(BASE), collection(WORK)
    B.half = t["half"]
    return B0, B, t["code"], t["torn"]


def collection(folder):
    import gaps as G

    G.WORK = folder
    return G.Base()


def before_too():
    """The old collection in which old tablets that turn out to be one are one, or None if there are none."""
    return collection(BEFORE) if (BEFORE / "manuscripts.pkl").is_file() else None


def plan_texts(card, mode, before, now, train_before, train_now, check, stay, new):
    """check, stay, new, train_*: the tablet of every case."""
    size = lambda t: dict(cases=len(t), tablets=len(set(t)))
    p = read(WORK / "plan.json")
    last = before if mode == "train" else now
    d = dict(unit=dict(I1="pieces cut from tablets with a named text", G1="hidden places")[card], collection="tablets")
    d["searched"] = dict(before=len(before.bytab), now=len(last.bytab))
    d |= dict(train_before=size(train_before), train_now=size(train_now), check_before=size(check), check_now=size(stay), left=len(check) - len(stay))
    d["new"] = size(new) if mode != "search" else None
    t = pick(WORK / "tablets.pkl")
    d |= dict(dropped=t["dropped"], members=t["members"], short=t["short"])
    # what was dropped among the joins does not concern these cards: they take whole tablets, not pairs
    save(WORK / "plan.json", p | {card: d})


def cut(I, B, split, whole=False):
    """The questions of identify.py for both collections."""
    return [I.pieces(B, src, split, whole) for src in (0, 1)]


def plan_identify(mode):
    import identify as I

    B0, B, code, torn = bases()
    tab = lambda S, f=lambda t: t: [f(q["tab"]) for x in S for q in x if not q["grp"].startswith("Royal")]
    every = lambda B, split: tab(cut(I, B, split, True) + cut(I, B, split))
    now = lambda t: code[t]
    check = [now(q["tab"]) for x in cut(I, B0, "check") for q in x]
    new = every(B, "added") if mode == "train" else [q["tab"] for x in cut(I, B, "added") for q in x]
    tune = every(B0, "tune")
    after = every(B, "tune") + new if mode == "train" else tune
    plan_texts("I1", mode, B0, B, tune, after, check, check if mode == "train" else [t for t in check if t not in torn], new)


def identify(mode):
    import identify as I

    B0, B, code, torn = bases()
    X0, X = ([I.Texts(b, 0), I.Texts(b, 1)] for b in (before_too() or B0, B))
    pieces, solve = I.pieces, I.solve
    if mode == "train":
        I.WORK, I.pieces = WORK, lambda b, src, split, whole: pieces(b, src, "tune", whole) + pieces(b, src, "added", whole)
        I.tune(B, X)
        I.pieces = pieces
    Q = [[q for q in x if mode == "train" or code[q["tab"]] not in torn] for x in cut(I, B0, "check")]

    def solved(X, Q):
        out = [solve(x, copy.deepcopy(q), True) for x, q in zip(X, Q)]
        for q in (q for x in out for q in x):
            q["tab"] = code.get(q["tab"], q["tab"])
        return out

    def check(Q, B, model, name):
        I.pieces = lambda b, src, split, whole: Q[src]
        I.solve = lambda x, q, rivals: q  # solved already: only the stated chance depends on the model
        I.WORK, I.RESULTS = model, part(name)
        I.check(B, [None, None])

    moved = Q if mode == "train" else [[q | dict(tab=code[q["tab"]]) for q in x] for x in Q]
    old = solved(X0, moved)
    check(old, B0, BASE, "old-before")
    if mode == "train":
        return check(old, B0, WORK, "old-now")
    check(solved(X, moved), B, BASE, "old-now")
    if mode == "test":
        check(solved(X, cut_added(pieces, B)), B, BASE, "new")


def cut_added(pieces, B):
    return [pieces(B, src, "added", False) for src in (0, 1)]


def new_gaps(B):
    import gaps as G

    return G.questions(B, "added", 6000)


def plan_gaps(mode):
    B0, B, code, torn = bases()
    tune, check = ([code[q["tab"]] for q in pick(BASE / f"gaps-{h}.pkl")] for h in ("tune", "check"))
    new = [q["tab"] for q in new_gaps(B)]
    after = [t for t in tune if t not in torn] + new if mode == "train" else tune
    plan_texts("G1", mode, B0, B, tune, after, check, check if mode == "train" else [t for t in check if t not in torn], new)


def gaps(mode):
    import fill as A, gaps as G

    B0, B, code, torn = bases()
    M = G.Language(B)
    old = [q | dict(tab=code[q["tab"]]) for q in pick(BASE / "gaps-check.pkl")]
    if mode != "train":
        old = [q for q in old if q["tab"] not in torn]

    def check(Q, B, model, name):
        A.WORK, A.RESULTS = model, part(name)
        A.check(Q, B)

    asked = ("tab", "l", "i", "k", "side", "pos", "z")
    was = old
    if Bt := before_too():  # such a question is asked again, without the lines of the other half of its tablet
        many = {t for t, n in collections.Counter(code.values()).items() if n > 1}
        M0 = G.Language(Bt)
        was = [G.solve(Bt, M0, {k: q[k] for k in asked}) if q["tab"] in many else q for q in old]
    check(was, B0, BASE, "old-before")
    added = [G.solve(B, M, q) for q in new_gaps(B)]
    if mode == "train":
        A.WORK = WORK
        tune = [q | dict(tab=code[q["tab"]]) for q in pick(BASE / "gaps-tune.pkl")]
        A.tune([q for q in tune if q["tab"] not in torn] + added)
        return check(old, B0, WORK, "old-now")
    check([G.solve(B, M, {k: q[k] for k in asked}) for q in old], B, BASE, "old-now")
    if mode == "test":
        check(added, B, BASE, "new")


STEPS = {"labels": labels, "before": before, "search": search, "copies": copies, "ties": ties, "texts": texts, "plan-identify": plan_identify, "plan-gaps": plan_gaps, "identify": identify, "gaps": gaps}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in STEPS or sys.argv[2] not in ("train", "test", "search") or not (BASE / "labels.json").is_file():
        sys.exit(__doc__)
    STEPS[sys.argv[1]](sys.argv[2])
