"""Hypothesis cards: one folder per question in hypotheses/, the single source for verify.py, the checks and the web page.

What a machine can judge is here, in plain Python without packages: is every step filled in, does the written verdict follow from the numbers and the
rule, was the rule changed after it was recorded, how strong is the evidence, is it time to look again. Rules are data, never code.

Usage: cards.py          check all cards
       cards.py prereg   also compare each recorded rule with its commit (needs git history)
       cards.py hash X1  the checksum of the rule of X1, to write into "prereg"
       cards.py saw X1   the checksums of the rule, the code and the table of X1, for "reviewers"

The entry in prose is hypotheses/<ID>/README.md. The table of all of them, hypotheses/SUMMARY.md, is built from the cards by tools/build_site.py."""

import hashlib, json, re, subprocess, sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from addition import READS, SUPPORT

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "hypotheses"
MODELS = ROOT / "tools" / "models.json"  # the newest language models we know of, kept by hand
OLD_AFTER = 180  # days after which a check counts as old; the only place where this is set
TRACKS = ("joins", "identify", "restore", "reassemble", "undeciphered")
STATUS = {
    "runs": "counted from the open data, the whole way",
    "partial": "the last step is recounted from a saved table",
    "needs data": "needs photos, large downloads or withheld names",
    "not portable yet": "the code or the table is not published yet",
    "planned": "the rule is recorded, nothing is counted yet",
}
VERDICTS = ("holds", "fails", "not proven")
LEVELS = ("exploratory", "preregistered", "independently repeated")
FEWEST = 30  # new tablets behind every deciding number of a test with new material; with fewer there is no verdict. Proposed by the code review, confirmed by @zifter on 2026-12-26
ACCOUNT = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")  # a name on GitHub; it becomes part of a file name
BOUNDS = {"value": 0, "ci_low": 1, "ci_high": 2}
OPS = {">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<": lambda a, b: a < b, "<=": lambda a, b: a <= b}
PARSE = "src/parse.py"
REASONS = ("changed", "mismatch", "old text", "trap", "weak test", "new data", "old model", "no version", "never", "old")  # in this order of importance
STEPS = ("observation", "question", "hypothesis", "if_true", "if_false", "h0", "h1", "conclusion", "weak", "learned", "look")
NOT_RECORDED = "not recorded"
LLM = ("role", "used", "model", "asked_as", "effort", "program", "program_version", "prompt", "prompt_sha256", "tools", "calls", "date", "fallback", "note")
ROLES = ("judge", "reads photos", "reads texts", "parses")
HAND = ("mismatch", "old text", "trap", "weak test", "new data")  # reasons a person may write into "review"
RUN = re.compile(r"src/[a-z0-9_]+\.py( [a-z0-9_]+)*")  # the only commands a card may name
OLD_CARDS = set(  # written before cards existed: only these may disagree with their own rule, and only if the difference is explained
    "T1 T2 T3 T4 T5 T6 T7 T8 T9 T10 T11 T12 R1 R2 R3 R4 R5 R6 R7 R8 H1 H2 H3 H4 H5 H6 H7 C1 C2 C3 C4 S1 S2 S3 S4 K1 K2 K3 K4 K5 P1 P2 P3 P4".split()
)

NO_REVIEWERS = OLD_CARDS | {"G1", "I1", "K6", "S5", "T13"}  # written before REVIEWERS.md; a new entry cannot be added here
REVIEWERS = ("critic", "code", "verifier")  # in this order


def load(root=CARDS):
    """{ID: card}, in the order of the catalogue."""
    out = {p.parent.name: json.loads(p.read_text(encoding="utf8")) for p in root.glob("*/card.json")}
    order = lambda i: ("TRHCSKP".find(i[0]) % 99, i[0], int(re.sub(r"\D", "", i) or 0), i)
    return {k: out[k] for k in sorted(out, key=order)}


ADDED = "added material"  # the kind of a count with new data; it stands beside the ordinary checks and never replaces one


def checks(i, root=CARDS):
    """Recorded reruns of one card on the old data, oldest first."""
    return [c for c in recorded(i, root) if c.get("kind") != ADDED]


def reruns(i, root=CARDS):
    """Recorded counts with added material, oldest first."""
    return [c for c in recorded(i, root) if c.get("kind") == ADDED]


def recorded(i, root=CARDS, names=False):
    """All records of a card, oldest first; names: with the name of the file."""
    found = [(p.stem, json.loads(p.read_text(encoding="utf8"))) for p in (root / i / "checks").glob("*.json")]
    # By name alone "zifter-2.json" would come before "zifter.json", and an old check would count as the last one.
    found.sort(key=lambda x: (x[1]["date"], x[1].get("at", ""), len(x[0]), x[0]))
    return found if names else [c for _, c in found]


# ---------- from numbers to a verdict ----------
def holds(cond, metrics):
    """True, False, or None if the number was never measured."""
    v = (metrics.get(cond["metric"]) or [None] * 3)[BOUNDS[cond["bound"]]]
    return None if v is None else OPS[cond["op"]](v, cond["value"])


def numbers(card):
    return {k: [m.get("value"), m.get("low"), m.get("high")] for k, m in card["metrics"].items()}


def verdict(card, metrics=None):
    """holds: every condition for success and every control is met. fails: a condition for failure is met. Otherwise not proven."""
    m, r = metrics or numbers(card), card["rule"]
    if any(holds(c, m) for c in r["failure"]):
        return "fails"
    return "holds" if r["success"] and all(holds(c, m) for c in r["success"] + r["controls"]) else "not proven"


def enough(card, c):
    """Do all numbers that decide a test on new tablets stand on enough tablets, and if they compare two kinds of pairs, on enough of each kind?
    c: a record of a count with added material; its sizes are [rows, tablets, tablets of each kind if there are two], or null for a table of bins."""
    size, r = (c.get("sizes_of_numbers") or {}).get("new") or {}, c.get("rule") or card["rule"]
    decides = {card["plan"]["measure"]} | {x["metric"] for part in r.values() for x in part}
    return all(k in size and (size[k] is None or min(size[k][1:]) >= FEWEST) for k in decides) and bool(size.get(card["plan"]["measure"]))


