"""T1: an agent reorders the same top 50. Numbers are hidden, order is shuffled, scholars' remarks are removed, no tools.

Usage: agent.py <dev|test> <number of queries> <model> <effort>. Needs the `claude` command line tool; every query costs tokens.
Every saved answer names the model that really answered, the effort, the version of the tool and the checksum of the prompt."""

import functools, hashlib, json, random, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from common import JOBS, RESULTS, WORK, clean_atf, load

F = load()
RAW = RESULTS / "raw"
RAW.mkdir(parents=True, exist_ok=True)
CAP = 3500
SYSTEM = "You are an expert Assyriologist who finds joins between cuneiform tablet fragments. Work only from the text given."
ASK = """Below is a QUERY fragment and 50 CANDIDATE fragments (C1..C50, random order). At least one candidate belongs to the SAME physical tablet as the query (a direct or indirect join). Others may share vocabulary, genre, or even be other copies of the same composition.

Judge: does the text continue or complement (same composition, same tablet or neighbouring section, broken lines that complete each other), compatible column layout, script, line length, dimensions, orthography? A long verbatim overlap means a DUPLICATE copy, not a join: the same tablet does not normally contain the same passage twice, though a small overlap at the break is possible.

Return ONLY JSON: {"ranking": ["C7", ... exactly 10 distinct candidates, best first], "confidence": 0-1 that the first is right, "reason": "one or two sentences"}
"""


def show(i, label):
    f = F[i]
    t = clean_atf(f["atf"])
    d = lambda k: f[k].get("value") or "?"
    if len(t) > CAP:
        t = t[:CAP] + "\n[... cut]"
    return f"=== {label} | script: {f['script']['period']} | width {d('width')} cm, height {d('length')} cm\n{t}\n"


def sample(split, n):
    """One query per connected group, only where the true partner is in the top 50."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            x = parent[x]
        return x

    for a, b in json.load(open(WORK / "pairs.json"))["all_known"]:
        parent[find(a)] = find(b)
    rows = [r for r in json.load(open(WORK / "cands.json")) if r["split"] == split and set(r["truth"]) & set(r["cands"])]
    random.Random(7).shuffle(rows)
    seen, out = set(), []
    for r in rows:
        g = find(r["q"])
        if g not in seen:
            seen.add(g)
            out.append(r)
    return out[:n]


@functools.cache
def cli():
    return subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()


def made_with(model, effort, text):
    """Without this nobody can tell later whether a test has to be repeated."""
    return dict(asked_as=model, effort=effort, program_version=cli(), prompt_sha256=hashlib.sha256((SYSTEM + "\n" + text).encode()).hexdigest()[:16])


def run(r, model, effort):
    path = RAW / f"{model}-{effort}-{re.sub(r'[^A-Za-z0-9.-]', '_', r['q'])}.json"
    if path.exists():
        return json.load(open(path))
    order = r["cands"][:]
    random.Random(r["q"]).shuffle(order)
    prompt = ASK + "\n" + show(r["q"], "QUERY") + "\n" + "\n".join(show(c, f"C{k}") for k, c in enumerate(order, 1))
    t0 = time.time()
    with tempfile.TemporaryDirectory() as cwd:  # empty folder: no project instructions and no data within reach
        p = subprocess.run(
            [
                "claude",
                "-p",
                "--model",
                model,
                "--effort",
                effort,
                "--restricted",
                "--tools",
                "",
                "--strict-mcp-config",
                "--disable-slash-commands",
                "--no-session-persistence",
                "--system-prompt",
                SYSTEM,
                "--output-format",
                "json",
            ],
            input=prompt,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=560,
        )
    try:
        o = json.loads(p.stdout)
        a = json.loads(re.search(r"\{.*\}", o["result"], re.S)[0])
        rk = [order[int(c[1:]) - 1] for c in dict.fromkeys(a["ranking"])][:10]
    except Exception as e:
        return dict(q=r["q"], error=repr(e), out=(p.stdout + p.stderr)[:400])
    res = dict(
        q=r["q"],
        truth=r["truth"],
        ranking=rk,
        confidence=a.get("confidence"),
        reason=a.get("reason"),
        sec=round(time.time() - t0),
        usage=o.get("usage"),
        models=list(o.get("modelUsage", {})),
        **made_with(model, effort, ASK),
    )
    json.dump(res, open(path, "w"), ensure_ascii=False)
    return res


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    split, n, model, effort = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    rows = sample(split, n)
    with ThreadPoolExecutor(JOBS) as ex:
        rs = list(ex.map(lambda r: run(r, model, effort), rows))
    for r in rs:
        if "error" in r:
            print("ERROR", r)
        else:
            u = r["usage"]
            k = next((k for k, d in enumerate(r["ranking"], 1) if d in r["truth"]), 0)
            print(
                r["q"],
                "rank",
                k or ">10",
                "confidence",
                r["confidence"],
                r["sec"],
                "s",
                {x: u.get(x) for x in ("input_tokens", "cache_creation_input_tokens", "output_tokens")},
                r["models"],
            )
