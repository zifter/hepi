"""T14: a language model reads a Hittite fragment and the 50 candidates that the search of T13 has found, and says which one is a piece of the same tablet.

Run the steps of T13 and K6 first, with JOINS_PARSER=old: python verify.py T13 --full, python verify.py K6 --full. Then, in the same work folder:
  hit_judge.py texts                one reading for every sign, chosen by a program -> work/hittite/judge/show.pkl
  hit_judge.py lists                items-<part>.json, what the judge may see, and key-<part>.json, the answers, which only hit_judge_table.py reads
  hit_judge.py rivals               the scores of the best variant of K6 for the same 50 candidates -> v8-<part>.json
  hit_judge.py trace                can a program that sees layout and size, but no signs, find the right piece? Must stay at or below 0.10
  hit_judge.py ask dev|test|memory|none     asks the model. COSTS TOKENS: 130, 184, 284 and 30 calls. Needs the `claude` command line tool
Nothing is asked twice: every answer is a file in work/hittite/judge/raw/. If a call fails, for example at a usage limit, nothing is saved for it and
the queue stops; the same command goes on later. `test` is refused until hit_judge_table.py stage says "go on"."""

import collections, hashlib, json, math, os, pickle, random, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from hit_read import WORK
from common import JOBS, load_parse
import hit_pieces, hit_simple, hit_strong, hit_tasks

OUT = WORK / "judge"
RAW = OUT / "raw"
TOP, CAP, SEED = 50, 5000, 20261227
DEV, MIX, NONE = 100, 30, 30  # lists of the tuning part; of these with mixed signs; lists of the test part without the right piece
PARTS, PHASES = ("dev", "test"), ("dev", "test", "memory", "none")
MODEL, EFFORT, TRIES = "claude-opus-5-6", "high", 3
SYSTEM = "You are an expert Assyriologist and Hittitologist who finds joins between cuneiform tablet fragments. Work only from the text given."
PROMPT = """Below is a QUERY fragment and {n} CANDIDATE fragments (C1..C{n}, random order), preselected by a program because they look similar to the query. They come from Hittite tablets (Hittite with Sumerian and Akkadian words). Only signs that survive on the clay are given: "…" is lost or unreadable text, "———" a ruling; damaged signs are not marked. The reading of every sign was chosen by a program, so a reading may be odd; trust the sign, not the reading. Line numbers are only counters. In all texts, lines without a surviving sign are left out, and so are lines that run over a break onto another piece; do not expect two pieces to continue each other within one line.

The question: which candidate is a piece of the SAME physical tablet as the query (touching it or not)? It is possible that NO candidate comes from the query's tablet.

Work in this order.
1. Decide what the query is: language, genre, composition if you can tell, which edge of the lines survives.
2. Pick the candidates that could come from the same tablet: same composition or same kind of text (a tablet may also hold several texts), the same orthographic habits, the same line length.
3. For each of them look for specific evidence: does its text come just before or after the query's, does it fill another column or side, do the same persons, gods, places or steps of a ritual go on?
4. Then try to refute it. The same passage preserved on both pieces means another COPY, not the same tablet (a refrain or a few signs at the break are allowed). Being of the same genre or series is weak evidence, because the program chose all candidates for similarity.

Return ONLY JSON:
{{"reason": "one or two sentences on the best candidate: shared passage, text that goes on, or repetition", "candidates": [{{"id": "C7", "p": 0.0}}, ... exactly 10 distinct candidates, best first], "p_none": 0.0}}
"p" is the probability that this candidate belongs to the query's tablet, "p_none" the probability that no candidate in the list does. Both must be calibrated: of the cases you rate 0.8, 8 in 10 should be right.
"""
MEMORY = """This is a transliteration of one fragment of a Hittite tablet ("…" is lost text, readings chosen by a program). From memory: what is its publication or inventory number (KBo, KUB, Bo ...), its CTH number, and which numbers join it (same tablet)? Give your best guesses even if unsure. Return ONLY JSON {"number": "..", "cth": "..", "joins": [".."]}

"""
SIGN, BODY = re.compile(r"[^\s\-…#]+"), re.compile(r"\d+\. ")
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf8"))
unpickle = lambda p: pickle.loads(p.read_bytes())


