"""Controls that destroy the text and compute everything again, on the test part.

  hit_shuffle.py queries    surviving signs shuffled inside every query (the other fragments stay intact, so shuffled texts recognise each other)
  hit_shuffle.py all        the same for every fragment: only the set of signs of a fragment is left

Works in a folder of its own inside work/hittite; the models stay the same."""

import json, os, pickle, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from hit_read import WORK
from hit_pieces import fake_record

mode, part = sys.argv[1], "test"
O = WORK / mode
(O / "results").mkdir(parents=True, exist_ok=True)
P = pickle.load(open(WORK / "parse.pkl", "rb"))
rg = np.random.default_rng(3)
X = [x for x in json.load(open(WORK / "tasks.json")) if x["part"] == part and (x["kind"] == "join" or mode == "all")]
for i in sorted(P) if mode == "all" else [x["q"] for x in X]:
    t = [k for l in P[i] for k in l["toks"] if k[1] and "X" not in k[1]]
    v = [(k[0], k[1]) for k in t]
    for k, j in zip(t, rg.permutation(len(t))):
        k[0], k[1] = v[j]
pickle.dump(P, open(O / "parse.pkl", "wb"), 4)
json.dump([fake_record(i, P[i]) for i in sorted(P)], open(O / "fragments.json", "w"), ensure_ascii=False)
keep = {x["q"] for x in X}
json.dump([p for p in json.load(open(WORK / "labels.json")) if p["split"] == part and p["a"] in keep], open(O / "labels.json", "w"))
for f in ("pairs.json", "test-exclude.json", "tasks.json", "tablets.json", "model-akk.pkl", "model-hit.pkl"):
    shutil.copy(WORK / f, O / f)
for step in ("feats", "score"):
    subprocess.run([sys.executable, str(Path(__file__).with_name("hit_strong.py")), step, part], check=True, env={**os.environ, "HITTITE_COPY": mode})
