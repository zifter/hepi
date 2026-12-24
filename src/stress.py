"""T1 stress tests: `bare` removes restorations in brackets, `memory` asks whether the model knows the fragment by heart.

Usage: stress.py <bare|memory> [model]"""

import json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import agent
from common import JOBS, RESULTS, clean_atf

MODEL = (sys.argv + ["", ""])[2] or "opus"


def bare(atf):
    """Everything inside [ ] (restored, maybe from the partner) -> [...]; a bracket can span lines."""
    out, depth, buf = [], 0, clean_atf(atf)
    for line in buf.split("\n"):
        s, depth = "", 0
        if line.startswith("@"):
            out.append(line)
            continue
        for ch in line:
            if ch == "[":
                if not depth:
                    s += "[...]"
                depth = 1
            elif ch == "]":
                if not depth:
                    s = re.match(r"\S*\s?", s)[0] + "[...]"  # the bracket was opened earlier
                depth = 0
            elif not depth:
                s += ch
        out.append(re.sub(r"\([^)]*\)", "", s))
    return "\n".join(out)


def memory(r):
    t = clean_atf(agent.F[r["q"]]["atf"])[:3500]
    p = (
        'This is a transliteration of one cuneiform fragment. From memory: what is its museum number, and which museum numbers join it (same tablet)? Give your best guesses even if unsure. Return ONLY JSON {"number": "..", "joins": [".."]}\n\n'
        + t
    )
    with tempfile.TemporaryDirectory() as cwd:
        o = subprocess.run(
            [
                "claude",
                "-p",
                "--model",
                MODEL,
                "--restricted",
                "--tools",
                "",
                "--strict-mcp-config",
                "--disable-slash-commands",
                "--no-session-persistence",
                "--system-prompt",
                agent.SYSTEM,
                "--output-format",
                "json",
            ],
            input=p,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=300,
        )
    n = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())
    try:
        a = json.loads(o.stdout)["result"]
    except Exception as e:
        return dict(q=r["q"], error=repr(e))
    ids = {n(x) for x in re.findall(r"[A-Za-z][A-Za-z\-]*[ .]*\d+(?:[-,.]\d+)*", a)}
    return dict(q=r["q"], own=n(r["q"]) in ids, pair=any(n(t) in ids for t in r["truth"]), answer=a[:200])


if __name__ == "__main__":
    rows = agent.sample("test", 55)
    if sys.argv[1] == "bare":
        agent.clean_atf = bare
        agent.RAW = RESULTS / "raw" / "bare"
        agent.RAW.mkdir(exist_ok=True)
        fn = lambda r: agent.run(r, MODEL)
    else:
        fn = memory
    with ThreadPoolExecutor(JOBS) as ex:
        rs = list(ex.map(fn, rows))
    bad = [r for r in rs if "error" in r]
    print(sys.argv[1], "errors", len(bad), bad[:2])
    ok = [r for r in rs if "error" not in r]
    if sys.argv[1] == "bare":
        rk = [next((k for k, d in enumerate(r["ranking"], 1) if d in r["truth"]), 99) for r in ok]
        res = {"n": len(ok), "ranks": {r["q"]: k for r, k in zip(ok, rk)}, **{f"top{t}": sum(k <= t for k in rk) for t in (1, 3, 10)}}
    else:
        res = {
            "n": len(ok),
            "own": sum(r["own"] for r in ok),
            "pair": sum(r["pair"] for r in ok),
            "hits": [r for r in ok if r["own"] or r["pair"]],
        }
    json.dump(res, open(RESULTS / f"stress-{sys.argv[1]}.json", "w"), ensure_ascii=False, indent=1)
    print({k: v for k, v in res.items() if k != "ranks"})
