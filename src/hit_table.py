"""One row per query of the test part, without fragment numbers -> work/results/T13.csv.

group: a number for each tablet (an artificial cut has the number of the real tablet it imitates). set: join | cut. type: + | (+) | mixed | unknown | cut.
Places of the right answer: triples and simple (shared signs), babylonian and hittite (the search trained on one or the other language);
only_queries and all_shuffled (the Babylonian model, signs shuffled). foreign: 1 if the partner of another tablet is in the first ten.
Empty = the partner was not among the candidates, so it counts as not found; the controls have no value for artificial cuts."""

import csv, json
import numpy as np
from hit_read import OUTER, WORK

J = lambda p: json.load(open(WORK / p))
A, B = J("results/simple-test.json"), J("results/strong-test.json")
SQ, SA = J("queries/results/strong-test.json")["akk strong"], J("all/results/strong-test.json")["akk strong"]
X = [x for x in J("tasks.json") if x["part"] == "test"]
Q = [x for x in X if x["kind"] == "join"]
g = np.random.default_rng(1).permutation(len(Q))
top = lambda q: {i for i, _ in B["akk strong"][q]["top"][:10]}
foreign = {Q[k]["q"]: int(bool(top(Q[k]["q"]) & set(Q[j]["answers"]))) for k, j in enumerate(g) if Q[k]["tablet"] != Q[j]["tablet"]}
num = {t: k + 1 for k, t in enumerate(np.random.default_rng(2).permutation(sorted({x["tablet"] for x in Q})))}
a = {**A["(a) shared triples, joins"], **A["    shared triples, artificial cuts"]}
a2 = {**A["    chains of 1-3 signs (the eBL baseline), joins"], **A["    chains of 1-3 signs, artificial cuts"]}
place = lambda d, q: d[q]["rank"] if q in d and d[q]["rank"] < 10**5 else ""
rows = []
for x in X:
    q, t = x["q"], set(x["answers"].values())
    ty = min(t).replace("order unknown", "unknown") if len(t) == 1 else "mixed"
    rows.append([num[x.get("like", x["tablet"])], x["kind"], ty, a[q], a2[q], place(B["akk strong"], q), place(B["hit strong"], q), place(SQ, q), place(SA, q), foreign.get(q, "")])
rows.sort(key=lambda r: (r[0], r[1] == "cut", r[3], r[4]))
with open(OUTER / "results" / "T13.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("group set type triples simple babylonian hittite only_queries all_shuffled foreign".split())
    w.writerows(rows)
