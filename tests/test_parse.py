"""The corrected parser on made-up lines: which signs go to which reading, and what survives."""

import os, subprocess, sys, unittest
from collections import Counter
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))
import manuscripts, parse, parse_old

SIGNS = {  # reading: its signs, as a dictionary learned from many lines would have them
    "as": "ABZ131", "niq": "ABZ554 ABZ575", "GAL": "ABZ343", "ia": "ABZ142 ABZ579", "a": "ABZ579", "na": "ABZ70", "ma": "ABZ342", "tu₃": "ABZ206",
    "ti": "ABZ73", "DIŠ": "ABZ480", "30": "ABZ411 ABZ411 ABZ411", "li": "ABZ59", "lu": "ABZ537", "te": "ABZ376", "E₂": "ABZ324", "KID": "ABZ313",
    "DU": "ABZ206", "TA": "ABZ139", "ša": "ABZ353", "mu": "ABZ61", "ĝu₁₀": "ABZ61", "MIN": "ABZ570", "ši": "ABZ449", "x": "X", ":": "ABZ377n1",
}  # fmt: skip
SEEN = {r: Counter({tuple(s.split()): 50}) for r, s in SIGNS.items()}
SEEN["as"]["ABZ131", "ABZ554"] = SEEN["niq"][("ABZ575",)] = SEEN["ia"][("ABZ579",)] = SEEN["GAL"]["ABZ343", "ABZ142"] = 1  # a slip seen once
SEEN["ti"]["ABZ73", "ABZ142"] = 1
MODEL = parse.Model(SEEN, Counter(g for c in SEEN.values() for s, n in c.items() for g in s for _ in range(n)))


def new(line, signs):
    """[(reading, signs, state)] by the corrected parser."""
    x = parse.fill(parse.parse(dict(atf="1. " + line, signs=signs))[0], {}, MODEL)[0]
    return [(r, " ".join(s), z) for r, s, z, *_ in x["toks"] if r != "..."]


def old(line, signs):
    toks = [t for t in parse_old.read_line(line, False)[0] if t[0] != "..."]
    return [(t[0], " ".join(s), t[2]) for t, s in parse_old.align(toks, signs.split(), SEEN)]


