"""Check a hypothesis on your own computer.

  python verify.py T7            recount the numbers of T7 from its saved table and apply its rule (seconds, no download)
  python verify.py T7 --full     do the whole test again from the open data (says first what is missing and how long it takes)
  python verify.py T7 --record   also save the outcome in hypotheses/T7/checks/ for a pull request
  python verify.py T1 --answers my.csv --model NAME --effort LEVEL --program "NAME VERSION"
                                 count answers you got yourself from a language model, in a table like the saved one; add --record to save the outcome
  python verify.py T7 --add FOLDER --to train|test|search
                                 count T7 again with new material: more cases to learn from, new tablets to test on, or more pieces to search. Says first
                                 what changes; --plan stops there. The published result stays, every count gets its own file in hypotheses/T7/checks/
  python verify.py --list        all questions, and what can be checked where
  python verify.py --stale       what is due for another look, and why
  python verify.py --all         recount every saved table

A report is written to work/verify/<ID>.md; paste it into a pull request of the kind "reproduction". Nothing is downloaded and no website is contacted.
Repeating a held-out number is fine. Using it to choose a method is not."""

import argparse, csv, hashlib, importlib.metadata, importlib.util, json, os, platform, subprocess, sys, time
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
sys.dont_write_bytecode = True
import cards as C

try:
    import numpy as np
except ImportError:
    np = None  # --list and --stale work without packages

DATA = Path(os.environ.get("JOINS_DATA") or ROOT / "data").expanduser()
WORK = Path(os.environ.get("JOINS_WORK") or ROOT / "work").expanduser()
SNAPSHOT = "fragments.json"
DRAWS = 2000  # resamples for an interval
SAY = dict({"other model": "a new test with another model, not a repeat"}, match="matches", mismatch="DOES NOT MATCH", partial="matches as far as it can be counted here", none="cannot be checked here")


