"""Writes docs/cards.js: everything the web page says about the hypotheses, taken from hypotheses/. Never edit that file by hand.

Usage: build_site.py          write it
       build_site.py --check  exit code 1 if it is out of date"""

import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.dont_write_bytecode = True
import cards as C

OUT = ROOT / "docs" / "cards.js"
FIRST = (1, 2, 3, 5, 10, 20, 50, 100, 200, 500, 1000)


def rows(i, file):
    p = C.CARDS / (file if "/" in file else f"{i}/{file}")
    with open(p, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def two(x):
    return [x["en"], x["ru"]]


def ten(R, cols):
    """Eight queries spread over the table: where the right piece stands in each list (0 = below the first ten)."""
    pick = [R[(k * len(R)) // 8 + len(R) // 16] for k in range(8)]
    return [[(int(float(r[c])) if float(r[c]) <= 10 else 0) for c in cols] for r in pick]


def picture(i, card):
    """Numbers for the drawing, small enough for the page."""
    p = card.get("picture")
    if not p:
        return None
    out = {"type": p["type"]}
    if p.get("example"):
        out["example"] = dict(p["example"], caption=two(p["example"]["caption"]))
    if p.get("gap"):  # a line with a hidden place, the answer of the program and the copy behind it
        out["gap"] = dict(p["gap"], caption=two(p["gap"]["caption"]))
    if p["type"] == "forest":  # drawn from the metrics
        return out
    R = [r for r in rows(i, p.get("file", "data.csv")) if all(r[k] == v for k, v in (p.get("where") or {}).items())]
    if p["type"] in ("curve", "ranks"):
        cols = list(p["columns"])
        x = [n for n in FIRST if n <= p.get("limit", 1000)]
        out.update(
            names=[two(v) for v in p["columns"].values()],
            x=x,
            y=[[round(sum(float(r[c]) <= n for r in R) / len(R), 3) for n in x] for c in cols],
            ten=ten(R, cols[:2]),
            n=len(R),
            type="curve",
        )
    elif p["type"] == "dist":
        V = {k: [float(r[p["column"]]) for r in R if (not p["kinds"] or r[p["kinds"]] == k) and r[p["column"]] not in ("", None)] for k in p["classes"]}
        every = sorted(x for v in V.values() for x in v)
        cut = lambda q: every[min(len(every) - 1, int(q * len(every)))]
        lo, hi = cut(0), cut(0.98)  # the longest tail goes into the last bar
        if p.get("line") is not None:
            lo, hi = min(lo, p["line"]), max(hi, p["line"])
        n, bars = 24, []
        for v in V.values():
            b = [0] * n
            for x in v:
                b[max(0, min(n - 1, int((x - lo) / (hi - lo or 1) * n)))] += 1
            bars.append([round(z / len(v), 3) for z in b])
        out.update(
            names=[two(v) for v in p["classes"].values()],
            n=[len(v) for v in V.values()],
            mid=[round(sorted(v)[len(v) // 2], 3) for v in V.values()],
            lo=round(lo, 3),
            hi=round(hi, 3),
            bars=bars,
            xlabel=two(p["xlabel"]),
            line=p.get("line"),
            higher=bool(p.get("higher")),
        )
    elif p["type"] == "words":
        by = p.get("by")
        groups = list(dict.fromkeys(r[by] for r in R)) if by else [""]
        order = {"main 60": 0, "A": 0, "possible": 0, "probable": 1, "no": 2, "touching join": 0, "join with a gap": 1, "copy": 2, "control": 9}
        groups.sort(key=lambda g: (order.get(g, 3), g))
        out.update(
            labels=[two(v) for v in p["labels"].values()],
            groups=[[GROUPS.get(g, [g, g]), [sum((not by or r[by] == g) and r[p["column"]] == k for r in R) for k in p["labels"]]] for g in groups],
        )
    return out


GROUPS = {
    "": ["all", "все"],
    "main 60": ["main list", "главный список"],
    "other 30": ["further pairs", "дополнительные"],
    "A": ["way A", "способ A"],
    "B": ["way B", "способ B"],
    "C": ["way C", "способ C"],
    "D": ["way D", "способ D"],
    "control": ["random", "случайные"],
    "possible": ["“possible”", "«возможно»"],
    "probable": ["“probable”", "«вероятно»"],
    "no": ["“certainly not”", "«точно нет»"],
    "touching join": ["touching joins", "касающиеся"],
    "join with a gap": ["joins with a gap", "с промежутком"],
    "copy": ["copies", "копии"],
}


def one(i, c):
    done = C.checks(i)
    lvl, why = C.level(c, done)
    names = {k: two(m["label"]) for k, m in c["metrics"].items()}
    cond = lambda r: [r["metric"], r["bound"], r["op"], r["value"], C.holds(r, C.numbers(c))]
    d = dict(
        id=i,
        track=c["track"],
        status=c["status"],
        verdict=c["verdict"],
        rule_verdict=C.verdict(c),
        level=lvl,
        level_why=why,
        first=c["first_done"],
        needs=c["needs"],
        full=len(c["full"]["steps"]),
        full_note=two(c["full"]["note"]),
        metrics=[
            [k, names[k], m["value"], m["low"], m["high"], "script" if m.get("compute") else "missing" if m["value"] is None else "quoted"]
            for k, m in c["metrics"].items()
        ],
        measure=c["plan"]["measure"],
        effect=c["plan"]["smallest_effect"],
        variants=c["plan"].get("variants"),
        rivals=[[two(r["what"]), two(r["how"]), r["metric"]] for r in c["rivals"]],
        rule={k: [cond(r) for r in v] for k, v in c["rule"].items()},
        prereg=c.get("prereg") and c["prereg"]["draft_pr"],
        checks=[[x["date"], x["by"], x["result"], x["scope"], x["commit"][:7], bool(x.get("new_data")), bool(x.get("same_code", True))] for x in done],
        due=[[r, two(n), link] for r, n, link in C.stale(c, i, done)],
        sources=[[s["text"], s["url"]] for s in c["sources"]],
        picture=picture(i, c),
    )
    for k in C.STEPS + ("evidence", "result", "rule_note"):
        d[k] = two(c[k])
    for k in ("data", "unit", "power"):
        d[k] = two(c["plan"][k])
    if c.get("verdict_differs"):
        d["differs"] = two(c["verdict_differs"])
    return d


def text():
    cards = {i: c for i, c in C.load().items()}
    head = "/* Generated by tools/build_site.py from hypotheses/. Do not edit. */\n"
    body = ",\n".join(json.dumps(one(i, c), ensure_ascii=False, separators=(",", ":")) for i, c in cards.items())
    return f"{head}const OLD_AFTER={C.OLD_AFTER};\nconst HYP=[\n{body}\n];\n"


if __name__ == "__main__":
    new = text()
    if sys.argv[1:] == ["--check"]:
        ok = OUT.is_file() and OUT.read_text(encoding="utf8") == new
        print("docs/cards.js is up to date" if ok else "docs/cards.js is out of date: run python tools/build_site.py")
        sys.exit(not ok)
    OUT.write_text(new, encoding="utf8")
    print(OUT.relative_to(ROOT), len(new.encode()), "bytes")
