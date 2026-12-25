"""Counts a hypothesis again with added material: verify.py ID --add FOLDER --to train|test|search.

Says first what changes, then counts, then applies the rule of the card. The published result stays; every count is written to hypotheses/<ID>/checks/
before its numbers are known, so that a run cannot be left out because of its outcome. The counting itself is in src/added.py."""

import hashlib, importlib.metadata, json, os, platform, shutil, subprocess, sys, time
from datetime import date, datetime
from pathlib import Path
import numpy as np
import addition as A, cards as C
import verify as V

FIRST = ["src/prepare.py", "src/parse.py", "src/labels.py"]
LINES = ["src/edges.py 1 0", "src/blocks.py 1"]
BASE = {  # the run on the old data; its models are the frozen ones
    "T7": FIRST + LINES + ["src/feats.py dev", "src/final.py train", "src/feats.py test"],
    "K2": FIRST,
    "I1": FIRST + ["src/manuscripts.py", "src/identify.py tune"],
    "G1": FIRST + ["src/manuscripts.py", "src/gaps.py tune", "src/fill.py tune", "src/gaps.py check"],
}
PLAN = {k: ["src/parse.py", "src/added.py labels {to}"] + ["src/manuscripts.py", "src/added.py texts {to}", f"src/added.py plan-{n} {{to}}"] * bool(n) for k, n in (("T7", ""), ("K2", ""), ("I1", "identify"), ("G1", "gaps"))}
COUNT = {
    "T7": lambda to: LINES + ["src/feats.py added"] * (to != "search") + ["src/feats.py test"] * (to != "train") + [f"src/added.py search {to}"],
    "K2": lambda to: [f"src/added.py copies {to}"],
    "I1": lambda to: [f"src/added.py identify {to}"],
    "G1": lambda to: [f"src/added.py gaps {to}"],
}
SAME_RUN = {"K1": "T7"}
MODEL = {"T7": "model.pkl", "I1": "identify-model.pkl", "G1": "fill-model.pkl"}
SAY = {
    "train": "New cases only to learn from. The check is the old one, and it was used before: this shows what more training does, it is not a new proof.",
    "test": "The program and its settings are frozen. New tablets are an independent check; the old ones are shown apart and never mixed in.",
    "search": "Only the collection grows; the program is frozen, and both sides of the comparison are counted again. The check is the old one, used before.",
}
num = lambda n: f"{n:,}"