def write(x, p):
    p.write_text(json.dumps(x, ensure_ascii=False), encoding="utf8")


def prompt_sha():
    """Task, question about memory, model and effort in one checksum."""
    return sha(SYSTEM + PROMPT + MEMORY + MODEL + EFFORT)[:16]


# ---------- how a text is shown ----------
def dictionary(D):
    """Reading -> signs, by the corrected parser: the old one takes some readings of different signs for one."""
    import parse

    P = {}
    for k, d in enumerate(D):
        P[k] = []
        for l in d["lines"]:
            t = [[r, None, z] for r, _, z, *_ in l["toks"] if r not in ("...", "x")]
            if l["cu"] and t and abs(len(t) - len(l["cu"])) <= 8:
                P[k].append(dict(toks=t, sg=l["cu"], hint={}))
    best = {}
    for r, c in parse.learn(P)[0].C.items():  # the same choice as in hit_pieces.readings
        if not c:
            continue
        s, n = max(c.items(), key=lambda z: (z[1], z[0]))
        if s and n >= 0.5 * sum(c.values()):
            best[r] = s
        elif sum(c.values()) >= 20 and (r.isdigit() or r.isupper() and r.strip("X")):
            best[r] = (r,)
    return best


class Reader:
    """The likeliest chain of readings of a word, given its signs: P(reading | signs) * P(reading | reading before it in the word).
    It depends on the signs only, so the habits of an editor cannot show that two pieces were edited by one person."""

    def __init__(s, D, best):
        s.one, s.two, s.memo = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), {}
        for d in D:
            for l in d["lines"]:
                p = None
                for r, _, z, w, _ in l["toks"]:
                    g = best.get(r) if r != "..." and z < 2 else None
                    if not g:
                        p = None
                        continue
                    s.one[g][r] += 1
                    if p and p[1] == w:
                        s.two[p[0], g][r] += 1
                    p = r, w

    def word(s, seq):
        if seq in s.memo:
            return s.memo[seq]
        B = {None: (0.0, ())}
        for g in seq:
            c = sorted(s.one[g].items(), key=lambda z: (-z[1], z[0]))[:12]
            n, E = sum(s.one[g].values()), {}
            for r, k in c:
                E[r] = max(((v + math.log((s.two[p, g][r] + 2 * k / n) / (sum(s.two[p, g].values()) + 2)), o + (r,)) for p, (v, o) in B.items()), key=lambda z: (z[0], z[1]))
            B = E
        s.memo[seq] = max(B.values(), key=lambda z: (z[0], z[1]))[1]
        return s.memo[seq]

    def line(s, toks):
        """Lost and unreadable signs become "…". Damage is not marked: how often an editor marks it helped a program to find the right piece."""
        lost = lambda q: q[0] == "..." or q[2] >= 2 or not q[1] or "X" in q[1] or q[1] not in s.one
        out, k, last = [], 0, None
        while k < len(toks):
            w = toks[k][3]
            if lost(toks[k]):
                if out and out[-1].endswith("…"):
                    pass
                elif out and last == w:
                    out[-1] += "-…"
                else:
                    out.append("…")
                last, k = w, k + 1
                continue
            e = k
            while e < len(toks) and not lost(toks[e]) and toks[e][3] == w:
                e += 1
            t = "-".join(s.word(tuple(q[1] for q in toks[k:e])))
            if out and last == w:
                out[-1] += ("" if out[-1].endswith("…") else "-") + t
            else:
                out.append(t)
            last, k = w, e
        return " ".join(out)


def texts():
    """{fragment: [(side, text of the line, ruling)]}; a line on two fragments is empty."""
    D, P = unpickle(WORK / "docs.pkl"), load_parse(WORK)
    best = dictionary(D)
    canon, R, new = hit_pieces.canonical(D, best), Reader(D, best), {}
    for n in sorted({int(i[:5]) for i in P}):
        for k, ls in hit_pieces.pieces(D[n], best, canon).items():
            new["%05d.%d" % (n, k)] = {l["num"]: l for l in ls}
    show = {i: [(x["surf"], "" if x["shared"] else R.line(new[i.rstrip("ul")][x["num"]]["toks"]), x["rule"]) for x in ls] for i, ls in P.items()}
    (OUT / "show.pkl").write_bytes(pickle.dumps(show))
    print("fragments", len(show), "readings", len(best))


