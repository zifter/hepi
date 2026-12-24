"""For maintainers: packs the newer eBL signs and joins into one small archive for a GitHub release. See docs/release.md.

Usage: make_start_extra.py <all-signs.json.gz> <joins.jsonl> <output.zip>
Removed on purpose: who made a join, when, and all remarks. What stays: fragment numbers, signs, and which pieces touch."""

import gzip, hashlib, json, sys, zipfile
from pathlib import Path

README = """Newer signs and joins from the electronic Babylonian Library (eBL), https://www.ebl.lmu.de/

signs.json  {fragment number: signs}. Restored signs are NOT marked in this collection.
joins.json  [[[number, ...], ...], ...]: one entry per tablet; numbers in one inner list touch, a gap lies between inner lists.
            A pair that is missing here may still be a join.

Texts and joins are the work of the eBL team and many contributing scholars. They have not reviewed this selection.
Licence: CC BY-NC-SA 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/
Changes: format only; names, dates and remarks were left out.
"""
signs, joins, out = map(Path, sys.argv[1:4])
S = {r["_id"]: r["signs"] for r in json.load(gzip.open(signs))}
T = set()
for l in open(joins, encoding="utf8"):
    g = [sorted({x["id"] for x in p}) for p in json.loads(l)["joins"]]
    if sum(map(len, g)) > 1:
        T.add(json.dumps(g, ensure_ascii=False))
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for n, t in (
        ("README.txt", README),
        ("signs.json", json.dumps(S, ensure_ascii=False)),
        ("joins.json", "[" + ",\n".join(sorted(T)) + "]"),
    ):
        z.writestr(n, t)
print(
    len(S), "fragments,", len(T), "tablets with joins,", out.stat().st_size, "bytes, sha256", hashlib.sha256(out.read_bytes()).hexdigest()
)
