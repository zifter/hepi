"""Counts a hypothesis again with added material: verify.py ID --add FOLDER --to train|test|search.

Says first what changes, then counts, then applies the rule of the card. The published result stays; every count is written to hypotheses/<ID>/checks/
before its numbers are known, so that a run cannot be left out because of its outcome. The counting itself is in src/added.py.
Both sides are read with the parser of the card (full.parser), the old one if it names none: its program and its numbers were made with it."""

import csv, hashlib, importlib.metadata, json, os, pickle, platform, shutil, subprocess, sys, time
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
PLAN = {k: ["src/parse.py", "src/added.py labels {to}"] + ["src/added.py ties {to}", "src/manuscripts.py", "src/added.py texts {to}", f"src/added.py plan-{n} {{to}}"] * bool(n) for k, n in (("T7", ""), ("K2", ""), ("I1", "identify"), ("G1", "gaps"))}
COUNT = {
    "T7": lambda to: LINES + ["src/feats.py added"] * (to != "search") + ["src/feats.py test", f"src/added.py before {to}"] * (to != "train") + [f"src/added.py search {to}"],
    "K2": lambda to: [f"src/added.py copies {to}"],
    "I1": lambda to: [f"src/added.py identify {to}"],
    "G1": lambda to: [f"src/added.py gaps {to}"],
}
SAME_RUN = {"K1": "T7"}
MODEL = {"T7": "model.pkl", "I1": "identify-model.pkl", "G1": "fill-model.pkl"}
SAY = {
    "train": "New cases only to learn from. The check is the old one, and it was used before: this shows what more training does, it is not a new proof.",
    "test": "The program and its settings are frozen. Enough new tablets count as an independent check if no match with old or tested ones is found; the old ones are shown apart and never mixed in.",
    "search": "Only the collection grows; the program is frozen, and both sides of the comparison are counted again. The check is the old one, used before.",
}
CONTENT = {  # md5 of an open file -> checksum of what it says, so that a space more or less does not make it another file
    "71538e2d86c8ba6d47f499892bb3e5d3": "e80d5cf0d8228aae27c1dab7bcb90a110bcbc8aede18cdf75cde2f1ebfc6cc91",  # the eBL snapshot
    "4e650930b429f9127780201632ddc5aa": "d6b55adbf967d5ef34638fa2341ba73ab3c32774211f7e1b6655cda6c1f5faee",  # the CDLI catalogue
    "ca59106f3e6626f478cb4e1ad6c23846": "2e3b8d2c25a3af6e33c38622ff1acc6a5c8e2e0634856fa8c950b6876cd055be",  # the CDLI texts
}
num = lambda n: f"{n:,}"
sha = lambda i: hashlib.sha256(i.encode()).hexdigest()


# ---------- which data are these ----------
def content(raw):
    """Checksum of the records or lines in their order, whatever the spaces between them."""
    h = hashlib.sha256()
    try:
        parts = [json.dumps(f, sort_keys=True, ensure_ascii=False) for f in json.loads(raw)]
    except ValueError:
        parts = (l for l in (b" ".join(x.split()).decode("utf8", "replace") for x in raw.split(b"\n")) if l)
    for x in parts:
        h.update(x.encode() + b"\n")
    return h.hexdigest()


def open_data(card, snapshot):
    """({file: md5}, trial). trial: '' for the data that the card names, 'real pieces' for other data with pieces of the snapshot, else 'made up'.
    A file with the same content gets the md5 of the published one."""
    want, md5, same = [d["md5"] for d in card["made_with"]["data"]], {}, True
    for f in [V.SNAPSHOT, *card["needs"].get("files", {})]:
        raw = snapshot if f == V.SNAPSHOT else (V.DATA / f).read_bytes()
        md5[f] = hashlib.md5(raw).hexdigest()
        if md5[f] not in want:
            c = content(raw)
            md5[f] = next((m for m in want if CONTENT.get(m) == c), md5[f])
            same &= md5[f] in want
    if same:
        return md5, ""
    lists = set().union(*((C.ROOT / "splits" / f"{n}-sha256.txt").read_text().split() for n in ("heldout", "tuning")))
    return md5, "real pieces" if any(sha(f["_id"])[:10] in lists for f in json.loads(snapshot)) else "made up"