def render(rows):
    """Lines without a surviving sign are dropped for everybody: that is what lines shared by two joined pieces look like, and they give the join away.
    Lines are numbered anew, names of sides are hidden."""
    out, side, n = [], None, 0
    for s, t, rule in rows:
        if t and t != "…":
            if s != side:
                out += ["(new side or column)"] if side is not None else []
                side, n = s, 0
            n += 1
            out.append(f"{n}. {t}")
        if rule and out and out[-1] != "———" and out[-1][0] != "(":
            out.append("———")
    while out and out[-1] == "———":
        out.pop()
    return "\n".join(out)


# ---------- lists of 50 ----------
def closed(I, P):
    """Pieces that nobody may see here: all pieces of the tablets whose questions hit_tasks.py locked away. set-aside.json, if it is there, names more."""
    tab, own = collections.defaultdict(list), WORK / "set-aside.json"
    for i in P:
        if i in I:  # not the halves of an artificial cut
            tab[I[i]["tablet"]].append(i)

    def question(a, b):
        if I[a]["doc"] != I[b]["doc"] or I[a]["kinds"].get(b, "") == "?" or b in I[a].get("twin", ()):
            return False
        x, y = hit_pieces.triples(P[a]), hit_pieces.triples(P[b])
        return len(x & y) < 0.5 * min(len(x), len(y))

    out = {i for t, v in tab.items() if len(v) > 1 and hit_tasks.h01("tlh|" + t) < 0.25 and any(question(a, b) for a in v for b in v if a < b) for i in v}
    return out | set(read(own) if own.is_file() else ())


def tasks(part):
    return [x for x in read(WORK / "tasks.json") if x["part"] == part and x["kind"] == "join"]


def searched(part):
    """{query: (candidates, scores)} of the search of T13, trained on Babylonian joins."""
    D, _ = hit_strong.load(part)
    S = hit_strong.predict({"strong": unpickle(WORK / "model-akk.pkl")["strong"]}, D["rows"])["strong"]
    ids = np.array(D["ids"])
    return {q: (ids[r["c"]], s) for q, r, s in zip(D["Q"], D["rows"], S)}


def order(found, drop):
    c, s = found
    return [str(c[k]) for k in np.argsort(-s) if np.isfinite(s[k]) and c[k].rstrip("ul") not in drop and c[k] not in drop]


def pick(part, shut, g):
    """One query for each tablet, from those that have the right piece among the first 50. w: the share of such queries of the tablet.
    Where the right piece is not in the list, neither the judge nor a program can win, so nothing has to be asked."""
    by, F = collections.defaultdict(list), searched(part)
    for x in tasks(part):
        if x["q"].rstrip("ul") in shut:
            continue
        c = order(F[x["q"]], shut | set(x["ignore"]))[:TOP]
        by[x["tablet"]].append(dict(q=x["q"], tablet=x["tablet"], answers=sorted(x["answers"]), cands=c, there=any(i in x["answers"] for i in c)))
    yes, no = [], []
    for t in sorted(by):
        have = [x for x in by[t] if x["there"]]
        s = have or by[t]
        (yes if have else no).append(dict(s[g.integers(len(s))], w=len(have) / len(by[t])))
    return [yes[k] for k in g.permutation(len(yes))], [no[k] for k in g.permutation(len(no))]