# ---------- counting: every measure a card can ask for ----------
def table(path):
    with open(path, encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    return {k: [r[k] for r in rows] for k in rows[0]}


def col(t, name):
    return np.array([float(x) if x not in ("", None) else np.nan for x in t[name]])


def hits(t, cols, top):
    """Share of the runs (columns) in which the right piece is among the first `top`."""
    return np.mean([col(t, c) <= top for c in ([cols] if isinstance(cols, str) else cols)], 0)


def weights(group, rng):
    """How often each row is drawn when whole tablets are drawn with replacement."""
    u, inv = np.unique(group, return_inverse=True)
    return rng.multinomial(len(u), np.full(len(u), 1 / len(u)), DRAWS)[:, inv].astype(float)


def auc(x, y, w=None, v=None):
    """Chance that a random x is smaller than a random y (0.5 = no better than a coin). w, v: rows of weights."""
    m = (x[:, None] < y[None]) + 0.5 * (x[:, None] == y[None])
    if w is None:
        return m.mean()
    n = w.sum(1) * v.sum(1)
    return np.einsum("bi,ij,bj->b", w, m, v, optimize=True)[n > 0] / n[n > 0]


def interval(b):
    return [float(q) for q in np.nanquantile(b, [0.025, 0.975])]


def count(spec, path):
    """[value, low, high] for one measure. The kinds are explained in hypotheses/README.md."""
    t = table(path)
    keep = np.ones(len(next(iter(t.values()))), bool)
    for k, want in spec.get("where", {}).items():
        keep &= np.isin(np.array(t[k], object), want if isinstance(want, list) else [want])
    group = np.array(t["group"] if "group" in t else [str(i) for i in range(len(keep))])
    rng = np.random.default_rng(0)
    kind = spec["kind"]
    if kind == "mean_drop":  # by what share the average error of `column` is smaller than that of `over`
        x, y = col(t, spec["column"]), col(t, spec["over"])
        keep &= np.isfinite(x) & np.isfinite(y)
        g, at = np.unique(group[keep], return_inverse=True)
        n = np.bincount(at) if spec.get("per") == "group" else 1  # every group counts once, however many rows it has
        a, b = (np.bincount(at, z[keep]) / n for z in (x, y))
        w = weights(g, rng)
        return [float(1 - a.sum() / b.sum()), *interval(1 - (w @ a) / (w @ b))]
    if kind in ("auc", "auc_gain"):  # lower = more like a join
        K = np.array(t["kind"], object)
        a, b = (keep & np.isin(K, spec[z]) for z in ("positive", "negative"))
        names = [spec["column"]] + ([spec["over"]] if kind == "auc_gain" else [])
        X = [col(t, n) * (-1 if spec.get("higher") else 1) for n in names]
        a, b = a & np.isfinite(X[0]), b & np.isfinite(X[0])  # a pair without a value cannot be judged
        if "bins" in spec:  # compare only pieces of about the same size
            s = col(t, spec["bins"])
            edge = np.quantile(s[a | b], np.linspace(0, 1, 7))[1:-1]
            parts = [(a & (np.digitize(s, edge) == k), b & (np.digitize(s, edge) == k)) for k in range(6)]
            parts = [(p, q) for p, q in parts if min(p.sum(), q.sum()) > 4]
            size = [min(p.sum(), q.sum()) for p, q in parts]
            return [float(np.average([auc(X[0][p], X[0][q]) for p, q in parts], weights=size)), None, None]
        w, v = weights(group[a], rng), weights(group[b], rng)
        f = lambda x, *ww: auc(x[a & np.isfinite(x)], x[b & np.isfinite(x)], *(z[:, np.isfinite(x)[q]] for z, q in zip(ww, (a, b))))
        val, boot = [f(x) for x in X], [f(x, w, v) for x in X]
        if kind == "auc_gain":
            return [float(val[0] - val[1]), *interval(boot[0] - boot[1])]
        return [float(val[0]), *interval(boot[0])]
    if kind == "top":  # the right piece is among the first N
        x = hits(t, spec["column"], spec["top"])
    elif kind == "top_gain":
        x = hits(t, spec["column"], spec["top"]) - hits(t, spec["over"], spec["top"])
    elif kind == "top_mrr_gain":  # first N plus one over the place
        s = lambda c: hits(t, c, spec["top"]) + 1 / col(t, c)
        x = s(spec["column"]) - s(spec["over"])
    elif kind in ("mean", "median"):
        x = col(t, spec["column"])
    elif kind == "mean_gain":
        x = col(t, spec["column"]) - col(t, spec["over"])
    elif kind == "calibration":  # rows are bins: stated chance, share right, number of answers
        n = col(t, spec["weight"])
        return [float(np.average(np.abs(col(t, spec["column"]) - col(t, spec["over"])), weights=n)), None, None]
    elif kind == "above":  # share of rows with a value above a limit
        x = np.where(np.isfinite(col(t, spec["column"])), col(t, spec["column"]) > spec["limit"], np.nan)
    elif kind == "is":  # share of rows with a certain word
        x = np.isin(np.array(t[spec["column"]], object), spec["words"]).astype(float)
    else:
        raise ValueError(f"unknown measure {kind}")
    if spec.get("per") == "group":  # every group counts once, however many rows it has
        def means(rows):
            rows = rows & np.isfinite(x)
            return {g: x[rows & (group == g)].mean() for g in np.unique(group[rows])}
        m = means(keep)
        if "against" in spec:  # other rows of the same groups
            o = means(np.all([np.array(t[k], object) == v for k, v in spec["against"].items()], 0))
            m = {g: v - o[g] for g, v in m.items() if g in o}
        x, group, keep = np.array(list(m.values())), np.array(list(m)), np.ones(len(m), bool)
    keep &= np.isfinite(x)
    x, group = x[keep], group[keep]
    if kind == "median":
        at = np.unique(group, return_inverse=True)[1]
        lists = [x[at == k] for k in range(at.max() + 1)]
        b = [np.median(np.concatenate([lists[k] for k in rng.integers(0, len(lists), len(lists))])) for _ in range(DRAWS)]
        return [float(np.median(x)), *interval(b)]
    if spec.get("interval") == "exact":  # independent yes or no answers: Clopper and Pearson
        from scipy.stats import beta

        n, k = len(x), int(round(x.sum()))
        return [k / n, float(beta.ppf(0.025, k, n - k + 1)) if k else 0.0, float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0]
    w = weights(group, rng)
    n = w.sum(1)
    return [float(x.mean()), *interval((w @ x)[n > 0] / n[n > 0])]


# ---------- one card ----------
def full_work(card):
    """A full run has a folder for each parser, so that it neither mixes the two nor overwrites your own files in work/."""
    return WORK / f"full-{C.parser(card)}"


def where(i, file, full):
    """The saved table, or the one that a full run has just written. full: the folder of that run, or False."""
    owner, name = file.split("/") if "/" in file else (i, file)
    run = f"{owner}.csv" if name == "data.csv" else f"{owner}-{name}"  # data.csv of G1 is G1.csv, sure.csv is G1-sure.csv
    return full / "results" / run if full else C.CARDS / owner / name


def compare(card, got, full=False):
    """{metric: 'match' | 'mismatch' | 'quoted'}. Resampling is random, so the ends of an interval may differ by `tolerance`.
    A network does not learn exactly the same on every computer: in a full run its numbers may differ by `varies`."""
    out = {}
    for k, m in card["metrics"].items():
        if k not in got:
            out[k] = "quoted"
            continue
        tol = m.get("tolerance", 0.015)
        exact = 0.0055 if m.get("rounded") else 0.0011  # some old notes kept only two digits
        if full and "varies" in m:
            exact, tol = max(exact, m["varies"]), tol + m["varies"]
        near = [abs(a - b) <= t for a, b, t in zip(got[k], (m["value"], m.get("low"), m.get("high")), (exact, tol, tol)) if a is not None and b is not None]
        out[k] = "match" if all(near) else "mismatch"
    return out


def full_inputs(card):
    """Files to ask for and checksum in a full run. Some cards use no eBL text."""
    needs = card["needs"]
    files = {SNAPSHOT: "the eBL text snapshot (74 MB): python src/fetch.py"} if needs.get("snapshot", True) else {}
    return files | needs.get("files", {})


def missing(card):
    """What a full run still needs, in words."""
    out = [how for f, how in full_inputs(card).items() if not (DATA / f).is_file()]
    for name, file in card["needs"].get("packages", {}).items():
        if importlib.util.find_spec(name) is None:
            out.append(f"the package {name}: pip install -r {file}")
    try:
        ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
        if ram < card["needs"]["memory_gb"]:
            out.append(f"{card['needs']['memory_gb']} GB of memory (this computer has {ram:.0f})")
    except (AttributeError, ValueError, OSError):
        pass
    return out


DONE = set()  # (parser, step): steps shared by several cards run once for each parser


def run_steps(card):
    env = dict(os.environ, JOINS_DATA=str(DATA), JOINS_WORK=str(full_work(card)), JOINS_PARSER=C.parser(card))
    for s in card["full"]["steps"]:
        if (C.parser(card), s) in DONE:
            continue
        DONE.add((C.parser(card), s))
        print("  running", s, f"({C.parser(card)} parser)" * (s == C.PARSE), flush=True)
        if subprocess.run([sys.executable, *s.split()], cwd=ROOT, env=env).returncode:
            sys.exit(f"{s} failed")


def fmt(v):
    if v is None or v[0] is None:
        return "not measured"
    return f"{v[0]:.3f}" + (f" [{v[1]:.3f}; {v[2]:.3f}]" if v[1] is not None else "")


def rule_text(c, card, got):
    m = card["metrics"][c["metric"]]["label"]["en"]
    b = {"value": "", "ci_low": "lower end of ", "ci_high": "upper end of "}[c["bound"]]
    return f"{ {True: 'yes', False: 'no', None: 'not measured'}[C.holds(c, got)]:12} {b}{m} {c['op']} {c['value']}"


def same_model(card, llm):
    """Is it the model, with the effort, that the card names? If the card does not know, nobody can tell: then it is a new test."""
    return any(m["model"] == llm["model"] and m["effort"] == llm["effort"] for m in card["made_with"]["llm"])


def check(i, card, full=False, answers=None, llm=None):
    """Counts, compares, applies the rule. Returns a dict for the report. `answers` is a table that replaces data.csv."""
    t = time.time()
    if full:
        run_steps(card)
    got, md5 = {}, {}
    for k, m in card["metrics"].items():
        if m.get("compute") and card["status"] != "planned":  # the table of a planned test is still empty
            own = answers and m["compute"]["file"] == "data.csv"
            p = Path(answers) if own else where(i, m["compute"]["file"], full and full_work(card))
            if p.is_file():
                got[k] = [None if v is None else round(v, 3) for v in count(m["compute"], p)]
                if not full:
                    md5[p.name if own else str(p.relative_to(C.CARDS))] = hashlib.md5(p.read_bytes()).hexdigest()
    if full:
        for name in full_inputs(card):
            with (DATA / name).open("rb") as f:
                md5[name] = hashlib.file_digest(f, "md5").hexdigest()
    how = compare(card, got, full)
    known = {k: got.get(k, v) for k, v in C.numbers(card).items()}
    result = "none" if not got else "mismatch" if "mismatch" in how.values() else "partial" if "quoted" in how.values() else "match"
    if llm and result != "none" and not same_model(card, llm):
        result = "other model"
    return dict(got=got, how=how, md5=md5, verdict=C.verdict(card, known), known=known, result=result, seconds=round(time.time() - t, 1))


def report(i, card, r, full, answers=None):
    L = [f"{i}. {card['question']['en']}", f"  Hypothesis: {card['hypothesis']['en']}", ""]
    for k, m in card["metrics"].items():
        was = fmt(C.numbers(card)[k])
        L.append(f"  {r['how'][k]:9} {m['label']['en']}: {fmt(r['got'][k]) + ', published ' + was if k in r['got'] else was + ', quoted, not counted here'}")
    for part, name in (("success", "Success needs all of"), ("controls", "Controls that must hold"), ("failure", "Failure is any of")):
        if card["rule"][part]:
            L += [f"  {name}:"] + ["    " + rule_text(c, card, r["known"]) for c in card["rule"][part]]
    L.append(f"  Verdict by the rule: {r['verdict']}. Written: {card['verdict']}." + (f" {card['verdict_differs']['en']}" if card.get("verdict_differs") else ""))
    if card.get("second_rule"):
        s = card["second_rule"]
        L += ["", f"  A second rule. {s['note']['en']}"] + ["    " + rule_text(c, card, r["known"]) for part in ("success", "controls", "failure") for c in s[part]]
        L += [f"  Verdict by the second rule: {C.verdict(dict(card, rule=s), r['known'])}. It does not replace the first.", ""]
    L.append(f"  Evidence: {C.level(card, C.checks(i), C.reruns(i))[0]}. {STATUS_NOTE(card, full) if not answers else 'Counted from answers of your own.'}")
    L.append(f"  RESULT: {SAY[r['result']]}")
    return "\n".join(L)


def STATUS_NOTE(card, full):
    by = {"old": " The text was read with the old parser, src/parse_old.py.", "new": " The text was read with the corrected parser, src/parse.py."}[C.parser(card)]
    return "Counted from the open data, the whole way." + by * (C.PARSE in card["full"]["steps"]) if full else "Counted from the saved table: this repeats the last step, not the whole test."


def needs(card):
    n = card["needs"]
    return ", ".join(
        [f"data level {n['tier']}", f"{n['download_gb']} GB to download", f"{n['memory_gb']} GB of memory"]
        + ([f"about {n['minutes']} minutes"] if n.get("minutes") else [])
        + (["a graphics card"] if n.get("gpu") else [])
        + ([f"model calls: {n['tokens']}"] if n.get("tokens") else [])
    )


def versions(card, full):
    """The packages that counted: all that the card names for a full run, numpy for a table."""
    out = {"Python": platform.python_version()}
    for name in [k for k in card["made_with"]["programs"] if k != "Python"] if full else ["numpy"]:
        try:
            out[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            out[name] = "not installed under this name"
    return out


def record(i, card, r, full, by, llm=None):
    head = C.git("rev-parse", "HEAD")
    dirty = C.git("status", "--porcelain", "--", "src", "verify.py", "tools/cards.py", f"hypotheses/{i}/card.json", f"hypotheses/{i}/data.csv")
    data, code = C.files(card, i)
    d = dict(
        date=str(date.today()),
        by=by,
        result=r["result"],
        scope="answers" if llm else "full" if full else "table",
        verdict=r["verdict"],
        numbers=r["got"],
        commit=(head or "unknown").strip() + (" with local changes" if dirty else ""),
        data_md5=r["md5"],
        data_sha256=C.digest(data),
        code_sha256=C.digest(code),
        at=datetime.now().strftime("%H:%M:%S"),
        rule_sha256=C.rule_hash(card),
        same_code=True,
        new_data=False,
        python=platform.python_version(),
        numpy=np.__version__,
        programs=versions(card, full),
        **({"llm": llm} if llm else {}),
        seconds=r["seconds"],
        note="",
    )
    folder = C.CARDS / i / "checks"
    folder.mkdir(exist_ok=True)
    n, p = 1, folder / f"{d['date']}-{by.lower()}.json"
    while p.exists():
        n += 1
        p = folder / f"{d['date']}-{by.lower()}-{n}.json"
    p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
    print("  saved", p.relative_to(ROOT), "(same_code: false if you wrote your own code, new_data: true if the pairs are new)")


def account():
    r = subprocess.run(["git", "config", "user.name"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return r if C.ACCOUNT.fullmatch(r) else None


def additions():
    """What lies in JOINS_DATA/additions/, for --stale."""
    import addition

    out = []
    for p in sorted((DATA / "additions").glob("*/addition.json")):
        a = addition.Addition(p.parent)
        if a.problems:
            print(f"{p.parent.name} in {DATA.name}/additions is not ready: {a.problems[0]}")
        else:
            out.append(a.about())
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("ids", nargs="*", metavar="ID")
    for f in ("list", "stale", "all", "full", "record"):
        a.add_argument("--" + f, action="store_true")
    a.add_argument("--by", help="your GitHub account, for --record")
    a.add_argument("--answers", metavar="CSV", help="your own answers of a language model, a table with the columns of data.csv")
    for f in ("model", "effort", "program"):
        a.add_argument("--" + f, help="of the language model, with --answers")
    a.add_argument("--add", metavar="FOLDER", help="new material, see hypotheses/README.md")
    a.add_argument("--to", choices=("train", "test", "search"), help="what the new material is for, with --add")
    a.add_argument("--plan", action="store_true", help="with --add: only say what would change")
    a = a.parse_args()
    if a.add or a.to or a.plan:
        if not (a.add and a.to) or len(a.ids) != 1 or a.full or a.all or a.record or a.stale or a.list or a.answers or a.model or a.effort or a.program:
            sys.exit("--add and --to go together, for one ID and without other options; every count with new material is recorded by itself")
    llm = None
    if a.answers or a.model or a.effort or a.program:
        if not (a.answers and a.model and a.effort and a.program) or len(a.ids) != 1 or a.full or a.all:
            sys.exit("--answers, --model, --effort and --program go together, for one ID and without --full")
        name, _, version = a.program.rpartition(" ")
        if not name:
            sys.exit('--program needs a name and a version, for example "Claude Code 1.2.3"')
        if not Path(a.answers).is_file():
            sys.exit(f"No file {a.answers}")
        llm = dict(model=a.model, effort=a.effort, program=name, program_version=version)
    if a.by and not C.ACCOUNT.fullmatch(a.by):
        sys.exit(f"--by: '{a.by}' is no GitHub account name (letters, digits and hyphens, at most 39)")
    cards = C.load()
    if a.list:
        for s, text in C.STATUS.items():
            on = [i for i in cards if cards[i]["status"] == s]
            print(f"\n{s}: {text} ({len(on)})")
            for i in on:
                print(f"  {i:4} {cards[i]['verdict']:10}  {cards[i]['question']['en']}")
        return
    if a.stale:
        local = additions()
        look = lambda i, c: sorted(C.stale(c, i, C.checks(i), date.today()) + C.newer_data(i, local), key=lambda r: C.REASONS.index(r[0]))
        due = [(C.REASONS.index(s[0][0]), i, s) for i, c in cards.items() if (s := look(i, c))]
        for _, i, s in sorted(due, key=lambda x: x[0]):
            print(f"{i:4} " + "\n     ".join(f"{r}: {n['en']}" for r, n, _ in s))
        print(f"\n{len(due)} of {len(cards)} are due. Taking one of them is a good first pull request.")
        return
    if np is None:
        sys.exit("Install the packages first: pip install -r requirements.txt")
    ids = list(cards) if a.all else [x.upper() for x in a.ids]
    if not ids:
        return print(__doc__)
    by = a.by or account()
    if (a.record or a.add and not a.plan) and not by:
        sys.exit("Add --by and your GitHub account name")
    if a.add:
        import rerun

        i = ids[0]
        if i not in cards:
            sys.exit(f"No card {i}. See: python verify.py --list")
        rerun.run(i, cards[i], a.add, a.to, by, a.plan)
        return
    bad = 0
    for i in ids:
        if i not in cards:
            sys.exit(f"No card {i}. See: python verify.py --list")
        card = cards[i]
        if a.full:
            if card["status"] != "runs":
                sys.exit(f"{i} cannot be repeated in full here ({C.STATUS[card['status']]}). It needs: {needs(card)}. {card['full']['note']['en']}")
            print(f"{i} in full needs: {needs(card)}.")
            if lack := missing(card):
                sys.exit("Cannot be checked here yet. Missing:\n  " + "\n  ".join(lack))
        if llm and not card["made_with"]["llm"]:
            sys.exit(f"No language model took part in {i}")
        r = check(i, card, a.full, a.answers, llm)
        if r["result"] == "none":
            print(f"{i}. {card['question']['en']}\n  RESULT: {SAY['none']} ({C.STATUS[card['status']]}).\n  It needs: {needs(card)}. {card['full']['note']['en']}\n")
            continue
        text = report(i, card, r, a.full, a.answers)
        if a.all:
            print(f"{i:4} {r['result']:9} verdict by the rule: {r['verdict']:11} written: {card['verdict']}")
        else:
            print(text + "\n")
        out = WORK / "verify"
        out.mkdir(parents=True, exist_ok=True)
        v = f"Python {platform.python_version()}, numpy {np.__version__}, {platform.system()} {platform.machine()}, {r['seconds']} s, commit {(C.git('rev-parse', '--short', 'HEAD') or '?').strip()}"
        (out / f"{i}.md").write_text(f"```text\npython verify.py {i}{' --full' * a.full}\n\n{text}\n\n{v}\n" + "\n".join(f"md5 {m}  {f}" for f, m in r["md5"].items()) + "\n```\n", encoding="utf8")
        if a.record:
            record(i, card, r, a.full, by, llm)
        if not a.all and not a.record:
            print(f"  report: {os.path.relpath(out / (i + '.md'))}")
        known = a.all and (C.checks(i) or [{}])[-1].get("result") == "mismatch"  # recorded, waiting for review
        bad += r["result"] == "mismatch" and not known
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