# ---------- running ----------
def digest(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
        h.update(b"\0")
    return h.hexdigest()[:10]


def steps(todo, data, work, base=None, tag="", parser="old"):
    """Runs what this folder has not finished yet."""
    work.mkdir(parents=True, exist_ok=True)
    done = work / "done.json"
    have = json.loads(done.read_text()) if done.is_file() else []
    env = dict(os.environ, JOINS_DATA=str(data), JOINS_WORK=str(work), JOINS_PARSER=parser, PYTHONDONTWRITEBYTECODE="1", **({"JOINS_BASE": str(base), "JOINS_OLD": str(V.DATA)} if base else {}))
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
    pieces, pairs, drop, rest = A.merge(old, add)
    lists = {half: set((C.ROOT / "splits" / f"{name}-sha256.txt").read_text().split()) for half, name in (("test", "heldout"), ("dev", "tuning"))}
    # the held-out list also names pieces that are not in the snapshot: a new piece may have its half already
    frozen = {f["_id"]: half for f in pieces for half, ids in lists.items() if sha(f["_id"])[:10] in ids}
    folder.mkdir(parents=True, exist_ok=True)
    cdli = V.DATA / "cdli"
    ids, lost, links = A.merge_cdli(cdli, add, folder / "cdli") if (cdli / "cdli_cat.csv").is_file() else ([], {}, [])
    name = {k: f["_id"] for f in old + pieces for k in A.numbers(f["accession"]) | {A.known.key(f["_id"])}}
    rest["ties"] += [[i, name.get(k, k)] for i, k in links]
    rest["names"] += sorted(set().union(*(A.numbers(r["museum_no"]) | A.numbers(r["accession_no"]) | {A.known.key(i)} for i in ids for r in [add.tablets[i][0]])))
    roles = json.loads((V.DATA / "roles.json").read_text(encoding="utf8")) if (V.DATA / "roles.json").is_file() else {}
    roles |= {f["_id"]: frozen.get(f["_id"], "dev" if to == "train" else "test") for f in pieces}
    for name, x in (
        ("fragments.json", old + pieces),
        ("roles.json", roles),
        ("added.json", dict(pieces=[f["_id"] for f in pieces], pairs=pairs, cdli=ids, frozen=frozen, dropped=drop | lost, **rest)),
    ):
        (folder / name).write_text(json.dumps(x, ensure_ascii=False), encoding="utf8")


# ---------- numbers ----------
def cases(spec, path, which=False):
    """The rows of a measure: (values, groups), for `auc` a pair of them. The same choice of rows as verify.count. which: only the numbers of the rows."""
    if len(path.read_text(encoding="utf8").splitlines()) < 2:
        t, n = {}, 0
    else:
        t = V.table(path)
        n = len(next(iter(t.values())))
    if not n:
        z = np.zeros(0), np.zeros(0, str)
        if which:
            return []
        return (z, z) if spec["kind"] == "auc" else z
    keep = np.ones(n, bool)
    for k, want in spec.get("where", {}).items():
        keep &= np.isin(np.array(t[k], object), want if isinstance(want, list) else [want])
    g = np.array(t["group"])
    if spec["kind"] == "auc":
        K, x = np.array(t["kind"], object), V.col(t, spec["column"]) * (-1 if spec.get("higher") else 1)
        m = [keep & np.isin(K, spec[z]) & np.isfinite(x) for z in ("positive", "negative")]
        return np.where(m[0] | m[1])[0].tolist() if which else tuple((x[z], g[z]) for z in m)
    f = dict(
        top=lambda: V.hits(t, spec["column"], spec["top"]),
        top_gain=lambda: V.hits(t, spec["column"], spec["top"]) - V.hits(t, spec["over"], spec["top"]),
        mean=lambda: V.col(t, spec["column"]),
        mean_gain=lambda: V.col(t, spec["column"]) - V.col(t, spec["over"]),
    )[spec["kind"]]
    x = f()
    keep &= np.isfinite(x)
    return np.where(keep)[0].tolist() if which else (x[keep], g[keep])


def questions(path):
    """The number of the question behind every row. Both tables of the old check have the same questions in the same order, but for the answers of which
    G1 is sure: there the table of all questions says which they are."""
    if path.name == "G1-answers.csv":
        with open(path.with_name("G1-sure.csv"), encoding="utf8", newline="") as f:
            return [n for n, r in enumerate(csv.DictReader(f)) if r["sure"] == "1"]
    return range(len(path.read_text(encoding="utf8").splitlines()) - 1)


def shared(spec, now, before, name):
    """The tables behind one number with only those questions that count on both sides; written into the folder `name` if anything must go."""
    if spec["kind"] in PLAIN:
        return now, before
    at = [{questions(p)[r]: r for r in cases(spec, p, True)} for p in (now, before)]
    both = sorted(at[0].keys() & at[1].keys())
    if len(both) == len(at[0]) == len(at[1]):
        return now, before
    out, groups = [], []
    for side, p, rows in zip(("now", "before"), (now, before), at):
        with open(p, encoding="utf8", newline="") as f:
            table = list(csv.reader(f))
        table = [table[0]] + [table[1 + rows[q]] for q in both]
        groups.append([r[0] for r in table])
        q = name.parent / f"{name.name}-{side}.csv"
        q.parent.mkdir(exist_ok=True)
        with open(q, "w", encoding="utf8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(table)
        out.append(q)
    if groups[0] != groups[1]:
        sys.exit(f"{now.name}: the old questions do not stand in the same order before and now")
    return out


PLAIN = ("calibration",)  # a table of bins: no tablets in it, so no interval


def size(spec, path):
    """[rows, tablets] behind one number. If it compares two kinds of pairs also the tablets of each kind: one tablet on one side is one case, however
    many stand on the other. group_b: the tablet of the second piece; thirty copies of one tablet are one case too."""
    if spec["kind"] in PLAIN:
        return None
    if spec["kind"] != "auc":
        c = cases(spec, path)
        return [len(c[0]), len(set(c[1]))]
    rows = cases(spec, path, True)
    if not rows:
        return [0] * 4
    t = V.table(path)
    out = [len(rows), len({t["group"][r] for r in rows})]
    for z in ("positive", "negative"):
        side = [r for r in rows if t["kind"][r] in ([spec[z]] if isinstance(spec[z], str) else spec[z])]
        out.append(min(len({t[g][r] for r in side}) for g in ("group", "group_b") if g in t))
    return out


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
def show_plan(i, card, add, to, plan, drop, short):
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
    if short := p.get("short", short):
        L.append(f"  Not compared by text: {short} new pieces have fewer than {A.LEAST} rows of three signs. If one of them is an old piece under another number, only you can know.")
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
    on = lambda q, k: ("{:,} on {:,}" + ", of the two kinds on {:,} and {:,}" * (len(d["sizes_of_numbers"][q][k]) > 2)).format(*d["sizes_of_numbers"][q][k])

    def n(q, k):
        if not d["sizes_of_numbers"][q].get(k):
            return ""
        sides = {on(x, k) for x in ("old_before", "old_now", "common")} if q == "common" else ()
        return f" ({on(q, k)})" if len(sides) < 2 else f" (compared on the same {on(q, k)}; before {on('old_before', k)}, now {on('old_now', k)})"
    if d["to"] == "test":
        L.append("  New tablets, frozen program (in brackets: cases on tablets)")
        L += [f"    {label(k)}: {V.fmt(v)}{n('new', k)}; published {V.fmt(d['published'][k])}; difference from the old tablets {V.fmt(d['new_minus_old'][k])}" for k, v in d["numbers"]["new"].items()]
    L.append("  Old tablets, " + ("old program -> program with more training" if d["to"] == "train" else "old collection -> larger collection, the same program"))
    L += [f"    {label(k)}: {V.fmt(b)} -> {V.fmt(d['numbers']['old_now'][k])}{n('common', k)}; change {V.fmt(d['change'][k])}" for k, b in d["numbers"]["old_before"].items()]
    got = d["numbers"][last]
    if d["to"] == "test" and not C.enough(card, d):
        L.append(f"  Too few new tablets for a verdict: at least {C.FEWEST} are needed behind every number that decides.")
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
        if not C.enough(card, d):
            return [f"This proves nothing: a verdict needs at least {C.FEWEST} new tablets."]
        out.append("This was no whole run on the open data, so it is no independent check." if d.get("trial") else "Some of these tablets were tested before, so this is no independent check." if d["tested_before"] else "Nobody can tell here whether these tablets were tested before, so this is no independent check." if d.get("tested_unknown") else "No match with old or tested tablets was found, by number or by text; this is what 'independent' means here. Short, changed or cut texts can be missed, so a person should check where the tablets come from.")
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
    why = A.NOT_HERE.get((i, to)) or A.NOT_HERE.get(i) or card["full"].get("no_new_material")
    if why:
        return f"{i} cannot take new material for --to {to} yet: {why}"
    return f"{i} cannot be counted again from the open data ({C.STATUS[card['status']]}). It needs: {V.needs(card)}. {card['full']['note']['en']}"


def used_up(work, plan):
    """What a test on new tablets uses up: {numbers, texts}. numbers: checksums of the numbers of every piece of the tested tablets, of all new pieces and of
    the stated pairs, dropped or not; old pieces outside the tested tablets are left out. texts: their rows of three signs, to know them under other numbers."""
    a, G = (json.loads(p.read_text(encoding="utf8")) for p in (work / "data" / "added.json", work / "groups.json"))
    old = {A.known.key(i) for i in G["root"]} - {A.known.key(i) for i in a["pieces"]}
    members, texts = {*G["members"], *plan.get("members", ())}, {}
    for f in json.loads((work / "data" / V.SNAPSHOT).read_text(encoding="utf8")):
        if f["_id"] in members:
            texts[sha(A.known.key(f["_id"]))] = A.triples(l.split() for l in f["signs"].split("\n"))
    if plan.get("members"):  # I1, G1: also the tablets of CDLI, and of eBL what survives
        with open(work / "manuscripts.pkl", "rb") as f:
            D = pickle.load(f)
        name = {n: x for x, n in D["voc"].items()}
        for r in D["R"]:
            if r["id"] in members:
                texts[sha(A.known.key(r["id"])) + "-surviving"] = A.triples([name.get(x, "X") for x in l[0].tolist()] for l in r["L"])
    numbers = {sha(k) for k in set(a["names"]) - old | set(map(A.known.key, members))}
    return dict(numbers=sorted(numbers), texts={k: sorted(map(list, t)) for k, t in sorted(texts.items()) if len(t) >= A.LEAST})


def tested_before(mine):
    """(how many of these pieces and numbers were in an earlier test of ANY card, by number or by text, how many earlier tests cannot be compared because
    their list is not here)"""
    hits, texts, unknown = set(), [], 0
    for i in sorted(p.parent.name for p in C.CARDS.glob("*/checks")):
        for stem, r in C.recorded(i, C.CARDS, names=True):
            if r.get("kind") == C.ADDED and r["to"] == "test":
                p = V.WORK / "tested" / f"{i}-{stem}.json"
                was = json.loads(p.read_text(encoding="utf8")) if p.is_file() else dict(numbers=[], texts={})
                unknown += summary(was) != r["tested"]
                hits |= set(was["numbers"]) & set(mine["numbers"])
                texts += [("before " + k, set(map(tuple, t))) for k, t in was["texts"].items()]
    alike = A.nearest({k: set(map(tuple, t)) for k, t in mine["texts"].items()}, texts)
    return len(hits | {k.removesuffix("-surviving") for k in alike}), unknown


# all that a public record says about them; the checksum covers the texts too, so a list without them is noticed
summary = lambda x: dict(count=len(x["numbers"]), sha256=sha(json.dumps(x, sort_keys=True, ensure_ascii=False)))


def write(path, d):
    path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf8")


def run(i, card, folder, to, by, plan_only=False):
    t = time.time()
    if not plan_only and not C.ACCOUNT.fullmatch(by or ""):
        sys.exit(f"--by: '{by}' is no GitHub account name (letters, digits and hyphens, at most 39)")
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
    md5, trial = open_data(card, snapshot)
    family = SAME_RUN.get(i, i)
    own = {"src/added.py"}  # it does not touch the run on the old data
    code = [str(p.relative_to(C.ROOT)) for p in sorted((C.ROOT / "src").glob("*.[pc]*")) if p.suffix in (".py", ".c")]
    parser = C.parser(card)
    base = V.WORK / "reruns" / f"_old-{digest(parser, md5[V.SNAPSHOT], C.digest([c for c in code if c not in own]))}"
    texts = "".join(v for k, v in md5.items() if k != V.SNAPSHOT)
    work = V.WORK / "reruns" / f"{add.meta['name']}-{add.meta['version']}-{to}-{family}-{digest(add.key(), base.name, texts, C.digest(['src/added.py', 'tools/addition.py', 'tools/rerun.py', 'known.py']))}"
    steps(BASE[family], V.DATA, base, tag=f" {digest(texts)}" if texts else "", parser=parser)
    if not (work / "done.json").is_file():
        shutil.rmtree(work, ignore_errors=True)
        prepare(work / "data", add, to, snapshot)
    steps([s.format(to=to) for s in PLAN[family]], work / "data", work, base, parser=parser)
    plan = json.loads((work / "plan.json").read_text())
    info, p = json.loads((work / "data" / "added.json").read_text()), plan[family]
    drop = info["dropped"] | (plan["dropped"] if family in ("T7", "K2") else p["dropped"])
    print(show_plan(i, card, add, to, plan, drop, info["short"]), flush=True)
    if trial == "made up":
        print("  TRIAL: these are not the open data named in the card. The numbers mean nothing and are kept out of hypotheses/.")
    elif trial:
        print("  TRIAL on a part of the open data, or on a changed copy: it is recorded all the same, because it shows numbers of real tablets. It is no check.")
    if stop := nothing_new(to, p):
        return print(stop)
    if plan_only:
        return print("  Only the plan was asked for. Nothing was counted.")
    earlier = [] if trial == "made up" else C.reruns(i, C.CARDS)
    d = dict(
        kind="added material", date=str(date.today()), at=datetime.now().strftime("%H:%M:%S"), by=by, result="started", to=to, addition=add.about(),
        base=md5, sizes={k: v for k, v in p.items() if k not in ("dropped", "members", "short")}, dropped=drop, run=1 + sum(r["to"] != "test" for r in earlier) if to != "test" else 1 + sum(r["to"] == "test" for r in earlier),
        rule=card["rule"], rule_sha256=C.rule_hash(card), published=C.numbers(card), published_verdict=C.verdict(card),
        commit=(C.git("rev-parse", "HEAD") or "unknown").strip() + " with local changes" * bool(C.git("status", "--porcelain", "--", "src", "verify.py", "tools", f"hypotheses/{i}/card.json")),
        code_sha256=C.digest(code), programs=dict(Python=platform.python_version(), **{k: importlib.metadata.version(k) for k in ("numpy", "scipy", "scikit-learn")}),
    )  # fmt: skip
    if trial:
        d["trial"] = True
    if to == "test":
        mine = used_up(work, p)
        d["tested"] = summary(mine)
        d["tested_before"], d["tested_unknown"] = (0, 0) if trial == "made up" else tested_before(mine)
        if d["tested_before"]:
            print(f"  {d['tested_before']} of these pieces were tested before, for this card or another, under these numbers or with nearly these texts: this is no second independent check. Put only the newer tablets into a folder of their own.")
        if d["tested_unknown"]:
            print(f"  {d['tested_unknown']} earlier tests are recorded without their list of pieces in {V.WORK.name}/tested/. Ask for the lists; without them this is no independent check.")
    if trial == "made up":
        path = work / f"{i}.json"
    else:
        n, stem = 1, f"{d['date']}-{by.lower()}-added-{add.meta['name']}-{to}"
        (C.CARDS / i / "checks").mkdir(exist_ok=True)
        while (path := C.CARDS / i / "checks" / f"{stem}{f'-{n}' if n > 1 else ''}.json").exists():
            n += 1
        if to == "test":  # stays on this computer: with a short checksum anybody could find the museum numbers by trying them all
            (V.WORK / "tested").mkdir(parents=True, exist_ok=True)
            (V.WORK / "tested" / f"{i}-{path.stem}.json").write_text(json.dumps(mine, ensure_ascii=False), encoding="utf8")
    write(path, d)
    print(f"  This run is recorded in {os.path.relpath(path, C.ROOT)}, whatever comes out.", flush=True)
    steps(COUNT[family](to), work / "data", work, base, parser=parser)
    result(i, card, d, work, base)
    d["seconds"] = round(time.time() - t, 1)
    write(path, d)
    print("\n" + show_result(i, card, d) + "\n  TRIAL: nothing follows from these numbers." * bool(trial))
    return d


def result(i, card, d, work, base):
    """Fills in the numbers, their differences and the verdict."""
    spec = {k: m["compute"] for k, m in card["metrics"].items() if m.get("compute")}
    parts = {"old_before": "old-before", "old_now": "old-now"} | ({"new": "new"} if d["to"] == "test" else {})

    def file(q, k):
        owner, name = spec[k]["file"].split("/") if "/" in spec[k]["file"] else (i, spec[k]["file"])
        return work / "out" / parts[q] / (f"{owner}.csv" if name == "data.csv" else f"{owner}-{name}")

    d["sizes_of_numbers"] = {q: {k: size(s, file(q, k)) for k, s in spec.items()} for q in parts}
    pair = {k: shared(s, file("old_now", k), file("old_before", k), work / "out" / "common" / k) for k, s in spec.items()}
    d["sizes_of_numbers"]["common"] = {k: size(s, pair[k][0]) for k, s in spec.items()}
    d["numbers"] = {q: {k: number(s, pair[k][n]) for k, s in spec.items()} for n, q in ((1, "old_before"), (0, "old_now"))}
    d["change"] = {k: change(s, *pair[k]) for k, s in spec.items()}
    if d["to"] == "test":
        d["numbers"]["new"] = {k: number(s, file("new", k)) for k, s in spec.items()}
        d["new_minus_old"] = {k: change(s, file("new", k), pair[k][0], same_tablets=False) for k, s in spec.items()}
    d["verdict"], d["independent"] = C.rerun_verdict(card, d)
    m = MODEL.get(SAME_RUN.get(i, i))
    d["model_md5"] = m and {"before": A.md5(base / m), "now": A.md5((work if d["to"] == "train" else base) / m)}
    d["tables_md5"] = {str(p.relative_to(work / "out")): A.md5(p) for p in sorted((work / "out").glob("*/*.csv"))}
    d["result"] = "done"