def lists():
    I, P, show, g = read(WORK / "tablets.json"), load_parse(WORK), unpickle(OUT / "show.pkl"), np.random.default_rng(SEED)
    of, shut = (lambda i: I[i.rstrip("ul")]), closed(I, P)
    R, cth = {i: hit_pieces.runs(ls) for i, ls in P.items()}, collections.defaultdict(set)
    for i in R:
        if of(i)["cth"] not in hit_tasks.DRAWER:
            cth[of(i)["cth"]].add(i)
    A = {p: pick(p, shut, g) for p in reversed(PARTS)}
    zeros = dict(dev=round(len(A["dev"][1]) * DEV / len(A["dev"][0])), test=len(A["test"][1]))  # as many tablets without the right piece as in the whole part
    A["dev"] = A["dev"][0][:DEV], A["dev"][1]
    names = lambda v: sorted({n for a in v for n in (of(a)["name"], *of(a)["alias"])} - {""})
    for part in PARTS:
        yes, no = A[part]
        copy, T, items, key = hit_simple.copies(I, R, tasks(part))[0], {}, [], {}

        def add(phase, arm, x):
            q, c = x["q"], x["cands"]
            assert len(set(c)) == TOP and q not in c
            o, i = list(c), sha(f"hittjudge|{arm}|{q}")[:16]  # this word only seeds the checksum; another one would mix the signs in another way
            random.Random(f"{SEED}|{q}|").shuffle(o)
            items.append(dict(id=i, phase=phase, arm=arm, q=q, order=o, seed=i if arm == "mix" else None))
            same = {a for a in cth.get(of(q)["cth"], ()) if of(a)["tablet"] != of(q)["tablet"]}
            key[i] = dict(arm=arm, q=q, tablet=x["tablet"], answers=[a for a in x["answers"] if a in c], b=c, copies=[a for a in c if a in copy[q]], same=[a for a in c if a in same])
            for a in (q, *c):
                T[a] = render(show[a])

        for x in yes:
            add(part, "main", x)
        for x in yes[:MIX] if part == "dev" else ():
            add("dev", "mix", x)
        random.Random(SEED).shuffle(items)
        for x in yes:
            i = sha("hittjudge|memory|" + x["q"])[:16]
            items.append(dict(id=i, phase="memory", arm="memory", q=x["q"], order=[], seed=None))
            key[i] = dict(arm="memory", tablet=x["tablet"], names=names([x["q"]]), joins=names(x["answers"]), cth=of(x["q"])["cth"])
        for x in no[:NONE] if part == "test" else ():
            add("none", "none", x)
        group = lambda x: of(x["q"])["cth"] if of(x["q"])["cth"] not in hit_tasks.DRAWER else "|" + x["tablet"]
        key["_tablets"] = {x["tablet"]: dict(w=x["w"], group=group(x)) for x in yes + no[: zeros[part]]}
        write(dict(items=items, text=T), OUT / f"items-{part}.json")
        write(key, OUT / f"key-{part}.json")
        print(part, "calls", dict(collections.Counter(z["arm"] for z in items)), "| tablets", len(key["_tablets"]), "compositions", len({v["group"] for v in key["_tablets"].values()}))


def rivals():
    """The best variant of K6, asked to order the same 50. On the tuning part it never saw the composition of the query, on the test part it learned from all of the tuning part."""
    import hit_pairs as K

    P, F = load_parse(WORK), {f["_id"]: f for f in read(WORK / "fragments.json")}
    shut = closed(read(WORK / "tablets.json"), P)
    T = unpickle(WORK / "pairs-dev.pkl")
    K.add_b(T, "dev")
    J, G = [x for x in T["X"] if x["kind"] == "join"], K.VARIANTS["v8"]
    for part in PARTS:
        S, X = searched(part), [x for x in tasks(part) if x["q"].rstrip("ul") not in shut]
        asked = {z["q"] for z in read(OUT / f"items-{part}.json")["items"] if z["arm"] in ("main", "none")}
        cand = {x["q"]: sorted(order(S[x["q"]], shut | set(x["ignore"]))[:TOP]) if part == "test" else order(S[x["q"]], shut | set(x["ignore"]))[:TOP] for x in X if part == "dev" or x["q"] in asked}
        score = {q: dict(zip(map(str, S[q][0]), S[q][1])) for q in cand}
        D = dict(cand=cand, F=K.features(list(cand), cand, P, F), b={q: np.array([score[q].get(i, -np.inf) for i in c]) for q, c in cand.items()})
        if part == "test":
            Z = K.scores(D, list(cand), K.fit(T, J, G))
        else:
            c, Z = sorted({x["cth"] for x in T["X"]} | {x["cth"] for x in X}), {}
            f = dict(zip(c, np.random.default_rng(5).permutation(len(c)) % 5))
            for k in range(5):
                Z.update(K.scores(D, [x["q"] for x in X if f[x["cth"]] == k], K.fit(T, [x for x in J if f[x["cth"]] != k], G)))
        write({q: dict(zip(cand[q], map(float, Z[q]))) for q in sorted(asked)}, OUT / f"v8-{part}.json")
        print(part, "queries scored", len(asked))


