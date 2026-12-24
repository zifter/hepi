"""Makes a small snapshot for a quick test of the whole path: whole tablet groups plus random fragments.

Usage: sample.py <number of fragments> <output folder>. Then set JOINS_DATA to that folder and JOINS_WORK to a new one.
The scores on such a sample mean nothing: fewer wrong candidates make the task much easier."""

import json, random, sys
from pathlib import Path
from claims import claims
from common import load

n, out = int(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
F = load()
par = {}


def find(x):
    par.setdefault(x, x)
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


for c in claims(F):
    if c["kind"] == "join" and c["a"] in F and c["b"] in F:
        par[find(c["a"])] = find(c["b"])
groups = {}
for i in sorted(par):
    groups.setdefault(find(i), []).append(i)
rg = random.Random(1)
order = sorted(groups.values())
rg.shuffle(order)
keep = set()
for m in order:
    if len(keep) < n // 2:
        keep |= set(m)
rest = sorted(set(F) - keep)
keep |= set(rg.sample(rest, max(0, min(len(rest), n - len(keep)))))
json.dump([F[i] for i in sorted(keep)], open(out / "fragments.json", "w"), ensure_ascii=False)
print("fragments", len(keep))