class Split(unittest.TestCase):
    def check(self, line, signs, want):
        self.assertEqual(new(line, signs), want)
        self.assertNotEqual(old(line, signs), want, "the old parser had this one right, so it tests nothing")

    def test_readings_with_several_signs(self):
        self.check("a[s-niq]", "ABZ131 ABZ554 ABZ575", [("as", "ABZ131", 1), ("niq", "ABZ554 ABZ575", 2)])  # a lost sign counted as surviving
        self.check("G[AL-ia]", "ABZ343 ABZ142 ABZ579", [("GAL", "ABZ343", 1), ("ia", "ABZ142 ABZ579", 2)])
        self.check("[ti-i]a", "ABZ73 ABZ142 ABZ579", [("ti", "ABZ73", 2), ("ia", "ABZ142 ABZ579", 1)])  # a surviving one counted as lost

    def test_plain_line(self):
        self.assertEqual(new("a-na [ma]", "ABZ579 ABZ70 ABZ342"), [("a", "ABZ579", 0), ("na", "ABZ70", 0), ("ma", "ABZ342", 2)])

    def test_dividers_take_no_sign(self):
        self.check("na & %sb [MIN ma]", "ABZ70 ABZ570 ABZ342", [("na", "ABZ70", 0), ("MIN", "ABZ570", 2), ("ma", "ABZ342", 2)])
        self.assertEqual(new("na | [ma]", "ABZ70 ABZ342"), [("na", "ABZ70", 0), ("ma", "ABZ342", 2)])
        self.assertEqual(new("[na-ma] : DIŠ", "ABZ70 ABZ342 ABZ377n1 ABZ480")[2:], [(":", "ABZ377n1", 0), ("DIŠ", "ABZ480", 0)])

    def test_added_by_the_editor(self):
        self.check("na-<ĝu₁₀> mu", "ABZ70 ABZ61", [("na", "ABZ70", 0), ("ĝu₁₀", "", 3), ("mu", "ABZ61", 0)])
        self.check("MIN<(a-na)> ši", "ABZ570 ABZ449", [("MIN", "ABZ570", 0), ("a", "", 3), ("na", "", 3), ("ši", "ABZ449", 0)])

    def test_hints(self):
        self.check("ša!(TA) ma", "ABZ139 ABZ342", [("ša", "ABZ139", 0), ("ma", "ABZ342", 0)])
        self.check("tu₃(DU)-ma", "ABZ206 ABZ342", [("tu₃", "ABZ206", 0), ("ma", "ABZ342", 0)])
        self.check("E₂!(KID#) ma", "ABZ313 ABZ342", [("E₂", "ABZ313", 1), ("ma", "ABZ342", 0)])  # damaged
        self.check("E₂!(KID?) ma", "ABZ313 ABZ342", [("E₂", "ABZ313", 0), ("ma", "ABZ342", 0)])  # only doubted

    def test_erased_and_written_over(self):
        self.check("°lu\\li°-te", "ABZ59 ABZ376", [("lu", "", 0), ("li", "ABZ59", 0), ("te", "ABZ376", 0)])

    def test_a_slip_is_not_learned(self):
        """From whole lines, without a ready dictionary: every sign given out once, in order, and the usual split wins."""
        rows = [("as-ma", "ABZ131 ABZ342")] * 20 + [("niq ma", "ABZ554 ABZ575 ABZ342")] * 20 + [("ma-niq", "ABZ342 ABZ554 ABZ575")] * 20 + [("a[s-niq]", "ABZ131 ABZ554 ABZ575")]
        P = {k: parse.parse(dict(atf="1. " + a, signs=s))[0] for k, (a, s) in enumerate(rows)}
        _, A = parse.learn(P, procs=1, say=lambda s: None)
        for k, (_, s) in enumerate(rows):
            x = parse.fill(P[k], A)[0]
            self.assertEqual([g for t in x["toks"] for g in t[1]], s.split())
            self.assertFalse({"sg", "hint"} & set(x))
        self.assertEqual([t[1] for t in P[60][0]["toks"]], [("ABZ131",), ("ABZ554", "ABZ575")])


class Cdli(unittest.TestCase):
    def test_sign_on_the_clay(self):
        names = lambda line: [(t[0], t[2]) for t in parse.read_cdli(line, False)[0]]
        self.assertEqual(names("ša!(TA) ma"), [("TA", 0), ("ma", 0)])
        self.assertEqual(names("E₂!(KID#)"), [("KID", 1)])
        self.assertEqual(names("ša!(|KA×GAR|)"), [("|KA×GAR|", 0)])
        self.assertEqual(names("ša-ma"), [("ša", 0), ("ma", 0)])

    def test_line_of_cdli(self):
        sign = {"ša": ("ABZ353",), "TA": ("ABZ139",), "ma": ("ABZ342",)}
        self.assertEqual(manuscripts.cdli_line("sza!(TA)-[ma]", sign), [("TA", ("ABZ139",), 0), ("ma", ("ABZ342",), 2)])


class WhichParser(unittest.TestCase):
    def run_in(self, parser, code):
        return subprocess.run([sys.executable, "-c", code], cwd=SRC, env=os.environ | {"JOINS_PARSER": parser, "PYTHONUTF8": "1"}, capture_output=True, text=True, encoding="utf8")

    def test_switch(self):
        code = "import manuscripts as M; print(M.read_cdli.__module__, M.read_cdli('ša!(TA)', False)[0][0][0])"
        self.assertEqual(self.run_in("old", code).stdout.split(), ["parse_old", "šaTA"])
        self.assertEqual(self.run_in("new", code).stdout.split(), ["parse", "TA"])
        self.assertIn("JOINS_PARSER must be", self.run_in("newest", code).stderr)

    def test_published_numbers_use_the_old_one(self):
        sys.path.insert(0, str(SRC.parent))
        import verify

        self.assertEqual(verify.PARSER, "old")


if __name__ == "__main__":
    unittest.main()