def seen(t):
    """What shows in a text without reading a sign: its length, its lines, its edges, its rulings and sides."""
    L = t.split("\n")
    b = [l[m.end() :] for l in L if (m := BODY.match(l))]
    w, n = [re.findall(r"[^\s\-…]+", x) for x in b], max(1, len(b))
    z = sum(map(len, w))
    ends = [sum(x.startswith("…") for x in b) / n, sum(x.endswith("…") for x in b) / n, sum("…" in x[1:-1] for x in b) / n]
    return [np.log(z + 1), np.log(n), z / n, *ends, 0, 0, sum(l == "———" for l in L) / n, sum(l.startswith("(new") for l in L), len(b[0].split()) if b else 0, len(b[-1].split()) if b else 0]


def trace():
    """Tuning part only, five folds of tablets."""
    import evalr as E

    show, shut, F, g, by = unpickle(OUT / "show.pkl"), closed(read(WORK / "tablets.json"), load_parse(WORK)), searched("dev"), np.random.default_rng(SEED), collections.defaultdict(list)
    for x in tasks("dev"):
        c = order(F[x["q"]], shut | set(x["ignore"]))[:TOP]
        if x["q"].rstrip("ul") not in shut and any(i in x["answers"] for i in c):
            by[x["tablet"]].append((x, sorted(c)))
    X = [by[t][g.integers(len(by[t]))] for t in sorted(by)]
    V = {i: np.array(seen(render(show[i])), float) for x, c in X for i in (x["q"], *c)}
    f, r = g.permutation(len(X)) % 5, np.zeros(len(X))
    A = [(np.array([np.r_[V[i], np.abs(V[x["q"]] - V[i])] for i in c]), np.array([i in x["answers"] for i in c])) for x, c in X]
    for k in range(5):
        m = E.fit([a for a, j in zip(A, f) if j != k])
        for j in np.where(f == k)[0]:
            r[j] = A[j][1][np.argsort(-(E.score(m, A[j][0]) + 1e-9 * g.random(TOP)))[0]]
    b = r[np.random.default_rng(0).integers(0, len(r), (10000, len(r)))].mean(1)
    chance = np.mean([y.mean() for _, y in A])
    print(f"lists {len(X)}; right piece first by layout and size alone {r.mean():.3f} [{np.quantile(b, .025):.3f}; {np.quantile(b, .975):.3f}], by chance {chance:.3f}:", "passed" if r.mean() <= 0.10 else "NOT passed, do not ask")


# ---------- asking ----------
def mix(T, seed):
    """The signs of all 50 candidates are mixed among them; lines, gaps and rulings stay as they were."""
    r, L = random.Random(seed), [t.split("\n") for t in T]
    bag = [s for t in L for l in t if (m := BODY.match(l)) for s in SIGN.findall(l[m.end() :])]
    r.shuffle(bag)
    it = iter(bag)
    return ["\n".join(l[: m.end()] + SIGN.sub(lambda _: next(it), l[m.end() :]) if (m := BODY.match(l)) else l for l in t) for t in L]


def prompt(z, T):
    cut = lambda t: t if len(t) <= CAP else t[:CAP].rsplit("\n", 1)[0] + "\n(cut here, the fragment is longer)"
    if z["arm"] == "memory":
        return MEMORY + cut(T[z["q"]])
    c = [cut(T[i]) for i in z["order"]]
    c = mix(c, z["seed"]) if z["seed"] else c
    return PROMPT.format(n=len(c)) + "\n=== QUERY\n" + cut(T[z["q"]]) + "\n\n" + "\n\n".join(f"=== C{k}\n{s}" for k, s in enumerate(c, 1))