def rerun_verdict(card, c):
    """(verdict, is it an independent check) of a count with added material."""
    test = c["to"] == "test"
    got = c["numbers"]["new" if test else "old_now"]
    said = verdict(dict(card, rule=c["rule"]), {k: [None] * 3 for k in card["metrics"]} | got)
    if test and not enough(card, c):
        return "not proven", False
    clean = not c["tested_before"] and not c["tested_unknown"] if test else False
    return said, test and clean and not c.get("trial") and got[card["plan"]["measure"]][0] is not None


def rule_hash(card):
    """What must not change once it is recorded: the claim, the rule, how its numbers are counted, and the smallest effect that matters."""
    used = {card["plan"]["measure"]} | {c["metric"] for part in card["rule"].values() for c in part}
    frozen = dict(
        hypothesis=card["hypothesis"]["en"],
        h0=card["h0"]["en"],
        rule=card["rule"],
        plan={k: card["plan"][k] for k in ("measure", "unit", "smallest_effect", "variants_planned") if k in card["plan"]},
        compute={k: m.get("compute") for k, m in card["metrics"].items() if k in used},
    )
    return hashlib.sha256(json.dumps(frozen, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def level(card, done, more=()):
    """(level, why). Counted, never written by hand. more: counts with added material; only new tablets under a frozen program repeat a result."""
    p, n = card.get("prereg"), card["plan"].get("variants")
    if not p:
        return "exploratory", "no public record of the rule from before the result"
    if p["rule_sha256"] != rule_hash(card):
        return "exploratory", "the rule or the measure changed after it was recorded"
    if not n:
        return "exploratory", "the number of variants tried is not known"
    if n > 1 and not card["plan"].get("correction"):
        return "exploratory", f"{n} variants tried and no correction for that"
    if any(c["result"] == "match" and (c.get("new_data") or c["by"] != card["author"] and not c.get("same_code", True)) for c in done):
        return "independently repeated", "the result came out again with new data, or with someone else's own code"
    if any(c.get("independent") and enough(card, c) and c["verdict"] == verdict(card) == "holds" and c["rule_sha256"] == rule_hash(card) for c in more):
        return "independently repeated", "the result came out again on new tablets, with the program frozen"
    return "preregistered", "the rule was recorded before the result and has not changed"


def detectable(card):
    """Smallest true effect that this test would find in 4 of 5 cases, from the width of its interval. None without an interval."""
    m = card["metrics"].get(card["plan"]["measure"], {})
    return None if m.get("low") is None or m.get("high") is None else 2.8 * (m["high"] - m["low"]) / 3.92


# ---------- time to look again ----------
def parser(card):
    """Which parser reads the text in a full run: "old" (src/parse_old.py) unless the card says "new" (src/parse.py)."""
    return card.get("full", {}).get("parser", "old")


def files(card, i):
    """Files a result depends on: saved tables and code."""
    t = {m["compute"]["file"] for m in card["metrics"].values() if m.get("compute")}
    code = set(card.get("code", []))
    if PARSE in code:
        code.add("src/parse_old.py")  # the published reading; the corrected one builds on it too
    return sorted({f"hypotheses/{f if '/' in f else i + '/' + f}" for f in t}), sorted(code)


def digest(paths, root=ROOT):
    h = hashlib.sha256()
    for p in paths:
        h.update(p.encode() + b"\0" + (root / p).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


PARSER_FIX = {  # the correction of 2026-12-27: checksum of the code of a card at its last check, and right after the correction
    "T3": ("06e3e453bfc073bb", "1dda0322dd1ed8ef"),
    "T4": ("db5710a83bdf4099", "da0d15ba04fcd43e"),
    "T5": ("67dd0b671b975c6c", "482df2f1d4e152bd"),
    "T6": ("b655e392abd00ed7", "3582ad92d5a215c2"),
    "T7": ("0c2e841bb51c58e6", "1e7a9b253d0e49fc"),
    "T13": ("cc2c0ac7bc1bdf97", "015c712e22f40960"),
    "K1": ("0c2e841bb51c58e6", "1e7a9b253d0e49fc"),
    "K2": ("5ef04141b5277fdf", "1c7288cbb537614d"),
    "K3": ("4aa2f9979f8da361", "1b58a1891499a24a"),
    "K6": ("3cfa2af0e0a27b37", "e1811fbf771639dd"),
    "G1": ("8b4fa9104a877b4f", "01b344e5c60a968a"),
    "I1": ("cd066bb95851fb4e", "527fe9a6ff1b1a52"),
}
PARSER_SHIFT = ("I1", "K2")  # what the corrected parser would give was measured, see "review" in these cards


def parser_only(card, i, last):
    """{en, ru} if nothing but the correction of the parser stands between the last check and now, else None. Any other change of data, code or rule counts."""
    data, code = files(card, i)
    if (last.get("code_sha256"), digest(code)) != PARSER_FIX.get(i) or last.get("data_sha256") != digest(data) or last.get("rule_sha256") != rule_hash(card):
        return None
    more = (" The shift with the corrected program was measured separately.", " Сдвиг с новым разбором измерен отдельно.") if i in PARSER_SHIFT else ("", "")
    return {
        "en": "The program that reads the texts was corrected; the published numbers are the same." + more[0],
        "ru": "Исправлен разбор текста, опубликованные числа прежние." + more[1],
    }


def model_reasons(card, done, now=None):
    """[(reason, note, link)] about the language models of a test. An old model does not cancel a verdict, it asks for another count."""
    now = now or json.loads(MODELS.read_text(encoding="utf8"))["now"]
    fresh = [c["llm"] for c in done if c.get("llm")]  # a later check with a named model answers for the first run
    used = fresh[-1:] or card["made_with"]["llm"]
    old = sorted({(m["model"], v) for m in used for k, v in now.items() if re.match(rf"{re.escape(k)}(-|$)", m["model"]) and m["model"] != v})
    out = [("old model", {"en": f"Counted with {a}; the newer model is {b}.", "ru": f"Считалось моделью {a}, есть новее: {b}."}, "") for a, b in old]
    lost = {k: [m.get(k, NOT_RECORDED) == NOT_RECORDED for m in used] for k in ("model", "effort", "program_version")}
    if any(map(any, lost.values())):
        ru = {"model": "модель", "effort": "усилия", "program_version": "версия программы"}
        en = ", ".join(k.replace("_", " ") + " (in part)" * (not all(v)) for k, v in lost.items() if any(v))
        ru = ", ".join(ru[k] + " (частично)" * (not all(v)) for k, v in lost.items() if any(v))
        out.append(("no version", {"en": f"Not recorded for the language model: {en}.", "ru": f"О языковой модели не записано: {ru}."}, ""))
    return out


def stale(card, i, done, today=None):
    """[(reason, note, link)], the most important first. Age is only added if `today` is given: the page counts it in the browser."""
    last, out = (done or [None])[-1], []
    if card["status"] == "planned":
        return out  # nothing has been counted, so nothing can be old
    if last:
        data, code = files(card, i)
        for what, now in (("data_sha256", digest(data)), ("code_sha256", digest(code)), ("rule_sha256", rule_hash(card))):
            if last.get(what) and last[what] != now:
                w = {"data": ("data", "данные"), "code": ("code", "код"), "rule": ("rule", "правило")}[what[:4]]
                note = {"en": f"The {w[0]} changed after the last check.", "ru": f"После последней проверки изменилось: {w[1]}."}
                if why := parser_only(card, i, last):
                    note = {l: f"{note[l]} {why[l]}" for l in note}
                out.append(("changed", note, ""))
        if last["result"] == "mismatch":
            out.append(("mismatch", {"en": "The last check gave other numbers.", "ru": "Последняя проверка дала другие числа."}, ""))
    out += [(r["reason"], r["note"], r.get("link", "")) for r in card.get("review", [])]
    d = detectable(card)
    if d and d > card["plan"]["smallest_effect"] and verdict(card) == "not proven" and not any(r[0] == "weak test" for r in out):
        en = f"The interval is wide: this test finds an effect of {d:.2f} in 4 cases of 5, and {card['plan']['smallest_effect']} would matter."
        ru = f"Интервал широк: такая проверка находит эффект {d:.2f} в 4 случаях из 5, а важен уже {card['plan']['smallest_effect']}."
        out.append(("weak test", {"en": en, "ru": ru}, ""))
    out += model_reasons(card, done)
    if not done:
        out.append(("never", {"en": "Nobody has recounted it here.", "ru": "Здесь ещё никто не пересчитывал."}, ""))
    elif today and (today - date.fromisoformat(last["date"])).days > OLD_AFTER:
        out.append(("old", {"en": f"Last checked on {last['date']}.", "ru": f"Последняя проверка {last['date']}."}, ""))
    return sorted(out, key=lambda r: REASONS.index(r[0]))


def newer_data(i, local=(), root=CARDS):
    """[(reason, note, link)] for added material that this card could use and has not been counted with. local: additions found on this computer."""
    if i not in SUPPORT:
        return []
    key = lambda a: (a["name"], json.dumps(a["files"], sort_keys=True))
    used = {key(r["addition"]) for r in reruns(i, root) if r["result"] == "done" and not r.get("trial")}
    there = {key(a): a for a in [*local, *(r["addition"] for p in sorted(root.glob("*/checks")) for r in reruns(p.parent.name, root))]}
    new = [a for k, a in sorted(there.items()) if k not in used and set(READS[i]) & set(a["files"])]
    return [("new data", {"en": f"New material: {a['name']}, version {a['version']}, of {a['date']}.", "ru": f"Новые материалы: {a['name']}, версия {a['version']}, {a['date']}."}, a.get("url", "")) for a in new]


# ---------- is the card complete ----------
def pair(x):
    return isinstance(x, dict) and all(isinstance(x.get(k), str) and x[k].strip() for k in ("en", "ru"))


def entry(i, root=CARDS):
    """The full entry of one question in prose, or None."""
    p = root / i / "README.md"
    return p.read_text(encoding="utf8") if p.is_file() else None


SAID = re.compile(rf"\*\*Verdict(?: by the first rule)?: ({'|'.join(VERDICTS + ('closed',))})\b")
SAID_OTHERWISE = {"S6": "\n**Holds.** ", "S8": "By the rule it holds", "P3": "All four are **closed"}  # older entries with other words; a new one cannot be added here


def entry_problems(i, c, text):
    """The entry exists, is about this question, and gives the verdict of the card."""
    if text is None:
        return [f"no entry: write hypotheses/{i}/README.md"]
    out = [] if text.startswith(f"# {i}. ") else [f"README.md: the first line must be '# {i}. ' and the question"]
    said = set(SAID.findall(text)) or {v for v in VERDICTS + ("closed",) if v in SAID_OTHERWISE.get(i, "").lower() and SAID_OTHERWISE[i] in text}
    if c["status"] == "planned":
        return out + ["README.md: a planned test has no verdict yet"] * bool(said)
    if not said:
        out.append(f"README.md: write '**Verdict: {c['verdict']}.**'")
    return out + [f"README.md says '{v}', the card says '{c['verdict']}'" for v in sorted(said - {c["verdict"]})]


def in_log(m, text):
    """Is this number, in one of the usual spellings, in the entry?"""
    v = m["value"]
    a = abs(v)
    forms = [m["shown"]] if m.get("shown") else [f"{a:g}", f"{a:.2f}", f"{a:.3f}", f"{100 * a:.0f}%", f"{100 * a:.1f}%"]
    return any(re.search(rf"(?<![\d.]){re.escape(f)}(?!\d)", text) for f in forms)


INTERVAL = re.compile(r"([+−-]?\d*\.?\d+)(%?)(?: mm)? \[([+−-]?\d*\.?\d+); ([+−-]?\d*\.?\d+)\]")


def own_rows(i, text):
    """A log note without the table rows that begin with the name of another entry: `| T7 | ...` speaks of T7 only."""
    return "\n".join(l for l in text.split("\n") if not (m := re.match(r"\| ([A-Z]\d+) \|", l)) or m[1] == i)


def wrong_intervals(c, text, earlier=False):
    """Intervals in prose that belong to a number of this card but have other ends. One step in the last written digit is allowed for rounding.
    With `earlier`, numbers of an earlier count are right too: a log note keeps the numbers of its time."""
    seen, known = {}, [(k, x) for k, x in c["metrics"].items() if x.get("low") is not None and x.get("high") is not None]
    if earlier:
        old = [(k, v) for b in c.get("before", []) for k, v in b["numbers"].items()]
        known += [(k, dict(value=v, low=lo, high=hi)) for k, (v, lo, hi) in old if lo is not None and hi is not None]
    for m in INTERVAL.finditer(text):
        raw = [m[1], m[3], m[4]]
        step = [10.0 ** -len(x.partition(".")[2]) for x in raw]
        want = [float(x.replace("−", "-")) for x in raw]
        ends = [
            (name, [abs(k * x[z] - w) <= s * r + 1e-9 for z, w, s, r in zip(("value", "low", "high"), want, step, (0.5, 1, 1))])
            for name, x in known
            for k in [100 if m[2] or max(map(abs, want)) > 1.5 and abs(x["value"]) <= 1 else 1]
        ]
        for j, e in ends:
            if e[0]:
                seen.setdefault(j, []).append((all(e), m[0]))
    # the same value may also stand there for another sample, so one right interval is enough
    right = {t for found in seen.values() for ok, t in found if ok}
    bad = {t for found in seen.values() if not any(ok for ok, _ in found) for _, t in found} - right
    return [f"the interval {t} is not the one in the card" for t in sorted(bad)]


def counts(cards):
    """How many entries there are and what came out. Printed, never written into a file: two pull requests would both change it."""
    n = lambda v: sum(c["verdict"] == v for c in cards.values() if c["status"] != "planned")
    say = ", ".join(f"{n(v)} {v}" for v in VERDICTS + ("closed",))
    return f"{sum(c['status'] != 'planned' for c in cards.values())} entries: {say}"


def made_with_problems(i, c):
    """What a repeat needs to know. "not recorded" is an honest answer for old entries, not for a new one."""
    w, out = c.get("made_with"), []
    if not isinstance(w, dict):
        return ["made_with is missing: programs, data, seed, hardware and language models"]
    if not w.get("programs") or not all(isinstance(v, str) and v for v in w["programs"].values()):
        out.append("made_with: name the programs with their versions")
    if w.get("programs_from") not in ("check", "working copy", NOT_RECORDED):
        out.append("made_with: programs_from must be check, working copy or not recorded")
    if not w.get("data") or not all(all(d.get(k) for k in ("name", "version", "md5")) for d in w["data"]):
        out.append("made_with: every dataset needs name, version and md5")
    if not w.get("seed") or "hardware" not in w or w["hardware"] is not None and not pair(w["hardware"]):
        out.append("made_with: write the seed, and the hardware or null")
    if not isinstance(w.get("llm"), list):
        return out + ["made_with: llm must be a list, empty if no language model took part"]
    if c["needs"].get("tokens") and not w["llm"]:
        out.append("made_with: the card needs model calls but names no language model")
    for m in w["llm"]:
        out += [f"made_with: llm: {k} missing" for k in LLM if k not in m or m[k] == ""]
        if m.get("role") not in ROLES or m.get("used") not in ("yes", NOT_RECORDED):
            out.append(f"made_with: llm: role must be one of {', '.join(ROLES)}; used must be yes or not recorded")
        if m.get("note") is not None and not pair(m["note"]):
            out.append("made_with: llm: note in English and Russian, or null")
        if i not in OLD_CARDS:
            out += [f"made_with: llm: {k} must be recorded in a new entry" for k in LLM if m.get(k) == NOT_RECORDED]
    if i not in OLD_CARDS and NOT_RECORDED in w["programs"].values():
        out.append("made_with: the versions must be recorded in a new entry")
    return out


# ---------- the words of the page ----------
PAGE = ("title", "answer", "why", "claim", "yes_if", "no_if", "rule_timing", "result", "meaning", "doubt")
SIZES = ("base", "train", "tune", "test", "counts")  # searched among, learned from, tuned on, tested on, the result in whole numbers
GOALS = ("found_in_ten", "found_first", "join_vs_copy", "own_vs_other", "copies_removed", "pairs_right", "place_right", "false_pairs", "text_restored", "piece_named", "signs_read", "shape_error", "relief", "new_joins", "check")
STAGES = ("sources", "reading", "search", "copies", "eyes", "museum", "text")  # where in the work a question stands; "text": naming and restoring a text
ICONS = ("pieces", "photo", "text", "search", "list", "compare", "shuffle", "judge", "scan3d", "measure", "train", "count", "lock")
NODES = ("input", "action", "baseline", "control", "result")
NUMBER = re.compile(r"(?<![\w.])[+−-]?\d+(?:\.\d+)?")


def figures(text, lang="en"):
    """The numbers in a text, without signs: `15,635` and `15 635` are one number, `0,4` is 0.4 in Russian. Dates and names such as T13 or K.5246 are left out."""
    text = re.sub(r"\d{1,2} [^\W\d]+ 20\d\d|\d\d\.\d\d\.20\d\d|\d{4}-\d\d-\d\d|\b[A-Za-z]+[.-]?\d+(?:[.,]\d+)*", " ", text)
    text = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}(?!\d))" if lang == "ru" else r"(?<=\d),(?=\d{3}(?!\d))", "", text)
    text = re.sub(r"(?<=\d),(?=\d)", ".", text) if lang == "ru" else text
    return [x.lstrip("+−-") for x in NUMBER.findall(text)]


def strings(x):
    if isinstance(x, dict):
        return [s for k, v in x.items() if k not in ("page", "ru", "picture", "made_with", "sources") for s in strings(v)]
    return [s for v in x for s in strings(v)] if isinstance(x, list) else [str(x)] if isinstance(x, (str, int, float)) else []


def same(shown, value):
    """Is `shown` this value, or the value out of 100, rounded to the digits that are shown? One step in the last digit is allowed for a half."""
    step = 10.0 ** -len(shown.partition(".")[2])
    return any(abs(float(shown) - k * abs(value)) <= 0.5 * step + 1e-6 for k in (1, 100))


def page_texts(p):
    """[(where, pair)] of everything a reader sees."""
    out = [(k, p[k]) for k in PAGE] + [("lost", p["lost"])] * bool(p.get("lost")) + [("goal", p["goal"]["label"]), ("scene", p["scene"]["idea"])]
    out += [(f"goal: {k}", p["goal"][k]["say"]) for k in ("before", "after", "target") if p["goal"].get(k)]
    out += [(f"step {n + 1}", s[k]) for n, s in enumerate(p["steps"]) for k in ("title", "text")]
    out += [(f"sizes: {k}", p["sizes"][k]["text"]) for k in SIZES]
    if plot := p.get("comparison"):
        out += [("comparison", plot.get("note"))]
        out += [("comparison label", bar.get("label")) for bar in plot["bars"]]
    out += [(f"chart: {key}", label) for key, label in p["chart"].get("labels", {}).items()]
    return out + [("flow", x["label"]) for x in p["flow"]["nodes"]] + [("chart", p["chart"][k]) for k in ("axis", "zero")]


def page_problems(c, text):
    """The page says in plain words what the card and its entry say in numbers: every number on it must come from there."""
    p, m, out = c.get("page"), c["metrics"], []
    if not isinstance(p, dict):
        return ["page is missing: the words for the web page, see hypotheses/README.md"]
    out += [f"page: {k} missing in English or Russian" for k in PAGE if not pair(p.get(k))]
    z = p.get("sizes") or {}
    no = [k for k in SIZES if not pair((z.get(k) or {}).get("text")) or not (z.get(k) or {}).get("source")]
    if no:
        out.append(f"page: sizes: a text in English and Russian and its source are missing for {', '.join(no)}")
    if out:
        return out
    out += [f"page: title: more than 70 characters in {l}" for l in ("en", "ru") if len(p["title"][l]) > 70]
    g, f = p["goal"], p["flow"]
    if g["kind"] not in GOALS or g["direction"] not in ("up", "down"):
        out.append(f"page: goal: kind must be one of {', '.join(GOALS)}; direction up or down")
    if c.get("stage") not in STAGES:
        out.append(f"stage must be one of {', '.join(STAGES)}")
    if not 3 <= len(p["steps"]) <= 5 or any(s["icon"] not in ICONS for s in p["steps"] + f["nodes"]):
        out.append(f"page: 3 to 5 steps, each with an icon from {', '.join(ICONS)}")
    ids = [x["id"] for x in f["nodes"]]
    if len(set(ids)) != len(ids) or any(x["role"] not in NODES for x in f["nodes"]) or any(e not in ids for pair_ in f["edges"] for e in pair_):
        out.append(f"page: flow: unknown node, or a role not in {', '.join(NODES)}")
    elif sorted(ids) != sorted(ordered(ids, f["edges"])):
        out.append("page: flow: the arrows run in a circle")
    if any(k not in m or m[k]["value"] is None for k in p["chart"]["metrics"]):
        out.append("page: chart: a metric that is not in the card or has no number")
    known = [v for x in m.values() for v in (x.get("value"), x.get("low"), x.get("high")) if v is not None]
    known += [v for b in c.get("before", []) for x in b["numbers"].values() for v in x if v is not None] + [r["value"] for k in ("success", "failure", "controls") for r in c["rule"][k]]
    source = {float(x) for s in [text, *strings(c)] for x in figures(s)} | {float(x) for x in p.get("elsewhere", {})}  # {number: where it comes from}
    source |= {float(x) for k in SIZES for x in figures(z[k]["text"]["en"])}  # each of them names its own source
    if plot := p.get("comparison"):  # the bars: a small number is no exception here
        own = {float(x) for k in SIZES for x in figures(z[k]["text"]["en"])}
        total, bars = plot.get("total"), plot["bars"]
        for b in bars if total is not None else ():
            hits, v = b.get("count", -1), (m.get(b.get("metric")) or {}).get("value")
            if total not in own or not 0 <= hits <= total or not (hits in own if v is None else abs(hits / total - v) <= 0.000501):
                out.append(f"page: comparison: {hits} of {total} is neither in the texts of sizes nor the value of its metric")
        if total is None and any(b.get("metric") not in m for b in bars):
            out.append("page: comparison: a bar without a total needs a metric of the card")
    for k in ("before", "after", "target"):
        x = g.get(k)
        if x and x.get("metric") and (x["metric"] not in m or m[x["metric"]]["value"] != x["value"]):
            out.append(f"page: goal: {k} is not the number of the metric {x['metric']}")
        if x and not x.get("metric") and not any(abs(abs(x["value"]) - abs(v)) < 1e-9 or abs(abs(x["value"]) - abs(v) / 100) < 1e-9 for v in [*known, *source]):
            out.append(f"page: goal: {k}: {x['value']} is neither in the card nor in its README.md")
    for where, t in page_texts(p):
        if not pair(t):
            out.append(f"page: {where} missing in English or Russian")
            continue
        got = {l: figures(t[l], l) for l in ("en", "ru")}
        for l, xs in got.items():
            free = [x for x in xs if not (float(x) <= 12 and "." not in x or x in ("50", "100")) and not any(same(x, v) for v in known) and not any(same(x, v) for v in source)]
            out += [f"page: {where}: {x} is neither in the card nor in its README.md" for x in free if l == "en" or x not in got["en"]]
        a, b = ({float(x) for x in got[l] if (float(x) > 12 or "." in x) and x not in ("50", "100")} for l in ("en", "ru"))
        if a != b:
            out.append(f"page: {where}: English and Russian give different numbers: {sorted(a ^ b)}")
    x = m[c["plan"]["measure"]]
    v = x["value"]
    parts = [int(a) / int(b) for a, b in re.findall(r"(\d+) (?:[a-z]+ )?of (?:the )?([1-9]\d*)", p["result"]["en"])]
    if v and not any(abs(v - q) < 0.006 for q in parts) and not in_log(x, p["result"]["en"]) and not any(same(x, v) for x in figures(p["result"]["en"] + " " + p["answer"]["en"])):
        out.append("page: result does not give the deciding number")
    return out


def ordered(ids, edges):
    """The nodes in an order that follows the arrows; shorter than `ids` if there is a circle."""
    out, left = [], list(ids)
    while ready := [i for i in left if not any(b == i and a in left for a, b in edges)]:
        out, left = out + ready, [i for i in left if i not in ready]
    return out


def saw(i, c, root=ROOT):
    """Checksums of what each reviewer must have seen. A later change of it makes the review void."""
    data, code = files(c, i)
    return dict(critic=rule_hash(c), code=digest(code, root), verifier=digest(data, root))


def reviewer_problems(i, c, root=ROOT):
    """Three different reviewers, in order, each of whom saw the present state and said go. A planned test may still wait for them."""
    r, out = c.get("reviewers") or {}, []
    out += [f"reviewers: unknown role {k}" for k in r if k not in REVIEWERS]
    if c["status"] != "planned":
        out += [f"reviewers: the {k} is missing, see REVIEWERS.md" for k in REVIEWERS if not r.get(k)]
        if not files(c, i)[1]:
            out.append("reviewers: name the code of the test in 'code', or nobody can have reviewed it")
    have = [k for k in REVIEWERS if r.get(k)]
    now = saw(i, c, root) if have else {}
    for k in have:
        x = r[k]
        out += [f"reviewers: {k}: {f} missing" for f in ("by", "date", "saw") if not x.get(f)]
        if x.get("kind") not in ("person", "model"):
            out.append(f"reviewers: {k}: kind must be person or model")
        if x.get("kind") == "model":
            out += [f"reviewers: {k}: {f} missing" for f in ("model", "effort", "program_version") if x.get(f) in (None, "", NOT_RECORDED)]
        if x.get("decision") != "go" and c["status"] != "planned":
            out.append(f"reviewers: the {k} did not say go")
        if not isinstance(x.get("findings"), list) or not all(isinstance(f, dict) and f.get("what") and f.get("answer") for f in x["findings"]):
            out.append(f"reviewers: {k}: findings must be a list, each with 'what' and 'answer'")
        if x.get("saw") and x["saw"] != now[k]:
            out.append(f"reviewers: the {dict(critic='rule', code='code', verifier='table')[k]} changed after the {k} saw it, review it again")
        date.fromisoformat(x.get("date") or "")
    names = [str(r[k].get("by")).strip().lower() for k in have]
    if len(set(names)) < len(names) or c["author"].strip().lower() in names:
        out.append("reviewers: three different reviewers are needed, none of them the author")
    days = [r[k]["date"] for k in have]
    if days != sorted(days) or r.get("critic") and c["status"] != "planned" and r["critic"]["date"] > c["first_done"]:
        out.append("reviewers: the order is critic, count, verifier; the critic comes before the result")
    if r.get("code") and not r["code"].get("ran"):
        out.append("reviewers: code: say what was run")
    if r.get("verifier"):
        v, m = r["verifier"], c["plan"]["measure"]
        mine, theirs = (v.get("numbers") or {}).get(m), c["metrics"][m]["value"]
        if mine is None or theirs is None or abs(mine - theirs) > 0.001 * max(1, abs(theirs)):
            out.append(f"reviewers: the verifier's own number for {m} is missing or differs from the card")
        if v.get("verdict") != c["verdict"]:
            out.append("reviewers: the verifier came to another verdict")
    return out


PLANNED = {"en": "not counted yet", "ru": "ещё не считали"}


def problems(i, c, root=ROOT, text=None):
    """Everything wrong with one card, and with its entry if the text is given."""
    out = []
    try:
        if c["id"] != i:
            out.append("the id differs from the folder name")
        out += [f"step missing in English or Russian: {s}" for s in STEPS if not pair(c.get(s))]
        if c["track"] not in TRACKS:
            out.append("unknown track")
        if c["status"] not in STATUS:
            out.append("unknown status")
        for b in c.get("before", []):  # numbers of an earlier count, kept beside the new ones
            if not pair(b.get("why")) or not b.get("date") or b.get("verdict") not in VERDICTS + ("closed",) or not set(b.get("numbers", {})) <= set(c["metrics"]):
                out.append("before: needs a date, a reason, the old verdict and old numbers of known metrics")
        for r in c["rivals"]:
            if not pair(r["what"]) or not pair(r["how"]) or r.get("metric") and r["metric"] not in c["metrics"]:
                out.append("a rival explanation needs 'what', 'how' it was checked, and a known metric or null")
        if not c["rivals"]:
            out.append("name at least one other explanation")
        if c["status"] != "planned":
            out += made_with_problems(i, c)
        p, m = c["plan"], c["metrics"]
        out += [f"plan: {k} missing" for k in ("data", "unit", "power") if not pair(p.get(k))]
        if p["measure"] not in m:
            out.append("plan: the measure is not among the metrics")
        if not isinstance(p.get("smallest_effect"), (int, float)):
            out.append("plan: smallest_effect must be a number")
        if not (p.get("variants") is None or isinstance(p["variants"], int) and p["variants"] > 0):
            out.append("plan: variants must be a count, or null if it was not written down")
        for k, x in m.items():
            v, lo, hi = (x.get(z) for z in ("value", "low", "high"))
            if not pair(x.get("label")):
                out.append(f"metric {k}: label missing")
            if lo is not None and hi is not None and v is not None and not lo <= v <= hi:
                out.append(f"metric {k}: the value is outside its interval")
            if v is None and c["status"] == "runs" and not x.get("not_measured"):
                out.append(f"metric {k}: no value")
        for part in ("success", "failure", "controls"):
            for r in c["rule"][part]:
                if set(r) != {"metric", "bound", "op", "value"} or r["metric"] not in m or r["bound"] not in BOUNDS or r["op"] not in OPS:
                    out.append(f"rule: bad condition in {part}")
                elif not isinstance(r["value"], (int, float)) or isinstance(r["value"], bool):
                    out.append(f"rule: {part} must compare with a number")
        s = c.get("second_rule")
        if s:  # a rule changed after a result is shown beside the first one, it never replaces it
            if not pair(s.get("note")) or any(r["metric"] not in m or r["bound"] not in BOUNDS or r["op"] not in OPS for k in ("success", "controls", "failure") for r in s[k]):
                out.append("second_rule needs a note and conditions like those of the rule")
            elif s["verdict"] != verdict(dict(c, rule=s)):
                out.append(f"the second rule gives '{verdict(dict(c, rule=s))}', not '{s['verdict']}'")
        if not c["rule"]["success"] or not c["rule"]["failure"]:
            out.append("rule: say what counts as success and what counts as failure")
        if out:
            return out
        got = verdict(c)
        if c["verdict"] != got and not (i in OLD_CARDS and pair(c.get("verdict_differs"))):
            out.append(f"the verdict says '{c['verdict']}', the rule gives '{got}'")
        if c["verdict"] == got and c.get("verdict_differs"):
            out.append("verdict_differs is written, but the verdicts agree")
        if c["verdict"] not in VERDICTS + ("closed",) or c["verdict"] == "closed" and i not in OLD_CARDS:
            out.append("the verdict must be holds, fails or not proven")
        if i in OLD_CARDS and c.get("prereg"):
            out.append("an old entry cannot become preregistered afterwards")
        if i not in NO_REVIEWERS:
            out += reviewer_problems(i, c, root)
        data, code = files(c, i)
        out += [f"file missing: {f}" for f in data + code if not (root / f).is_file()]
        have = [k for k, x in m.items() if x.get("compute")]
        if c["status"] in ("runs", "partial") and p["measure"] not in have:
            out.append("status says it can be recounted, but the deciding number has no 'compute'")
        if c["status"] == "runs" and not c["full"]["steps"]:
            out.append("status 'runs' needs the steps from the open data")
        if parser(c) not in ("old", "new"):
            out.append("full: parser must be old or new")
        out += [f"step not allowed: {s}" for s in c["full"]["steps"] if not RUN.fullmatch(s)]
        for r in c.get("review", []):
            if r["reason"] not in HAND or not pair(r["note"]):
                out.append("review: unknown reason or no note")
        date.fromisoformat(c["first_done"])
        out += [f"source needs text and url: {s}" for s in c["sources"] if not s.get("text") or not str(s.get("url", "")).startswith("https://")]
        if c["status"] == "planned" and any(v is not None for x in numbers(c).values() for v in x):
            out.append("a planned test has no numbers yet")
        if c["status"] == "planned":  # nothing that was counted may hide behind this word
            if any(len((root / f).read_text(encoding="utf8").split()) > 1 for f in data if (root / f).is_file()):
                out.append("a planned test has rows in its table, so it was counted")
            if recorded(i, root / "hypotheses"):
                out.append("a planned test has recorded checks, so it was counted")
            if any(c[k] != PLANNED for k in ("result", "conclusion")):
                out.append(f"result and conclusion of a planned test must say '{PLANNED['en']}' and nothing else")
            if any(re.search(r"(?<![\w-])\d", t) for k in ("answer", "result") for t in c.get("page", {}).get(k, {}).values()):
                out.append("the answer and the result on the page of a planned test may not give numbers")
        if text is not None and c["status"] != "planned":
            for k, x in m.items():
                if x.get("value") is not None and not x.get("from_table") and not in_log(x, text):
                    out.append(f"metric {k}: {x.get('shown', x['value'])} is not in README.md")
            out += ["README.md: " + x for x in wrong_intervals(c, text)]
            out += page_problems(c, text)
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        out.append(f"card is not complete: {type(e).__name__} {e}")
    return out


def rerun_problems(name, c, card):
    """Problems of one count with added material. What follows from its numbers is worked out again here."""
    out = []
    try:
        if not re.fullmatch(rf"{c['date']}-{re.escape(c['by'].lower())}-added-{re.escape(c['addition']['name'])}-{c['to']}(-\d+)?\.json", name):
            out.append("name it YYYY-MM-DD-account-added-NAME-MODE.json")
        if date.fromisoformat(c["date"]) < date.fromisoformat(card["first_done"]):
            out.append("older than the test itself")
        if c["to"] not in SUPPORT.get(card["id"], ()):
            out.append(f"{card['id']} cannot be counted with added material for {c['to']}")
        out += [f"addition: {k} missing" for k in ("name", "version", "source", "licence", "date", "files") if not c["addition"].get(k)]
        out += [f"empty: {k}" for k in ("base", "sizes", "dropped", "run", "rule_sha256", "commit", "code_sha256", "programs") if k not in c]
        if bool(c.get("trial")) != (not set(c["base"].values()) <= {d["md5"] for d in card["made_with"]["data"]}):
            out.append("it was not counted from the open data that the card names, so it must be marked as a trial" if not c.get("trial") else "marked as a trial, but the data are those of the card")
        if c["to"] == "test":
            if set(c["tested"]) != {"count", "sha256"} or not c["tested"]["count"] or not re.fullmatch("[0-9a-f]{64}", c["tested"]["sha256"]):
                out.append("a test on new tablets must say how many numbers it used up, with one checksum of them all, and not list them")
            if not all(isinstance(c[k], int) for k in ("tested_before", "tested_unknown")):
                out.append("a test on new tablets must say what was tested before")
        if c["result"] == "started":
            return out + ["a run without a result holds no numbers"] * ("numbers" in c)
        if c["result"] != "done":
            return out + ["result must be started or done"]
        for q, m in list(c["numbers"].items()) + [("change", c["change"])]:
            out += [f"{q}: {k}: the value is outside its interval" for k, (v, lo, hi) in m.items() if None not in (v, lo, hi) and not lo - 0.0011 <= v <= hi + 0.0011]
        if set(c["numbers"]) != {"old_before", "old_now"} | ({"new"} if c["to"] == "test" else set()):
            out.append("numbers of old and new tablets must stand apart")
            return out
        said, alone = rerun_verdict(card, c)
        if c["verdict"] != said:
            out.append(f"the verdict does not follow from the numbers, the rule and the number of tablets (at least {FEWEST})")
        if c["independent"] != alone:
            out.append("only new tablets under a frozen program, enough of them and never tested before, are an independent check")
        if c["rule_sha256"] == rule_hash(card) and c["rule"] != card["rule"]:
            out.append("the rule is not the one of the card")
        if c["to"] != "train" and c["model_md5"] and c["model_md5"]["before"] != c["model_md5"]["now"]:
            out.append("the program was not frozen")
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        out.append(f"not complete: {type(e).__name__} {e}")
    return out


def check_problems(name, c, card):
    """Problems of one recorded rerun."""
    if c.get("kind") == ADDED:
        return rerun_problems(name, c, card)
    out = []
    try:
        if name != f"{c['date']}-{c['by'].lower()}.json" and not re.fullmatch(rf"{c['date']}-{re.escape(c['by'].lower())}-\d+\.json", name):
            out.append("name it YYYY-MM-DD-account.json")
        if date.fromisoformat(c["date"]) < date.fromisoformat(card["first_done"]):
            out.append("older than the test itself")
        if c["result"] not in ("match", "mismatch", "partial", "other model") or c["scope"] not in ("table", "full", "answers"):
            out.append("result must be match, mismatch, partial or other model; scope must be table, full or answers")
        if c["result"] == "other model" or c["scope"] == "answers":
            out += [f"llm: {k} missing" for k in ("model", "effort", "program", "program_version") if (c.get("llm") or {}).get(k) in (None, "", NOT_RECORDED)]
        out += [f"empty: {k}" for k in ("commit", "data_sha256", "code_sha256", "rule_sha256", "numbers") if k not in c]
    except (KeyError, TypeError, ValueError) as e:
        out.append(f"not complete: {type(e).__name__} {e}")
    return out


# ---------- was the rule there first ----------
def git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def prereg(i, c):
    """(ok, text). ok is None if this clone cannot tell."""
    p = c["prereg"]
    sha, n = p["plan_commit"], re.search(r"/pull/(\d+)", p["draft_pr"])
    if not re.fullmatch(r"[0-9a-f]{40}", sha) or not n:
        return False, "plan_commit must be a full commit id and draft_pr a link to the pull request"
    head = "HEAD"
    if git("cat-file", "-e", sha) is None or git("merge-base", "--is-ancestor", sha, "HEAD") is None:
        # a squash merge drops the branch, but GitHub keeps the last state of every pull request under this name
        if git("fetch", "-q", "origin", f"refs/pull/{n[1]}/head") is None or git("cat-file", "-e", sha) is None:
            return None, "the plan commit is not in this clone and could not be fetched"
        head = "FETCH_HEAD"
    if git("merge-base", "--is-ancestor", sha, head) is None:
        return False, "the plan commit does not come before the result"
    old = git("show", f"{sha}:hypotheses/{i}/card.json")
    if not old:
        return False, "there is no card in the plan commit"
    old = json.loads(old)
    if any(v is not None for m in numbers(old).values() for v in m):
        return False, "the card already had numbers when the plan was recorded"
    if i not in NO_REVIEWERS and (old.get("reviewers", {}).get("critic") or {}).get("decision") != "go":
        return False, "the critic had not said go when the plan was recorded"
    if not rule_hash(old) == rule_hash(c) == p["rule_sha256"]:
        return False, "the rule or the measure is not the one in the plan commit"
    return True, "recorded before the result, unchanged since"


def all_problems():
    cards, out = load(), []
    out += [f"hypotheses/{p.name}: a folder without card.json" for p in sorted(CARDS.iterdir()) if p.is_dir() and p.name not in cards]
    notes = [(p.name, p.read_text(encoding="utf8")) for p in sorted((ROOT / "log").glob("2*.md"))]
    for i, c in cards.items():
        out += [f"hypotheses/{i}/card.json: {x}" for x in problems(i, c, text=entry(i) or "")]
        out += [f"hypotheses/{i}: {x}" for x in entry_problems(i, c, entry(i))]
        about = [(n, t) for n, t in notes if re.search(rf"\b{i}\b", t)]
        day = about[-1][0][:10] if about else ""  # older notes keep the numbers of their day; two notes of one day may tell a correction
        if day and all(isinstance(x, dict) for x in c["metrics"].values()):
            out += [f"log/{day}: {i}: {x}" for x in wrong_intervals(c, own_rows(i, "\n".join(t for n, t in about if n.startswith(day))), earlier=True)]
        for p in sorted((CARDS / i / "checks").glob("*.json")):
            out += [f"{p.relative_to(ROOT)}: {x}" for x in check_problems(p.name, json.loads(p.read_text(encoding="utf8")), c)]
    return out


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "hash":
        print(rule_hash(load()[sys.argv[2]]))
        sys.exit()
    if len(sys.argv) == 3 and sys.argv[1] == "saw":
        print(json.dumps(saw(sys.argv[2], load()[sys.argv[2]]), indent=1))
        sys.exit()
    bad = all_problems()
    print(*bad, sep="\n", end="\n" if bad else "")
    if sys.argv[1:] == ["prereg"] and not bad:
        for i, c in load().items():
            if c.get("prereg"):
                ok, why = prereg(i, c)
                print(f"{i}: {why}")
                if ok is False:
                    bad.append(why)
    print(counts(load()))
    print(len(load()), "cards,", len(bad), "problems")
    sys.exit(bool(bad))
