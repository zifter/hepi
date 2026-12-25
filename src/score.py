"""T1 summary: search, simple model and agent on the same queries.

Usage: score.py <model> <effort>, as given to agent.py."""

import json, math, sys
from common import RESULTS
import agent

if len(sys.argv) != 3:
    sys.exit(__doc__)
model = "-".join(sys.argv[1:])
rows = agent.sample("test", 55)
C = {"search": [], "simple": [], "agent": []}
det = []
for r in rows:
    p = RESULTS / "raw" / f"{model}-{agent.re.sub(r'[^A-Za-z0-9.-]', '_', r['q'])}.json"
    if not p.exists():
        print("no answer for", r["q"])
        continue
    a = json.load(open(p))
    rk = lambda l: min((l.index(t) + 1 for t in r["truth"] if t in l), default=99)
    v = dict(zip(C, (rk(r["cands"]), rk(r["simple"]), rk(a["ranking"]))))
    for k in C:
        C[k].append(v[k])
    det.append(dict(q=r["q"], truth=r["truth"], ranks=v, agent_top3=a["ranking"][:3], confidence=a["confidence"], reason=a["reason"]))
n = len(det)
print("n", n)
summ = {k: {f"top{t}": sum(x <= t for x in v) for t in (1, 3, 10)} for k, v in C.items()}
for k, v in summ.items():
    print(k, {t: f"{x} ({x / n:.0%})" for t, x in v.items()})


def mcnemar(x, y, t):
    """Exact McNemar test (McNemar 1947): wins, losses, two-sided p."""
    b = sum(i <= t < j for i, j in zip(x, y))
    c = sum(j <= t < i for i, j in zip(x, y))
    m = b + c
    return b, c, min(1, 2 * sum(math.comb(m, k) for k in range(min(b, c) + 1)) / 2**m)


tests = {f"top{t}": mcnemar(C["agent"], C["simple"], t) for t in (1, 3, 10)}
print("agent against simple (won, lost, p)", tests)
for lo, hi in ((0, 0.5), (0.5, 0.8), (0.8, 1.01)):
    s = [d for d in det if lo <= d["confidence"] < hi]
    print(f"confidence {lo}-{hi}: right {sum(d['ranks']['agent'] == 1 for d in s)} of {len(s)}")
json.dump(
    dict(model=model, n=n, summary=summ, mcnemar=tests, details=det),
    open(RESULTS / f"agent-{model}.json", "w"),
    ensure_ascii=False,
    indent=1,
)
