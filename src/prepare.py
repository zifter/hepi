"""Collects known pairs from the remarks in the records and splits them into dev and test (labels for T1 and the plain baseline)."""

import json, random, re, collections
from common import WORK, load, ngrams

F = load()
low = {i.lower(): i for i in F}
ID = r"(?:[A-Z][A-Za-z\-]*|\d{4},\d{4})\.\d+(?:\.[A-Za-z0-9\-]+)?"
TOK = re.compile(ID)
# direct statements only; '?', 'perhaps', 'maybe', 'not', 'cf.' are dropped
JOIN = re.compile(r"(?:^|[\n;,.]\s*|\s)(?:joins?\s+|\(\+\)\s*|\+/\(\+\)\s*|\+\s*)(" + ID + r")(\s*\(?\?)?")
DUPL = re.compile(r"(?:dupl?\.?|duplicates?|//)\s*(" + ID + r")(\s*\(?\?)?", re.I)
HEDGE = re.compile(r"perhaps|maybe|\bmay\b|might|could|possib|prob|\bnot\b|\bno\b|cf\.|similar|or\s*$|see", re.I)


def mentions(f, rx):
    for line in f["notes"]["text"].split("\n"):
        for m in rx.finditer(line):
            o = low.get(m[1].lower())
            if not o or o == f["_id"] or m[2] or HEDGE.search(line):
                continue
            # the '+' must refer to this fragment, not to another number on the line
            if TOK.search(line[: m.start()]) and rx is JOIN and not re.match(r"\s*\(?\+", line):
                continue
            yield o


pairs = {}
for f in F.values():
    for kind, rx in (("dupl", DUPL), ("join", JOIN)):
        for o in mentions(f, rx):
            pairs[tuple(sorted((f["_id"], o)))] = kind
G = {}


def g(i):
    if i not in G:
        G[i] = ngrams(F[i], (3,))
    return G[i]


drop = collections.Counter()
good = []
for (a, b), kind in sorted(pairs.items()):
    A, B = g(a), g(b)
    m = min(len(A), len(B))
    if m < 5:
        drop[kind, "too few signs"] += 1
        continue
    c = len(A & B) / m
    # near-total containment = one record repeats the other's text: a leak, not a find
    if c > 0.8:
        drop[kind, "text repeated"] += 1
        continue
    good.append(dict(a=a, b=b, kind=kind, containment=round(c, 3)))
# split by connected group, so that one tablet never lands in both dev and test
parent = {}


def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


for a, b in pairs:
    parent[find(a)] = find(b)
roots = sorted({find(p["a"]) for p in good})
random.Random(20261222).shuffle(roots)
test = set(roots[len(roots) // 2 :])
for p in good:
    p["split"] = "test" if find(p["a"]) in test else "dev"
json.dump(dict(pairs=good, all_known=[list(p) for p in pairs]), open(WORK / "pairs.json", "w"), indent=0)
print("pairs in remarks", collections.Counter(pairs.values()))
print("dropped", dict(drop))
print("usable", collections.Counter((p["kind"], p["split"]) for p in good), "groups", len(roots))