# ---------- running ----------
def digest(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
        h.update(b"\0")
    return h.hexdigest()[:10]


def steps(todo, data, work, base=None, tag=""):
    """Runs what this folder has not finished yet."""
    work.mkdir(parents=True, exist_ok=True)
    done = work / "done.json"
    have = json.loads(done.read_text()) if done.is_file() else []
    env = dict(os.environ, JOINS_DATA=str(data), JOINS_WORK=str(work), PYTHONDONTWRITEBYTECODE="1", **({"JOINS_BASE": str(base)} if base else {}))
    if base:
        env.setdefault("OMP_NUM_THREADS", "1")  # many tiny predictions: on a busy computer several threads mostly wait for each other
    for s in todo:
        name = s + tag * (s not in FIRST)
        if name in have:
            continue
        print("  running", s, "(old data)" if not base else "", flush=True)
        r = subprocess.run([sys.executable, *s.split()], cwd=C.ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        with open(work / "steps.log", "a", encoding="utf8") as f:
            f.write(f"== {s}\n{r.stdout}\n")
        if r.returncode:
            sys.exit(f"{s} failed:\n" + "\n".join(r.stdout.splitlines()[-15:]))
        have.append(name)
        done.write_text(json.dumps(have))


def prepare(folder, add, to, snapshot):
    """The snapshot with the new pieces -> folder. Returns {reason: number dropped}."""
    old = json.loads(snapshot)
    pieces, pairs, drop = A.merge(old, add)
    lists = {half: set((C.ROOT / "splits" / f"{name}-sha256.txt").read_text().split()) for half, name in (("test", "heldout"), ("dev", "tuning"))}
    # the held-out list also names pieces that are not in the snapshot: a new piece may have its half already
    frozen = {f["_id"]: half for f in pieces for half, ids in lists.items() if hashlib.sha256(f["_id"].encode()).hexdigest()[:10] in ids}
    folder.mkdir(parents=True, exist_ok=True)
    cdli = V.DATA / "cdli"
    ids, lost = A.merge_cdli(cdli, add, folder / "cdli") if (cdli / "cdli_cat.csv").is_file() else ([], {})
    roles = json.loads((V.DATA / "roles.json").read_text(encoding="utf8")) if (V.DATA / "roles.json").is_file() else {}
    roles |= {f["_id"]: frozen.get(f["_id"], "dev" if to == "train" else "test") for f in pieces}
    for name, x in (
        ("fragments.json", old + pieces),
        ("roles.json", roles),
        ("added.json", dict(pieces=[f["_id"] for f in pieces], pairs=pairs, cdli=ids, frozen=frozen, dropped=drop | lost)),
    ):
        (folder / name).write_text(json.dumps(x, ensure_ascii=False), encoding="utf8")


# ---------- numbers ----------
def cases(spec, path):
    """The rows of a measure: (values, groups), for `auc` a pair of them. The same choice of rows as verify.count."""
    if len(path.read_text(encoding="utf8").splitlines()) < 2:
        t, n = {}, 0
    else:
        t = V.table(path)
        n = len(next(iter(t.values())))
    if not n:
        z = np.zeros(0), np.zeros(0, str)
        return (z, z) if spec["kind"] == "auc" else z
    keep = np.ones(n, bool)
    for k, want in spec.get("where", {}).items():
        keep &= np.isin(np.array(t[k], object), want if isinstance(want, list) else [want])
    g = np.array(t["group"])
    if spec["kind"] == "auc":
        K, x = np.array(t["kind"], object), V.col(t, spec["column"]) * (-1 if spec.get("higher") else 1)
        return tuple((x[m], g[m]) for z in ("positive", "negative") for m in [keep & np.isin(K, spec[z]) & np.isfinite(x)])
    f = dict(
        top=lambda: V.hits(t, spec["column"], spec["top"]),
        top_gain=lambda: V.hits(t, spec["column"], spec["top"]) - V.hits(t, spec["over"], spec["top"]),
        mean=lambda: V.col(t, spec["column"]),
        mean_gain=lambda: V.col(t, spec["column"]) - V.col(t, spec["over"]),
    )[spec["kind"]]
    x = f()
    keep &= np.isfinite(x)
    return x[keep], g[keep]


PLAIN = ("calibration",)  # a table of bins: no tablets in it, so no interval


def size(spec, path):
    """[rows, tablets] behind one number."""
    if spec["kind"] in PLAIN:
        return None
    c = cases(spec, path)
    c = (np.concatenate([c[0][0], c[1][0]]), np.concatenate([c[0][1], c[1][1]])) if spec["kind"] == "auc" else c
    return [len(c[0]), len(set(c[1]))]


def number(spec, path):
    """[value, low, high], or three times None if there is nothing to count."""
    if spec["kind"] in PLAIN:
        few = len(path.read_text(encoding="utf8").splitlines()) < 2
    else:
        c = cases(spec, path)
        few = not (min(len(c[0][0]), len(c[1][0])) if spec["kind"] == "auc" else len(c[0]))
        if spec.get("bins") and not few:  # verify.count needs five of each kind in a class of size
            few = min(len(c[0][0]), len(c[1][0])) < 60
    if few:
        return [None] * 3
    try:
        return [None if v is None else round(v, 3) for v in V.count(spec, path)]
    except ZeroDivisionError:  # no class of size holds five pairs of each kind
        return [None] * 3


def draws(spec, c, names, W):
    """The measure in every draw of whole tablets. names: all tablets, W: how often each one is drawn."""
    at = lambda g: np.searchsorted(names, g)
    with np.errstate(invalid="ignore", divide="ignore"):
        if spec["kind"] == "auc":
            (x, a), (y, b) = c
            w, v = W[:, at(a)], W[:, at(b)]
            m = (x[:, None] < y[None]) + 0.5 * (x[:, None] == y[None])
            return np.einsum("bi,ij,bj->b", w, m, v, optimize=True) / (w.sum(1) * v.sum(1))
        x, g = c
        return W @ np.bincount(at(g), x, len(names)) / (W @ np.bincount(at(g), minlength=len(names)))


def change(spec, now, before, same_tablets=True):
    """[difference, low, high]. With the same tablets on both sides they are drawn together, otherwise each side by itself."""
    a, b = number(spec, now), number(spec, before)
    if a[0] is None or b[0] is None:
        return [None] * 3
    if spec["kind"] in PLAIN or "bins" in spec:
        return [round(a[0] - b[0], 3), None, None]
    rng, D, c = np.random.default_rng(0), [], [cases(spec, p) for p in (now, before)]
    tab = [np.unique(np.concatenate([z[1] for z in x]) if spec["kind"] == "auc" else x[1]) for x in c]
    draw = lambda n: rng.multinomial(len(n), np.full(len(n), 1 / len(n)), V.DRAWS).astype(float)
    if same_tablets:
        names = np.union1d(*tab)
        W = draw(names)
        D = [draws(spec, x, names, W) for x in c]
    else:
        D = [draws(spec, x, n, draw(n)) for x, n in zip(c, tab)]
    value = lambda x: V.auc(x[0][0], x[1][0]) if spec["kind"] == "auc" else x[0].mean()
    return [round(float(v), 3) for v in (value(c[0]) - value(c[1]), *V.interval(D[0] - D[1]))]


# ---------- words ----------
def show_plan(i, card, add, to, plan, drop):
    p = plan[SAME_RUN.get(i, i)]
    two = lambda a, b: num(a) if a == b else f"{num(a)} -> {num(b)}"
    pair = lambda a, b: f"{two(a['cases'], b['cases'])} {p['unit']} on {two(a['tablets'], b['tablets'])} tablets"
    L = [f"{i} with added material: {add.meta['name']}, version {add.meta['version']}, for {to}", f"  {SAY[to]}", "", "  What changes (old -> now)"]
    L.append(f"    searched:         {two(p['searched']['before'], p['searched']['now'])} {p['collection']}" + (" (the check keeps the old collection)" if to == "train" else ""))
    L.append("    to learn from:    " + (pair(p["train_before"], p["train_now"]) if p["train_before"] else "nothing, this test learns nothing"))
    L.append("    old check:        " + pair(p["check_before"], p["check_now"]) + (", all used before" if i != "K2" else ", the tuning half"))
    if p["new"] and to == "test":
        L.append(f"    new check:        {num(p['new']['cases'])} {p['unit']} on {num(p['new']['tablets'])} tablets never used here"
                 + (f" ({p['new']['joins']} joins, {p['new']['copies']} copies named by scholars)" if "copies" in p["new"] else ""))
    if p["left"]:
        L.append(f"    left out:         {p['left']} old cases, because new material ties their tablet to one in the other half")
    L.append("  Dropped: " + ("; ".join(f"{n} {k}" for k, n in sorted(drop.items())) or "nothing"))
    return "\n".join(L)


def nothing_new(to, p):
    if to != "search" and not (p["new"] or {}).get("cases"):
        return f"  STOP: no usable new case for --to {to}. The reasons are in the line 'Dropped'. Nothing was counted."
    if to == "test" and not p["new"].get("copies", 1) * p["new"].get("joins", 1):
        return "  STOP: K2 compares joins with copies named by scholars, and one of the two is missing among the new pairs. Nothing was counted."
    if to == "search" and p["searched"]["before"] == p["searched"]["now"]:
        return "  STOP: the collection does not grow. Nothing was counted."


def show_result(i, card, d):
    L, last = [], "new" if d["to"] == "test" else "old_now"
    label = lambda k: card["metrics"][k]["label"]["en"]
    n = lambda q, k: f" ({num(d['sizes_of_numbers'][q][k][0])} on {num(d['sizes_of_numbers'][q][k][1])})" if d["sizes_of_numbers"][q].get(k) else ""
    if d["to"] == "test":
        L.append("  New tablets, frozen program (in brackets: cases on tablets)")
        L += [f"    {label(k)}: {V.fmt(v)}{n('new', k)}; published {V.fmt(d['published'][k])}; difference from the old tablets {V.fmt(d['new_minus_old'][k])}" for k, v in d["numbers"]["new"].items()]
    L.append("  Old tablets, " + ("old program -> program with more training" if d["to"] == "train" else "old collection -> larger collection, the same program"))
    L += [f"    {label(k)}: {V.fmt(b)} -> {V.fmt(d['numbers']['old_now'][k])}{n('old_now', k)}; change {V.fmt(d['change'][k])}" for k, b in d["numbers"]["old_before"].items()]
    got = d["numbers"][last]
    L.append(f"  Rule of the card on the {'new' if last == 'new' else 'old'} tablets")
    L += ["    " + V.rule_text(c, card, got) for part in ("success", "controls", "failure") for c in card["rule"][part]]
    L.append(f"  VERDICT BY THE RULE: {d['verdict']}. Published: {card['verdict']}, by the rule {d['published_verdict']}. The published result is not changed.")
    return "\n".join(L + ["  " + x for x in lessons(i, card, d)])


def lessons(i, card, d):
    """What this run shows, and what it does not."""
    m, out = card["plan"]["measure"], []
    v, lo, hi = d["change"][m]
    if d["to"] == "test":
        lo, hi = d["numbers"]["new"][m][1:]
        if d["numbers"]["new"][m][0] is None:
            return ["The new tablets have no case for the deciding number, so they say nothing about the verdict."]
        out.append("Some of these tablets were tested before, so this is no independent check." if d["tested_before"] else "This is an independent check: no new tablet was used to learn or to choose settings here.")
        if lo is not None and 2.8 * (hi - lo) / 3.92 > card["plan"]["smallest_effect"]:
            out.append(f"It is a small one: it finds a true effect of {2.8 * (hi - lo) / 3.92:.2f} in 4 cases of 5, and {card['plan']['smallest_effect']} would matter.")
        return out
    if lo is not None:
        out.append(f"{label_en(card, m)}: " + ("went up." if lo > 0 else "went down." if hi < 0 else "no change that this check can tell from chance."))
    out.append("The old check was used before, so this is not a new proof, whatever the verdict.")
    if d["run"] > 1:
        out.append(f"This is run {d['run']} of {i} on the old check with added material. Do not pick the best one: name them all.")
    return out


label_en = lambda card, k: card["metrics"][k]["label"]["en"]


# ---------- the whole thing ----------
def cannot(i, card, to):
    """Why this card cannot be counted with added material, or None."""
    if to in A.SUPPORT.get(i, ()):
        return None
    why = A.NOT_HERE.get((i, to)) or A.NOT_HERE.get(i)
    if why:
        return f"{i} cannot take new material for --to {to} yet: {why}"
    return f"{i} cannot be counted again from the open data ({C.STATUS[card['status']]}). It needs: {V.needs(card)}. {card['full']['note']['en']}"


def tested(work):
    """What a test on new tablets has used up: the new pieces and those of the new pairs, as the first 10 hex digits of the sha256 of their numbers."""
    a = json.loads((work / "data" / "added.json").read_text(encoding="utf8"))
    return sorted({hashlib.sha256(i.encode()).hexdigest()[:10] for i in [*a["pieces"], *a["cdli"], *(x for p in a["pairs"] for x in (p["a"], p["b"]))]})


def write(path, d):
    path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf8")


def run(i, card, folder, to, by, plan_only=False):
    t = time.time()
    if why := cannot(i, card, to):
        sys.exit(why)
    add = A.Addition(folder)
    if add.problems:
        sys.exit("The added material is not ready:\n  " + "\n  ".join(add.problems))
    if not any((add.folder / n).is_file() for n in A.READS[i]):
        sys.exit(f"{i} reads {' or '.join(A.READS[i])}, and the folder has neither")
    if lack := V.missing(card):
        sys.exit("Cannot be counted here yet. Missing:\n  " + "\n  ".join(lack))
    snapshot = (V.DATA / V.SNAPSHOT).read_bytes()
    md5 = {V.SNAPSHOT: hashlib.md5(snapshot).hexdigest()} | {f: A.md5(V.DATA / f) for f in card["needs"].get("files", {})}
    want = {d["md5"] for d in card["made_with"]["data"]}
    trial = not set(md5.values()) <= want  # a sample or made-up tablets: useful to try the path, no result
    family = SAME_RUN.get(i, i)
    own = {"src/added.py"}  # it does not touch the run on the old data
    code = [str(p.relative_to(C.ROOT)) for p in sorted((C.ROOT / "src").glob("*.[pc]*")) if p.suffix in (".py", ".c")]
    base = V.WORK / "reruns" / f"_old-{digest(md5[V.SNAPSHOT], C.digest([c for c in code if c not in own]))}"
    texts = "".join(v for k, v in md5.items() if k != V.SNAPSHOT)
    work = V.WORK / "reruns" / f"{add.meta['name']}-{add.meta['version']}-{to}-{family}-{digest(add.key(), base.name, texts, C.digest(['src/added.py', 'tools/addition.py']))}"
    steps(BASE[family], V.DATA, base, tag=f" {digest(texts)}" if texts else "")
    if not (work / "done.json").is_file():
        shutil.rmtree(work, ignore_errors=True)
        prepare(work / "data", add, to, snapshot)
    steps([s.format(to=to) for s in PLAN[family]], work / "data", work, base)
    plan = json.loads((work / "plan.json").read_text())
    drop = json.loads((work / "data" / "added.json").read_text())["dropped"] | (plan["dropped"] if family in ("T7", "K2") else {})
    print(show_plan(i, card, add, to, plan, drop), flush=True)
    if trial:
        print("  TRIAL: these are not the open data named in the card. The numbers mean nothing and are kept out of hypotheses/.")
    p = plan[family]
    if stop := nothing_new(to, p):
        return print(stop)
    if plan_only:
        return print("  Only the plan was asked for. Nothing was counted.")
    earlier = [] if trial else C.reruns(i)
    d = dict(
        kind="added material", date=str(date.today()), at=datetime.now().strftime("%H:%M:%S"), by=by, result="started", to=to, addition=add.about(),
        base=md5, sizes=p, dropped=drop, run=1 + sum(r["to"] != "test" for r in earlier) if to != "test" else 1 + sum(r["to"] == "test" for r in earlier),
        rule=card["rule"], rule_sha256=C.rule_hash(card), published=C.numbers(card), published_verdict=C.verdict(card),
        commit=(C.git("rev-parse", "HEAD") or "unknown").strip() + " with local changes" * bool(C.git("status", "--porcelain", "--", "src", "verify.py", "tools", f"hypotheses/{i}/card.json")),
        code_sha256=C.digest(code), programs=dict(Python=platform.python_version(), **{k: importlib.metadata.version(k) for k in ("numpy", "scipy", "scikit-learn")}),
    )  # fmt: skip
    if to == "test":
        d["tested"] = tested(work)
        d["tested_before"] = len(set(d["tested"]) & {x for r in earlier if r["to"] == "test" for x in r["tested"]})
        if d["tested_before"]:
            print(f"  {d['tested_before']} of these pieces were tested before: this is no second independent check. Put only the newer ones into a folder of their own.")
    if trial:
        path = work / f"{i}.json"
    else:
        n, stem = 1, f"{d['date']}-{by.lower()}-added-{add.meta['name']}-{to}"
        (C.CARDS / i / "checks").mkdir(exist_ok=True)
        while (path := C.CARDS / i / "checks" / f"{stem}{f'-{n}' if n > 1 else ''}.json").exists():
            n += 1
    write(path, d)
    print(f"  This run is recorded in {os.path.relpath(path, C.ROOT)}, whatever comes out.", flush=True)
    steps(COUNT[family](to), work / "data", work, base)
    result(i, card, d, work, base)
    d["seconds"] = round(time.time() - t, 1)
    write(path, d)
    print("\n" + show_result(i, card, d) + "\n  TRIAL: nothing follows from these numbers." * trial)
    return d


def result(i, card, d, work, base):
    """Fills in the numbers, their differences and the verdict."""
    spec = {k: m["compute"] for k, m in card["metrics"].items() if m.get("compute")}
    parts = {"old_before": "old-before", "old_now": "old-now"} | ({"new": "new"} if d["to"] == "test" else {})

    def file(q, k):
        owner, name = spec[k]["file"].split("/") if "/" in spec[k]["file"] else (i, spec[k]["file"])
        return work / "out" / parts[q] / (f"{owner}.csv" if name == "data.csv" else f"{owner}-{name}")

    d["numbers"] = {q: {k: number(s, file(q, k)) for k, s in spec.items()} for q in parts}
    d["sizes_of_numbers"] = {q: {k: size(s, file(q, k)) for k, s in spec.items()} for q in parts}
    d["change"] = {k: change(s, file("old_now", k), file("old_before", k)) for k, s in spec.items()}
    if d["to"] == "test":
        d["new_minus_old"] = {k: change(s, file("new", k), file("old_now", k), same_tablets=False) for k, s in spec.items()}
    decides = d["numbers"]["new" if d["to"] == "test" else "old_now"]
    d["verdict"] = C.verdict(card, {k: [None] * 3 for k in card["metrics"]} | decides)
    d["independent"] = d["to"] == "test" and decides[card["plan"]["measure"]][0] is not None and not d["tested_before"]
    m = MODEL.get(SAME_RUN.get(i, i))
    d["model_md5"] = m and {"before": A.md5(base / m), "now": A.md5((work if d["to"] == "train" else base) / m)}
    d["tables_md5"] = {str(p.relative_to(work / "out")): A.md5(p) for p in sorted((work / "out").glob("*/*.csv"))}
    d["result"] = "done"