def parse_answer(z, text):
    a = json.loads(re.search(r"\{.*\}", text, re.S)[0])
    if z["arm"] == "memory":
        return dict(answer=a)
    s = {}
    for y in a["candidates"]:
        n = int(str(y["id"]).strip().lstrip("C")) - 1
        if 0 <= n < len(z["order"]):
            s.setdefault(z["order"][n], float(y["p"]))
    assert s
    return dict(items=list(s.items())[:10], p_none=float(a["p_none"]), reason=a.get("reason"))


def call(p):
    """An empty folder, no tools, no saved session. The variable stops a side request to a small model that only names the session."""
    with tempfile.TemporaryDirectory() as cwd:
        z = subprocess.run(
            ["claude", "-p", "--model", MODEL, "--effort", EFFORT, "--restricted", "--tools", "", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"]
            + ["--system-prompt", SYSTEM, "--output-format", "stream-json", "--verbose"],
            input=p, capture_output=True, text=True, cwd=cwd, timeout=900, env=os.environ | {"CLAUDE_CODE_DISABLE_TERMINAL_TITLE": "1"},
        )
    E = []
    for l in z.stdout.split("\n"):
        try:
            E.append(json.loads(l))
        except ValueError:
            pass
    o = next((e for e in E if e.get("type") == "result"), None) or dict(is_error=True, result=(z.stdout + z.stderr)[-500:])
    o["tools"] = next((e.get("tools") for e in E if e.get("subtype") == "init"), None)
    o["said"] = [(e.get("message") or {}).get("model") for e in E if e.get("type") == "assistant"]
    o["fallback"] = [e.get("fallback_model") for e in E if e.get("subtype") == "model_refusal_fallback"]
    return o


def judged(z, o):
    """One rule for bad answers: another model, a refusal, tools within reach or no readable answer count as wrong and are not asked again."""
    if o.get("is_error"):
        return dict(bad="refusal or unreadable")
    if o.get("fallback") or set(o.get("said") or [None]) != {MODEL}:
        return dict(bad="another model")
    if o.get("tools"):
        return dict(bad="tools within reach")
    try:
        return parse_answer(z, o.get("result"))
    except Exception:
        return dict(bad="refusal or unreadable")


def ask(phase):
    if phase == "test":
        import hit_judge_table

        if not hit_judge_table.stage():
            sys.exit("the first stage says stop: the test part is not asked")
    RAW.mkdir(exist_ok=True)
    todo, T = [], {}
    for p in PARTS:
        if phase in (p, "memory") or phase == "none" and p == "test":
            d = read(OUT / f"items-{p}.json")
            todo += [z for z in d["items"] if z["phase"] == phase and not (RAW / f"{z['id']}.json").exists()]
            T |= d["text"]
    tool = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    stop, failed = threading.Event(), []

    def one(z):
        """A failed call is no answer: it is tried three times at most, then nothing is saved and the queue stops. Only a refusal by the usage policy is an answer, a wrong one."""
        for _ in range(TRIES):
            if stop.is_set():
                return
            try:
                o = call(prompt(z, T))
            except Exception as e:
                o = dict(is_error=True, result=repr(e))
            if not o.get("is_error") or "Usage Policy" in str(o.get("result")):
                break
        else:
            stop.set()
            failed.append(str(o.get("result"))[-300:])
            return
        got = dict(id=z["id"], arm=z["arm"], model=MODEL, effort=EFFORT, program=tool, prompt_sha=prompt_sha(), at=time.time(), **judged(z, o))
        write(got | dict(said=o.get("said"), tools=o.get("tools"), models=list(o.get("modelUsage") or {}), text=o.get("result")), RAW / f"{z['id']}.json")

    with ThreadPoolExecutor(JOBS) as ex:
        list(ex.map(one, todo))
    left = sum(not (RAW / f"{z['id']}.json").exists() for z in todo)
    print(phase, "asked", len(todo) - left)
    if failed:
        sys.exit(f"stopped, {left} questions are left; run the same command again later. The last failure: {failed[-1]}")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    steps = dict(texts=texts, lists=lists, rivals=rivals, trace=trace)
    if len(sys.argv) == 2 and sys.argv[1] in steps:
        steps[sys.argv[1]]()
    elif len(sys.argv) == 3 and sys.argv[1] == "ask" and sys.argv[2] in PHASES:
        ask(sys.argv[2])
    else:
        sys.exit(__doc__)
