"""The corrected parser on made-up lines: which signs go to which reading, and what survives."""

import contextlib, copy, io, json, os, subprocess, sys, tempfile, unittest, unittest.mock
from collections import Counter
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path[:0] = [str(SRC), str(SRC.parent), str(SRC.parent / "tools")]
import cards as C, manuscripts, parse, parse_old, rerun, verify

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
        """From whole lines, without a ready dictionary: every sign given out once, in order, and the usual split wins. In the line with < > the counts
        agree by chance, and the old parser learned from it that niq is one sign."""
        rows = [("as-ma", "ABZ131 ABZ342")] * 20 + [("niq ma", "ABZ554 ABZ575 ABZ342")] * 20 + [("<ĝu₁₀>-as-niq", "ABZ131 ABZ554 ABZ575"), ("a[s-niq]", "ABZ131 ABZ554 ABZ575")]
        right = [("ABZ131",), ("ABZ554", "ABZ575")]
        read = lambda how: {k: how(dict(atf="1. " + a, signs=s))[0] for k, (a, s) in enumerate(rows)}
        P = read(parse_old.parse)
        parse_old.learn(P)
        self.assertNotEqual([t[1] for t in P[41][0]["toks"]], right, "the old parser had this one right, so it tests nothing")
        P = read(parse.parse)
        _, A = parse.learn(P, procs=1, say=lambda s: None)
        for k, (_, s) in enumerate(rows):
            x = parse.fill(P[k], A)[0]
            self.assertEqual([g for t in x["toks"] for g in t[1]], s.split())
            self.assertFalse({"sg", "hint"} & set(x))
        self.assertEqual([t[1] for t in P[41][0]["toks"]], right)

    def test_repair(self):
        """urta stands only after nin and has kept a sign of nin: the counts go back, unless urta usually has another split."""
        key, split = (("nin", "urta"), ("A", "B", "C")), [("A",), ("B", "C")]
        counts = lambda urta: {"nin": Counter({("A", "B"): 50, ("A",): 5}), "urta": Counter(urta)}
        C = counts({("B", "C"): 5})
        self.assertEqual(parse.repair(C, [key], [split], {key: 5}), 5)
        self.assertEqual(C, {"nin": {("A", "B"): 55}, "urta": {("C",): 5}})
        C = counts({("B", "C"): 5, ("C",): 40})
        self.assertEqual(parse.repair(C, [key], [split], {key: 5}), 0)
        self.assertEqual(C, counts({("B", "C"): 5, ("C",): 40}))
        key, split = (("urta", "nin"), ("C", "A", "B")), [("C", "A"), ("B",)]  # the same from the other side
        C = {"nin": Counter({("A", "B"): 50, ("B",): 5}), "urta": Counter({("C", "A"): 5})}
        self.assertEqual(parse.repair(C, [key], [split], {key: 5}), 5)
        self.assertEqual(C, {"nin": {("A", "B"): 55}, "urta": {("C",): 5}})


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
    def env(self, parser, work=None):
        return os.environ | {"JOINS_PARSER": parser, "PYTHONUTF8": "1"} | ({"JOINS_WORK": work} if work else {})

    def run_in(self, parser, code, work=None):
        return subprocess.run([sys.executable, "-c", code], cwd=SRC, env=self.env(parser, work), capture_output=True, text=True, encoding="utf8")

    def test_switch(self):
        code = "import manuscripts as M; print(M.read_cdli.__module__, M.read_cdli('ša!(TA)', False)[0][0][0])"
        self.assertEqual(self.run_in("old", code).stdout.split(), ["parse_old", "šaTA"])
        self.assertEqual(self.run_in("new", code).stdout.split(), ["parse", "TA"])
        self.assertIn("JOINS_PARSER must be", self.run_in("newest", code).stderr)

    def test_a_text_of_the_other_parser_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            save = "import common; common.save_parse({'K.1': []}, common.WORK)"
            load = "import common; print(common.load_parse(common.WORK))"
            self.run_in("old", save, d)
            self.assertIn("{'K.1': []}", self.run_in("old", load, d).stdout)
            r = self.run_in("new", load, d)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("was read by the old parser", r.stderr)
            Path(d, "parse-by.txt").unlink()  # a run that broke off, or a folder from before the label
            self.assertIn("unknown parser", self.run_in("old", load, d).stderr)

    def test_both_write_their_label(self):
        lines = dict(atf="1. a-na\n2. na-a", signs="ABZ579 ABZ70\nABZ70 ABZ579", _id="K.900001")
        for parser in ("old", "new"):
            with tempfile.TemporaryDirectory() as d:
                Path(d, "fragments.json").write_text(json.dumps([lines]))
                r = subprocess.run([sys.executable, "parse.py"], cwd=SRC, env=self.env(parser, d) | {"JOINS_DATA": d, "JOINS_JOBS": "1"}, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(Path(d, "parse-by.txt").read_text().strip(), parser)
        self.assertNotEqual(self.run_in("new", "import runpy; runpy.run_path('parse_old.py', run_name='__main__')").returncode, 0)


class Cards(unittest.TestCase):
    """A card says which parser its full run takes."""

    card = lambda self, **full: dict(full=dict(steps=["src/prepare.py", "src/parse.py"], **full), code=["src/parse.py"], metrics={})

    def test_the_field(self):
        self.assertEqual([C.parser(c) for c in (self.card(), self.card(parser="old"), self.card(parser="new"))], ["old", "old", "new"])
        cards = C.load()
        for i in "T3 T4 T5 T6 T7 T13 K1 K2 K3 K6 I1 G1".split():  # published with the old one
            self.assertEqual(C.parser(cards[i]), "old", i)
        bad = copy.deepcopy(cards["K2"])
        bad["full"]["parser"] = "newest"
        self.assertIn("full: parser must be old or new", C.problems("K2", bad))

    def test_the_old_parser_is_part_of_the_code(self):
        self.assertEqual(C.files(self.card(), "X1")[1], ["src/parse.py", "src/parse_old.py"])
        self.assertEqual(C.files(self.card() | {"code": ["src/score.py"]}, "X1")[1], ["src/score.py"])

    def test_full_runs_keep_the_parsers_apart(self):
        ran = []

        def run(cmd, cwd, env):
            ran.append((cmd[1], env["JOINS_PARSER"], Path(env["JOINS_WORK"]).name))
            return subprocess.CompletedProcess(cmd, 0)

        with unittest.mock.patch.object(verify, "DONE", set()), unittest.mock.patch.object(verify.subprocess, "run", run), contextlib.redirect_stdout(io.StringIO()):
            for c in (self.card(), self.card(parser="new"), self.card()):
                verify.run_steps(c)
        self.assertEqual(ran, [(s, p, f"full-{p}") for p in ("old", "new") for s in ("src/prepare.py", "src/parse.py")])
        self.assertEqual(verify.where("X1", "data.csv", verify.full_work(self.card(parser="new"))), verify.WORK / "full-new/results/X1.csv")
        self.assertIn("old parser", verify.STATUS_NOTE(self.card(), True))
        self.assertIn("corrected parser", verify.STATUS_NOTE(self.card(parser="new"), True))

    def test_added_material_takes_the_parser_of_the_card(self):
        for parser in ("old", "new"):
            seen = []

            def run(cmd, env, **k):
                seen.append(env["JOINS_PARSER"])
                return subprocess.CompletedProcess(cmd, 0, stdout="")

            with tempfile.TemporaryDirectory() as d, unittest.mock.patch.object(rerun.subprocess, "run", run), contextlib.redirect_stdout(io.StringIO()):
                rerun.steps(["src/parse.py"], Path(d), Path(d, "w"), parser=parser)
            self.assertEqual(seen, [parser])


if __name__ == "__main__":
    unittest.main()
