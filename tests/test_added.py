"""Counting again with added material, on made-up tablets only: what may enter, what is thrown out, and that the old numbers do not move."""

import contextlib, copy, csv, hashlib, io, json, os, pickle, random, shutil, subprocess, sys, tempfile, unittest, unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools"), str(ROOT / "tests")]
import addition as A, cards as C, rerun, verify
from test_search import record, world

NAMES = "a,b,kind,type,sure,source\n"


def renumber(pieces, by):
    """The same kind of tablets under other numbers."""
    out = json.loads(json.dumps(pieces))
    for f in out:
        n = int(f["museumNumber"]["number"])
        f["museumNumber"]["number"], f["_id"] = str(n + by), f"K.{n + by}"
        f["notes"]["text"] = f["notes"]["text"].replace(str(n + 1), str(n + 1 + by))
    return out


def folder(path, pieces=(), pairs="", **more):
    """Writes an addition."""
    path.mkdir(parents=True, exist_ok=True)
    if pieces:
        (path / "fragments.json").write_text(json.dumps(pieces))
    if pairs:
        (path / "pairs.csv").write_text(NAMES + pairs)
    files = {n: A.md5(path / n) for n in A.FILES if (path / n).is_file()}
    meta = dict(name="made-up", version="1", source="tests", licence="CC0", date="2026-12-25", files=files) | more
    (path / "addition.json").write_text(json.dumps(meta))
    return path


def twin(f, by):
    """The same clay under another number, one sign read differently."""
    g = renumber([f], by)[0]
    was = g["signs"].split(None, 1)[0]
    g["signs"], g["atf"] = g["signs"].replace(was, "ABZ251", 1), g["atf"].replace(f"s{was[3:]} ", "s251 ", 1)
    return g


class Format(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.addCleanup(self.d.cleanup)
        self.p = Path(self.d.name, "add")

    def says(self, words):
        found = A.Addition(self.p).problems
        self.assertTrue(any(words in x for x in found), found)

    def test_a_good_folder(self):
        folder(self.p, world(1, 2), "K.900001,K.900002,join,contact,yes,a book\n")
        self.assertEqual(A.Addition(self.p).problems, [])

    def test_clear_errors(self):
        self.p.mkdir()
        self.says("addition.json is missing")
        folder(self.p, world(1, 1), licence="")
        self.says("'licence' is missing")
        folder(self.p, world(1, 1), name="My data")
        self.says("small letters")
        folder(self.p, world(1, 1), date="soon")
        self.says("must look like 2027-01-31")
        bad = world(1, 1)
        del bad[2]["signs"]
        folder(self.p, bad)
        self.says("piece 3 (K.900003): 'signs' is missing")
        folder(self.p, world(1, 1), "K.1,K.2,glued,,yes,x\nK.1,K.2,join,contact,maybe,x\nK.1,K.2,join\n")
        for words in ("line 2: kind must be", "line 3: sure must be", "line 4: 3 cells"):
            self.says(words)

    def test_bad_input_is_named_and_never_crashes(self):
        def piece(change):
            bad = world(1, 1)
            change(bad[0])
            folder(self.p, bad)

        for words, change in {
            "must be text": lambda f: f["externalNumbers"].update(cdliNumber=["P1"]),
            "width.value must be": lambda f: f.update(width={"value": float("nan")}),
            "length.value must be": lambda f: f.update(length={"value": float("inf")}),
            "'museumNumber.suffix' is missing": lambda f: f["museumNumber"].pop("suffix"),
            "of words": lambda f: f.update(genres=[{"category": [7]}]),
            "must look like K.1234": lambda f: f.update(_id="K.../../../x"),
            "name different pieces": lambda f: f.update(_id="K.5"),
        }.items():
            with self.subTest(words):
                piece(change)
                self.says(words)
        for more, words in ((dict(url="https://example.org/\ud800"), "addition.json: holds half of a character"), ({}, "piece 1: holds half of a character")):
            bad = world(1, 1)
            bad[0]["description"] = "\ud800" * (not more)
            folder(self.p, bad, **more)
            self.says(words)
        folder(self.p, world(1, 1), url="javascript:alert(1)")
        self.says("'url' must begin")
        deep = "[" * 200000
        (self.p / "fragments.json").write_text(deep)
        (self.p / "addition.json").write_text(json.dumps(dict(json.loads((self.p / "addition.json").read_text()), files={"fragments.json": A.md5(self.p / "fragments.json")})))
        self.says("fragments.json: cannot be read")
        (self.p / "addition.json").write_text(deep)
        self.says("not valid JSON")
        folder(self.p, world(1, 1))
        with unittest.mock.patch.dict(A.BIGGEST, {"fragments.json": 1000}):
            self.says("fragments.json: larger than")

    def test_a_bad_catalogue_is_named(self):
        head = "genre,period,museum_no,accession_no,id_text\n"
        for words, rows in (("row 1: not as many cells", "Literary\n"), ("row 1: not as many cells", "a,b,c,d,1,6\n"), ("row 1: id_text must be", "a,b,c,d,x\n"), ("row 2: id_text must be", "a,b,c,d,1\na,b,c,d,1\n")):
            folder(self.p)
            (self.p / "cdli.atf").write_text("&P000001 = x\n1. a\n")
            (self.p / "cdli_cat.csv").write_text(head + rows)
            self.says(words)

    def test_a_changed_file_is_noticed(self):
        folder(self.p, world(1, 1))
        (self.p / "fragments.json").write_text(json.dumps(world(2, 1)))
        self.says("raise the version too")


class Merge(unittest.TestCase):
    def merge(self, pieces, pairs="", old=None, part=3):
        with tempfile.TemporaryDirectory() as d:
            return A.merge(old or world(5, 2), A.Addition(folder(Path(d), pieces, pairs)))[:part]

    def test_doubles_are_dropped_and_counted(self):
        old = world(5, 2)
        again = json.loads(json.dumps(old[0]))  # the same text under another number
        again["_id"], again["museumNumber"]["number"] = "K.777", "777"
        new = renumber(world(8, 1), 5000)
        keep, pairs, drop = self.merge([old[3], again, *new, new[0]], f"K.777,{new[0]['_id']},join,gap,yes,x\nK.1,K.2,join,gap,yes,x\n")
        self.assertEqual([f["_id"] for f in keep], [f["_id"] for f in new])
        self.assertEqual(drop["pieces already in the snapshot"], 1)
        self.assertEqual(drop["pieces with exactly the text of another piece"], 1)
        self.assertEqual(drop["pieces listed twice"], 1)
        self.assertEqual(drop["pairs with a piece that has no text here"], 1)
        self.assertEqual((pairs[0]["a"], len(pairs)), (old[0]["_id"], 1))  # the pair is kept, under the old number

    def test_an_old_tablet_under_a_new_number_is_caught(self):
        old, new = world(5, 2), renumber(world(8, 1), 5000)
        keep, _, drop = self.merge([twin(old[0], 6000), *new])
        self.assertEqual([f["_id"] for f in keep], [f["_id"] for f in new])  # really new tablets stay
        self.assertEqual({k[:32]: n for k, n in drop.items()}, {"pieces with nearly the text of a": 1})
        old[0]["accession"] = "1932,1212.604"
        short = record(700001, [[(1, False), (2, False)]])
        for lot in ("1932,1212.604", "1932-12-12, 0604"):  # accession against accession, in any spelling
            keep, _, drop = self.merge([short | dict(accession=lot)], old=old)
            self.assertEqual((keep, drop), ([], {A.ANOTHER: 1}))

    def test_a_part_of_an_old_piece_is_caught(self):
        old = world(5, 2)
        cut = renumber([old[3]], 6000)[0]  # the first four of fourteen lines
        cut["atf"], cut["signs"] = "\n".join(cut["atf"].split("\n")[:5]), "\n".join(cut["signs"].split("\n")[:4])
        self.assertEqual(self.merge([cut])[0], [])
        new = renumber(world(8, 1), 5000)[3]
        whole = old[3]["signs"].split("\n")[:2] + new["signs"].split("\n")[2:]  # two old lines in a new text are no part of the old piece
        self.assertEqual(len(self.merge([new | dict(signs="\n".join(whole))])[0]), 1)

    def test_a_dropped_cdli_row_still_names_one_tablet(self):
        head = "genre,period,museum_no,accession_no,id_text\n"
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "cdli_cat.csv").write_text(head + "Literary,NA,BM 012345,,1\n")
            (d / "cdliatf_unblocked.atf").write_text("&P000001 = x\n1. a ba ku\n")
            row = dict(id_text="999999", genre="Literary", period="NA", museum_no="BM 12345 + BM 7", accession_no="")
            add = type("X", (), dict(tablets={"P999999": (row, "&P999999 = x\n1. a\n")}))
            kept, _, links = A.merge_cdli(d, add, d / "out")
        self.assertEqual((kept, links), ([], [["P999999", "P000001"], ["P999999", "bm.12345"], ["P999999", "bm.7"]]))

    def test_cdli_numbers_are_compared_part_by_part(self):
        head = "genre,period,museum_no,accession_no,id_text\n"
        text = "&P999999 = x\n1. a ba ku\n"
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "cdli_cat.csv").write_text(head + "Literary,NA,BM 012345 + BM 033333,\"1932-12-12, 0604\",1\n")
            (d / "cdliatf_unblocked.atf").write_text("&P000001 = x\n1. a ba ku\n")
            for museum, lot, kept in (("BM 12345 + BM 33333", "", 0), ("BM 033333", "", 0), ("BM 5 (+) 33333", "", 0), ("BM 7", "1932,1212.604", 0), ("BM 45", "", 1), ("XX —", "", 1)):
                add = type("X", (), dict(tablets={"P999999": (dict(id_text="999999", genre="Literary", period="NA", museum_no=museum, accession_no=lot), text)}))
                self.assertEqual(len(A.merge_cdli(d, add, d / "out")[0]), kept, museum)

    def test_strange_signs_are_dropped(self):
        new = renumber(world(8, 1), 5000)[0]
        new["signs"] = new["signs"].replace("ABZ", "KUR")
        self.assertEqual(self.merge([new])[2], {"pieces with signs that the snapshot does not know": 1})

    def test_a_pair_cannot_be_both(self):
        _, pairs, drop = self.merge([], "K.900001,K.900004,join,gap,yes,x\nK.900004,K.900001,copy,,yes,y\n")
        self.assertEqual((pairs, drop), ([], {"pairs called both join and copy": 2}))


class Halves(unittest.TestCase):
    def test_a_new_piece_never_slips_into_the_tuning_half(self):
        r = subprocess.run([sys.executable, "-c", "import common; common.halves(['K.900001'])"], cwd=ROOT / "src", capture_output=True, text=True, env=os.environ | {"JOINS_DATA": "/nowhere", "JOINS_WORK": tempfile.mkdtemp()})
        self.assertIn("belong to no half", r.stderr)


class Numbers(unittest.TestCase):
    def test_the_same_rows_as_the_published_numbers(self):
        """The rows behind an interval of change are the rows of verify.count, for every number of every supported card."""
        for i in A.SUPPORT:
            for k, m in C.load()[i]["metrics"].items():
                s = m["compute"]
                p = verify.where(i, s["file"], False)
                v = verify.count(s, p)[0]
                self.assertEqual(rerun.number(s, p)[0], round(v, 3), (i, k))
                same = rerun.change(s, p, p)
                self.assertEqual(same[0], 0, (i, k))
                if s["kind"] not in rerun.PLAIN and "bins" not in s:
                    self.assertEqual(same, [0, 0, 0], (i, k))
                    c = rerun.cases(s, p)
                    mine = verify.auc(c[0][0], c[1][0]) if s["kind"] == "auc" else c[0].mean()
                    self.assertAlmostEqual(mine, v, 9, (i, k))

    def test_an_empty_table_gives_no_number(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "t.csv")
            p.write_text("group,a\n")
            s = dict(kind="mean", column="a")
            self.assertEqual((rerun.number(s, p), rerun.change(s, p, p)), ([None] * 3, [None] * 3))


    def test_only_common_questions_are_compared(self):
        s = dict(kind="mean", column="x", where={"known": "1"})
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d, "a.csv"), Path(d, "b.csv")
            a.write_text("group,known,x\n1,1,0\n2,0,0\n3,1,1\n4,1,\n")
            b.write_text("group,known,x\n1,1,0\n2,1,1\n3,1,1\n4,1,1\n")  # more is known now: questions 2 and 4 count only now
            now, before = rerun.shared(s, b, a, Path(d, "x"))
            self.assertEqual((rerun.size(s, a), rerun.size(s, b), rerun.size(s, now), rerun.size(s, before)), ([2, 2], [4, 4], [2, 2], [2, 2]))
            self.assertEqual((rerun.number(s, now)[0], rerun.number(s, before)[0]), (0.5, 0.5))
            (sure0, sure1) = (Path(d, n) for n in ("p", "q"))
            for p, sure in ((sure0, "1101"), (sure1, "0111")):  # answers.csv holds only the questions of which the program is sure
                p.mkdir()
                (p / "G1-sure.csv").write_text("group,sure\n" + "".join(f"{n},{x}\n" for n, x in enumerate(sure)))
                (p / "G1-answers.csv").write_text("group,right\n" + "".join(f"{n},1\n" for n, x in enumerate(sure) if x == "1"))
            now, before = rerun.shared(dict(kind="mean", column="right"), sure1 / "G1-answers.csv", sure0 / "G1-answers.csv", Path(d, "y"))
            self.assertEqual(now.read_text(), before.read_text())
            self.assertEqual([l.split(",")[0] for l in now.read_text().splitlines()], ["group", "1", "3"])


class Records(unittest.TestCase):
    def one(self, **more):
        c = C.load()["T7"]
        now = C.numbers(c)
        d = dict(
            kind=C.ADDED, date="2026-12-31", by="someone", result="done", to="test", base={"fragments.json": c["made_with"]["data"][0]["md5"]},
            addition=dict(name="x", version="1", source="s", licence="CC0", date="2026-12-30", files={"pairs.csv": "0"}), sizes={}, dropped={}, run=1,
            rule=c["rule"], rule_sha256=C.rule_hash(c), commit="0", code_sha256="0", programs={}, numbers=dict(old_before=now, old_now=now, new=now),
            change={}, verdict="holds", independent=True, tested=dict(count=9, sha256="0" * 64), tested_before=0, tested_unknown=0,
            sizes_of_numbers=dict(new={k: [80, C.FEWEST] for k in now}), model_md5=dict(before="1", now="1"),
        )  # fmt: skip
        return c, d | more

    def says(self, words, name="2026-12-31-someone-added-x-test.json", **more):
        c, d = self.one(**more)
        found = C.check_problems(name, d, c)
        self.assertTrue(any(words in x for x in found) if words else not found, found)

    def test_records_are_checked(self):
        self.says("")
        self.says("the verdict does not follow", verdict="fails")
        self.says("name it", name="2026-12-31-someone.json")
        self.says("only new tablets", tested_before=3)  # tested once, used up
        self.says("only new tablets", tested_unknown=1)
        self.says("not frozen", model_md5=dict(before="1", now="2"))
        self.says("stand apart", numbers=dict(old_now={}))
        self.says("not counted from the open data", base={"fragments.json": "0"})

    def test_a_few_tablets_prove_nothing(self):
        c, d = self.one()
        c["prereg"], c["plan"]["variants"] = {"rule_sha256": C.rule_hash(c)}, 1
        for tablets in (1, C.FEWEST - 1):
            few = d | dict(sizes_of_numbers=dict(new={k: [2 * tablets, tablets] for k in c["metrics"]}))
            self.assertEqual(C.rerun_verdict(c, few), ("not proven", False))
            self.assertEqual(C.level(c, [], [few])[0], "preregistered")  # even if the file says independent
            self.assertIn("proves nothing", rerun.lessons("T7", c, few | dict(change={"gain": [0, 0, 0]}))[0])
            self.says("the number of tablets", sizes_of_numbers=few["sizes_of_numbers"])
        self.assertEqual(C.rerun_verdict(c, d), ("holds", True))

    def test_each_kind_of_pairs_needs_enough_tablets(self):
        c = C.load()["K2"]
        copy_ = "copy, named by scholars"
        many = lambda n: [(g, g) for g in range(1, n + 1)] * 3
        other = lambda n: [(g, g + 1000) for g in range(101, n + 101)] * 3
        with tempfile.TemporaryDirectory() as t:
            for joins, copies, good in (([(1, 1)] * 66, other(40), False), (many(40), other(29), False), (many(40), [(g, 999) for g in range(101, 141)] * 3, False), (many(30), other(30), True)):
                p = Path(t, "k.csv")
                rows = [(a, "join", 0.001, k % 7, b) for k, (a, b) in enumerate(joins)] + [(a, copy_, 0.4, k % 7, b) for k, (a, b) in enumerate(copies)]
                with open(p, "w", newline="") as f:
                    csv.writer(f).writerows([("group", "kind", "shared_text", "log_size", "group_b"), *rows])
                get = lambda f: {"new": {k: f(m["compute"], p) for k, m in c["metrics"].items()}}
                d = dict(to="test", rule=c["rule"], numbers=get(rerun.number), sizes_of_numbers=get(rerun.size), tested_before=0, tested_unknown=0)
                self.assertEqual(C.rerun_verdict(c, d), ("holds", True) if good else ("not proven", False))

    def test_the_public_record_does_not_list_the_pieces(self):
        self.says("not list them", tested=["0123456789"])

    def test_the_name_of_the_account_is_checked_first(self):
        for by in ("a/b", "../../x", "", "-x"):
            with self.assertRaises(SystemExit) as e:
                rerun.run("T7", C.load()["T7"], "/nowhere", "test", by)
            self.assertIn("--by", str(e.exception))
        r = subprocess.run([sys.executable, "verify.py", "T7", "--record", "--by", "a/b"], cwd=ROOT, capture_output=True, text=True)
        self.assertIn("no GitHub account", r.stderr)

    def test_a_space_does_not_make_a_trial(self):
        raw = json.dumps(world(5, 1)).encode()
        c, md5 = C.load()["T7"], hashlib.md5(raw).hexdigest()
        c["made_with"]["data"][0]["md5"] = md5
        with unittest.mock.patch.dict(rerun.CONTENT, {md5: rerun.content(raw)}):
            for same in (raw, raw + b" ", json.dumps(json.loads(raw), indent=2).encode()):
                self.assertEqual(rerun.open_data(c, same), ({"fragments.json": md5}, ""))
            self.assertEqual(rerun.open_data(c, json.dumps(world(6, 1)).encode())[1], "made up")
            real = world(6, 1)
            real[0]["_id"] = "K.11414"  # one piece of the snapshot is enough
            self.assertEqual(rerun.open_data(c, json.dumps(real).encode())[1], "real pieces")

    def test_only_new_tablets_are_a_repeat(self):
        c, d = self.one()
        self.assertEqual(C.level(c, [], [d])[0], "exploratory")  # the rule of T7 was never recorded in public
        c["prereg"], c["plan"]["variants"] = {"rule_sha256": C.rule_hash(c)}, 1
        self.assertEqual(C.level(c, [], [d])[0], "independently repeated")
        self.assertEqual(C.level(c, [], [d | dict(to="train", independent=False)])[0], "preregistered")

    def test_it_stands_beside_the_checks_and_stale_sees_new_data(self):
        c, d = self.one()
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "T7" / "checks").mkdir(parents=True)
            (root / "T7" / "checks" / "a.json").write_text(json.dumps(d))
            self.assertEqual((C.checks("T7", root), len(C.reruns("T7", root))), ([], 1))
            self.assertEqual(C.newer_data("T7", root=root), [])
            self.assertEqual([r[0] for r in C.newer_data("K2", root=root)], ["new data"])  # counted for T7, not yet for K2
            self.assertEqual(len(C.newer_data("T7", [d["addition"] | {"files": {"pairs.csv": "1"}}], root)), 1)

    def test_unsupported_cards_say_why(self):
        cards = C.load()
        for i, c in cards.items():
            for to in A.MODES:
                why = rerun.cannot(i, c, to)
                self.assertEqual(why is None, to in A.SUPPORT.get(i, ()), i)
                self.assertGreater(len(why or "x" * 50), 40)
        said = {i for i, c in cards.items() if c["full"].get("no_new_material")}
        self.assertEqual({i for i, c in cards.items() if c["status"] == "runs"}, set(A.SUPPORT) | {i for i in A.NOT_HERE if isinstance(i, str)} | said)


def snapshot(d, pieces, roles, data="data"):
    p = Path(d, data)
    p.mkdir(parents=True)
    (p / "fragments.json").write_text(json.dumps(pieces))
    (p / "roles.json").write_text(json.dumps(roles))
    return p


def signature(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


def load(p):
    with open(p, "rb") as f:
        return pickle.load(f)


class Search(unittest.TestCase):
    """T7 and K2 the whole way. One old run serves all tests."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.d = Path(cls.tmp.name)
        cls.old = world(5, 60)
        cls.old[5]["externalNumbers"] = {"cdliNumber": "P123456"}  # a piece of the tuning half
        roles = {f["_id"]: "dev" if n // 5 % 2 else "test" for n, f in enumerate(cls.old)}
        snapshot(cls.d, cls.old, roles)
        verify.DATA, verify.WORK, cls.was = cls.d / "data", cls.d / "work", (verify.DATA, verify.WORK)
        with contextlib.redirect_stdout(io.StringIO()):  # the plan alone makes the old run
            rerun.run("T7", C.load()["T7"], folder(cls.d / "add" / "first", renumber(world(76, 2), 40000), name="first"), "test", "someone", plan_only=True)
        cls.model = signature(cls.base() / "model.pkl")
        cls.tuning, cls.held = ([q for q in load(cls.base() / f"feat-{h}.pkl")["Q"]] for h in ("dev", "test"))

    @classmethod
    def base(cls):
        return next((cls.d / "work" / "reruns").glob("_old-*"))

    @classmethod
    def tearDownClass(cls):
        verify.DATA, verify.WORK = cls.was
        cls.tmp.cleanup()

    def count(self, card, to, pieces=(), pairs="", name="made-up"):
        """(what is recorded, what is printed, folder of the run)"""
        say = io.StringIO()
        with contextlib.redirect_stdout(say):
            d = rerun.run(card, C.load()[card], folder(self.d / "add" / f"{name}-{to}", pieces, pairs, name=name), to, "someone")
        runs = [p for p in (self.d / "work" / "reruns").glob(f"{name}-1-{to}-*")]
        if d:  # what the program writes passes the checks of cards.py, but for the made-up snapshot
            found = C.check_problems(f"{d['date']}-someone-added-{name}-{to}.json", json.loads(json.dumps(d)), C.load()[card])
            self.assertEqual([x for x in found if not x.startswith("it was not counted from the open data")], [])
        return d, say.getvalue(), runs[0]

    def test_test_uses_a_frozen_program_and_keeps_old_and_new_apart(self):
        new = renumber(world(77, 6), 50000)
        d, said, run = self.count("T7", "test", new)
        self.assertIn("TRIAL", said)
        self.assertFalse((run / "model.pkl").exists())  # nothing was fitted
        self.assertEqual(d["model_md5"]["before"], d["model_md5"]["now"])
        self.assertEqual(set(d["numbers"]), {"old_before", "old_now", "new"})
        self.assertEqual((d["sizes"]["new"], d["verdict"], d["independent"]), (dict(cases=12, tablets=6), "not proven", False))
        self.assertIn("Too few new tablets", said)
        self.assertEqual(d["sizes_of_numbers"]["new"]["gain"], [12, 6])
        self.assertEqual(d["sizes_of_numbers"]["old_now"]["gain"], [len(self.held), len(self.held) // 2])
        again, _, _ = self.count("K1", "test", new)  # the same tables, without another run
        self.assertEqual(again["tables_md5"], d["tables_md5"])

    def test_old_tablets_under_new_numbers_do_not_enter(self):
        for half, to in (("dev", "test"), ("test", "train")):
            old = [f for n, f in enumerate(self.old) if ("dev" if n // 5 % 2 else "test") == half and n % 5 < 2][:6]
            d, said, run = self.count("T7", to, [twin(f, 100000) for f in old], name="twins")
            self.assertIsNone(d)
            self.assertIn("6 pieces with nearly the text of an old piece", said)
        # one piece is caught by its text; the piece joined to it, too short to compare, lies on the old tablet all the same
        first = twin(old[0], 100000)
        rest = [record(int(first["museumNumber"]["number"]) + 1, [[(s, False) for s in range(k, k + 4)] for k in (1, 9)])]
        d, said, run = self.count("T7", "test", [first, *rest, *renumber(world(77, 1), 50000)], name="half-caught")
        G = json.loads((run / "groups.json").read_text())
        self.assertEqual(G["root"][rest[0]["_id"]], G["root"][old[0]["_id"]])
        self.assertEqual(d["sizes"]["new"]["tablets"], 1)

    def test_a_dropped_pair_still_ties_two_tablets(self):
        a, b = self.tuning[0], self.held[0]
        blank = record(990002, [[(1, False)]], f"+ {a}\n+ {b}")
        blank["signs"] = "X"
        new = renumber(world(79, 2), 70000)
        for name, pieces, pairs in (
            ("no-sign", [blank | dict(notes=dict(text=""))], f"{a},K.990002,join,gap,yes,x\n{b},K.990002,join,gap,yes,x\n"),
            ("remark-only", [blank], ""),
            ("cdli-number", [blank | dict(notes=dict(text=""), externalNumbers=dict(cdliNumber="P123456"))], f"{b},K.990002,join,gap,yes,x\n"),
            ("absent", [], f"{a},K.990003,join,gap,yes,x\n{b},K 0990003,join,gap,no,x\n"),
            ("both", [], f"{a},{b},join,gap,yes,x\n{a},{b},copy,,yes,y\n"),
        ):
            with self.subTest(name), contextlib.redirect_stdout(io.StringIO()):
                rerun.run("T7", C.load()["T7"], folder(self.d / "add" / name, pieces + new, pairs, name=name), "train", "someone", plan_only=True)
                G = json.loads((next((self.d / "work" / "reruns").glob(f"{name}-1-*")) / "groups.json").read_text())
                self.assertEqual(G["root"][a], G["root"][b])
                self.assertIn(a, G["leave"])

    def test_a_join_against_a_sure_copy_ties_too(self):
        labels = json.loads((self.base() / "labels.json").read_text())
        p = next(p for p in labels if p["kind"] == "copy")
        with contextlib.redirect_stdout(io.StringIO()):
            rerun.run("T7", C.load()["T7"], folder(self.d / "add" / "against", renumber(world(79, 2), 70000), f"{p['a']},{p['b']},join,gap,yes,x\n", name="against"), "test", "someone", plan_only=True)
        run = next((self.d / "work" / "reruns").glob("against-1-*"))
        sure = self.d / "base-with-a-sure-copy"  # the made-up copies are all in doubt, so one is made sure
        shutil.copytree(self.base(), sure)
        p["doubt"] = ""
        (sure / "labels.json").write_text(json.dumps(labels))
        env = os.environ | {"JOINS_DATA": str(run / "data"), "JOINS_WORK": str(run), "JOINS_BASE": str(sure), "JOINS_PARSER": "old"}
        subprocess.run([sys.executable, "src/added.py", "labels", "test"], cwd=ROOT, env=env, check=True, capture_output=True)
        G = json.loads((run / "groups.json").read_text())
        self.assertEqual(G["root"][p["a"]], G["root"][p["b"]])
        self.assertEqual(json.loads((run / "plan.json").read_text())["dropped"]["pairs that contradict a sure pair of the old data"], 1)

    def test_tested_tablets_are_known_again_for_every_card(self):
        new = renumber(world(77, 3), 50000)
        cards = C.load()
        with tempfile.TemporaryDirectory() as t, unittest.mock.patch.object(C, "CARDS", Path(t)), unittest.mock.patch.object(C, "FEWEST", 3, create=True):
            for i in ("T7", "K1"):
                (Path(t) / i).mkdir()
                cards[i]["made_with"]["data"].append({"md5": signature(self.d / "data" / "fragments.json")})

            def count(card, name, pieces, pairs="", plan=False):
                with contextlib.redirect_stdout(io.StringIO()), unittest.mock.patch.object(rerun.os.path, "relpath", lambda p, r: str(p)):
                    d = rerun.run(card, cards[card], folder(self.d / "add" / name, pieces, pairs, name=name), "test", "someone")
                return d

            d = count("T7", "used", new)
            self.assertEqual((d["tested_before"], d["tested_unknown"], d["independent"]), (0, 0, True))
            path = next((Path(t) / "T7" / "checks").glob("*.json"))
            self.assertEqual(set(json.loads(path.read_text())["tested"]), {"count", "sha256"})  # no list in public
            self.assertNotIn("texts", path.read_text())
            self.assertGreater(count("K1", "used", new)["tested_before"], 0)
            d = count("T7", "again", renumber(new, 200000))  # the same clay, sign for sign, under numbers that nobody has seen
            self.assertEqual((d["tested_before"], d["independent"]), (15, False))
            rg = random.Random(3)
            # other pieces of the same tablets; the tested pieces are only named in pairs that are dropped
            more = [record(n + 300000 * k, [[(rg.randint(1, 250), False) for _ in range(9)] for _ in range(12)]) for n in range(100001, 100004) for k in (1, 2)]
            pairs = "".join(f"{more[2 * n]['_id']},{more[2 * n + 1]['_id']},join,gap,yes,x\n{more[2 * n]['_id']},{new[5 * n]['_id']},join,gap,yes,x\n" for n in range(3))
            d = count("T7", "later", more, pairs)
            self.assertGreater(d["tested_before"], 0)
            self.assertFalse(d["independent"])
            shutil.rmtree(verify.WORK / "tested")  # on another computer the list is missing
            d = count("T7", "fresh", renumber(world(99, 3), 55000))
            self.assertEqual((d["tested_before"], d["independent"]), (0, False))
            self.assertEqual(d["tested_unknown"], 4)

    def test_an_old_partner_leaves_both_sides(self):
        q = load(self.base() / "feat-test.pkl")
        a = list(q["Q"])[0]
        asked = lambda D: {D["ids"][c] for c in D["rows"][list(D["Q"]).index(a)]["c"]}
        labels = json.loads((self.base() / "labels.json").read_text())
        partners = {x for p in labels if a in (p["a"], p["b"]) for x in (p["a"], p["b"])}
        b = next(x for x in sorted(asked(q)) if x not in partners and x not in self.tuning and x not in self.held)
        d, said, run = self.count("T7", "search", renumber(world(80, 1), 80000), f"{a},{b},join,gap,yes,x\n", name="truth")
        before, now = (load(p / "feat-test.pkl") for p in (run / "before", run))
        if a not in json.loads((run / "groups.json").read_text())["leave"]:
            self.assertNotIn(b, asked(before) | asked(now))
        self.assertEqual(list(before["Q"]), list(q["Q"]))
        self.assertEqual(signature(self.base() / "model.pkl"), self.model)

    def test_train_leaves_the_check_alone(self):
        d, said, run = self.count("T7", "train", renumber(world(78, 6), 60000))
        self.assertEqual(d["sizes"]["train_now"]["tablets"], d["sizes"]["train_before"]["tablets"] + 6)
        self.assertEqual(d["sizes"]["check_now"], d["sizes"]["check_before"])
        self.assertNotIn("new", d["numbers"])
        self.assertFalse(d["independent"])
        self.assertNotEqual(d["model_md5"]["before"], d["model_md5"]["now"])
        self.assertEqual((signature(self.base() / "model.pkl"), d["model_md5"]["before"]), (self.model, self.model))
        self.assertIn("not a new proof", said)

    def test_a_join_between_the_halves_is_caught(self):
        a, b = self.tuning[0], self.held[0]
        n = [record(990001, [[(s, False) for s in range(k * 9 + 1, k * 9 + 9)] for k in range(20)])]
        pairs = f"{a},K.990001,join,gap,yes,x\n{b},K.990001,join,gap,yes,x\n"  # the new piece ties a tuning tablet to a held-out one
        d, said, run = self.count("T7", "train", n + renumber(world(79, 2), 70000), pairs, "bridge")
        G = json.loads((run / "groups.json").read_text())
        self.assertEqual(G["root"][a], G["root"][b])
        self.assertIn(a, G["leave"])
        self.assertEqual(d["sizes"]["left"], 2)  # both pieces of the tuning tablet
        self.assertEqual(d["sizes"]["train_now"]["cases"], d["sizes"]["train_before"]["cases"] - 2 + 4)
        trained = set(load(run / "feat-added.pkl")["Q"])
        self.assertFalse(trained & {a, b, "K.990001"})
        self.assertGreater(d["dropped"]["joins on a held-out tablet, kept out of training"], 0)
        d, said, run = self.count("T7", "test", n + renumber(world(79, 2), 70000), pairs, "bridge")
        self.assertIn(b, json.loads((run / "groups.json").read_text())["leave"])
        self.assertEqual(d["sizes"]["check_now"]["cases"], d["sizes"]["check_before"]["cases"] - 2)
        self.assertEqual(d["sizes_of_numbers"]["old_before"], d["sizes_of_numbers"]["old_now"])
        self.assertEqual(d["sizes"]["new"]["tablets"], 2)

    def test_search_grows_the_collection_only(self):
        b = self.held[2]
        new = renumber(world(80, 6), 80000)
        d, said, run = self.count("T7", "search", new, f"{b},{new[0]['_id']},join,gap,yes,x\n")
        s = d["sizes"]
        self.assertEqual((s["searched"]["now"] - s["searched"]["before"], s["new"], s["check_now"]), (30, None, s["check_before"]))
        self.assertFalse((run / "model.pkl").exists())
        old, now = (load(p / "feat-test.pkl") for p in (self.base(), run))
        self.assertEqual(list(old["Q"].items()), list(now["Q"].items()))  # the same questions with the same answers
        self.assertNotIn(new[0]["_id"], {now["ids"][c] for q, r in zip(now["Q"], now["rows"]) if q == b for c in r["c"]})  # neither right nor wrong

    def test_the_old_numbers_are_those_of_the_old_program(self):
        """'Before' is what final.py itself writes: the same rows, with other codes for the tablets."""
        _, _, run = self.count("T7", "search", renumber(world(82, 1), 30000), name="small")
        env = os.environ | {"JOINS_DATA": str(self.d / "data"), "JOINS_WORK": str(self.base()), "JOINS_PARSER": "old"}
        subprocess.run([sys.executable, "src/final.py", "heldout"], cwd=ROOT, env=env, check=True, capture_output=True)
        rows = lambda p: sorted(l.split(",", 1)[1] for l in p.read_text().splitlines())
        self.assertEqual(rows(self.base() / "results" / "T7.csv"), rows(run / "out" / "old-before" / "T7.csv"))

    def test_nothing_new_stops_before_counting(self):
        d, said, run = self.count("T7", "test", self.old[:5], name="old-stuff")
        self.assertIsNone(d)
        self.assertIn("5 pieces already in the snapshot", said)
        self.assertIn("STOP", said)
        self.assertFalse((run / "out").exists())

    def test_pairs_for_k2(self):
        new = renumber(world(81, 8), 90000)
        d, said, run = self.count("K2", "test", new, name="no-copies")
        self.assertIsNone(d)
        self.assertIn("one of the two is missing", said)
        # a copy of the first text that breaks off elsewhere, so that no shared passage gives it away
        copies = "".join(f"{new[k * 5]['_id']},{new[k * 5 + 12]['_id']},copy,,yes,a catalogue\n" for k in range(5))
        d, said, run = self.count("K2", "test", new, copies, name="for-k2")
        self.assertEqual(d["numbers"]["old_before"].keys(), d["numbers"]["new"].keys())
        self.assertEqual((d["sizes"]["new"]["joins"], d["sizes"]["new"]["copies"]), (8, 5))
        self.assertIsNotNone(d["numbers"]["new"]["named"][0])
        self.assertIsNone(d["model_md5"])
        with self.assertRaises(SystemExit) as e:
            self.count("K2", "train", renumber(world(81, 8), 90000), name="for-k2")
        self.assertIn("trains nothing", str(e.exception))


SOUND = [a + b for a in ("ba", "di", "ku", "la", "mi", "nu", "pa", "ri") for b in ("ba", "di", "ku", "la", "mi", "nu", "pa", "ri", "da", "gi")]


def named_texts(seed, works, first, tablets=4):
    """(eBL records, CDLI catalogue rows, CDLI texts): every work on some tablets of both collections, each line with its place in the work."""
    rg, pieces, cat, atf = random.Random(seed), [], [], []
    for w in range(works):
        text = [[rg.randrange(80) for _ in range(9)] for _ in range(14)]
        for t in range(tablets):
            n = first + w * tablets + t
            a = rg.randrange(4)
            f = record(n, [[(0, False)]])
            rows = [(k + 1, [x if rg.random() > 0.2 else (x + 1) % 80 for x in text[k]]) for k in range(a, a + 10)]
            f["atf"] = "@obverse\n" + "\n".join(f"{k}'. {' '.join(SOUND[x] for x in l)}\n// Epos {SOUND[(seed + w) % 80]}{SOUND[w % 80]} {k}" for k, l in rows)
            f["signs"] = "\n".join(" ".join(f"ABZ{x + 1}" for x in l) for _, l in rows)
            pieces.append(f)
            cat.append(dict(id_text=str(n), genre="Literary", period="Neo-Assyrian", museum_no=f"XX {n}", accession_no=""))
            atf.append(f"&P{n} = XX {n}\n@obverse\n" + "".join(f"{k}. {' '.join(SOUND[x] for x in l)}\n>>Q{seed:03}{w:03} {k:03}\n" for k, l in rows))
    return pieces, cat, atf


def write_cdli(p, cat, atf, names):
    p.mkdir(parents=True, exist_ok=True)
    (p / names[0]).write_text("".join(atf))
    with open(p / names[1], "w", newline="") as f:
        w = csv.DictWriter(f, list(cat[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(cat)


class Texts(unittest.TestCase):
    """I1 and G1 the whole way."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.d = Path(cls.tmp.name)
        cls.pieces, cat, atf = named_texts(1, 30, 900000)
        write_cdli(snapshot(cls.d, cls.pieces, {f["_id"]: "dev" for f in cls.pieces}) / "cdli", cat, atf, ("cdliatf_unblocked.atf", "cdli_cat.csv"))
        verify.DATA, verify.WORK, cls.was = cls.d / "data", cls.d / "work", (verify.DATA, verify.WORK)

    @classmethod
    def tearDownClass(cls):
        verify.DATA, verify.WORK = cls.was
        cls.tmp.cleanup()

    def count(self, card, to, new, pairs="", name="texts"):
        say, (pieces, cat, atf) = io.StringIO(), new
        p = self.d / "add" / f"{name}-{to}"
        write_cdli(p, cat, atf, ("cdli.atf", "cdli_cat.csv"))
        with contextlib.redirect_stdout(say):
            d = rerun.run(card, C.load()[card], folder(p, pieces, pairs, name=name), to, "someone")
        return d, say.getvalue(), next((self.d / "work" / "reruns").glob(f"{name}-1-{to}-{card}-*"))

    def base(self):
        return next((self.d / "work" / "reruns").glob("_old-*"))

    def rows(self, run, name):
        return sorted(p.read_text() for p in (run / "out" / name).glob("*.csv"))

    def test_i1(self):
        new = named_texts(2, 4, 950000)
        d, said, run = self.count("I1", "test", new)
        self.assertFalse((run / "identify-model.pkl").exists())
        self.assertEqual(d["sizes"]["new"], dict(cases=32, tablets=16))  # the same text in eBL and in CDLI: one tablet, not two
        self.assertEqual(d["sizes_of_numbers"]["new"]["gain"], [16, 16])  # the tablets of CDLI
        self.assertFalse(d["independent"])  # 16 tablets decide, too few
        d, said, run = self.count("I1", "train", new)
        self.assertEqual(d["sizes"]["train_now"]["tablets"], d["sizes"]["train_before"]["tablets"] + 16)
        self.assertEqual(d["change"]["gain"], [0, 0, 0])  # this number does not depend on training
        self.assertNotEqual(d["model_md5"]["before"], d["model_md5"]["now"])
        d, said, run = self.count("I1", "search", new)
        self.assertEqual(d["sizes"]["searched"]["now"] - d["sizes"]["searched"]["before"], 16)
        self.assertEqual(d["sizes_of_numbers"]["old_before"]["place"], d["sizes_of_numbers"]["old_now"]["place"])

    def test_i1_does_not_test_on_old_texts_under_new_numbers(self):
        _, cat, atf = named_texts(1, 30, 900000)
        half = lambda i: int(hashlib.sha256(f"restore|{i}".encode()).hexdigest(), 16) % 2
        k = [n for n, r in enumerate(cat) if half("P" + r["id_text"]) == 0][:6]
        again = [], [cat[n] | dict(id_text=str(990000 + n), museum_no=f"YY {n}") for n in k], [atf[n].replace("&P" + cat[n]["id_text"], f"&P{990000 + n}") for n in k]
        p = self.d / "add" / "doubles"
        write_cdli(p, *again[1:], ("cdli.atf", "cdli_cat.csv"))
        say = io.StringIO()
        with contextlib.redirect_stdout(say):
            self.assertIsNone(rerun.run("I1", C.load()["I1"], folder(p, name="doubles"), "test", "someone"))
        self.assertIn("6 records with nearly the text of an old one", say.getvalue())

    def test_g1(self):
        new = named_texts(3, 4, 960000)
        d, said, run = self.count("G1", "test", new)
        self.assertFalse((run / "fill-model.pkl").exists())
        self.assertEqual(d["sizes"]["new"]["tablets"], 16)
        self.assertGreater(d["numbers"]["new"]["program"][0], 0.3)
        d, said, run = self.count("G1", "train", new)
        self.assertGreater(d["sizes"]["train_now"]["cases"], d["sizes"]["train_before"]["cases"])
        self.assertEqual(d["sizes"]["check_now"], d["sizes"]["check_before"])

    def test_a_tablet_in_both_halves_leaves(self):
        half = lambda i: int(hashlib.sha256(f"restore|{i}".encode()).hexdigest(), 16) % 2
        a, b = (next(f["_id"] for f in self.pieces if half(f["_id"]) == h) for h in (0, 1))  # tuning, check
        new = named_texts(4, 1, 970000)
        n = new[0][0]["_id"]
        pairs = f"{a},{n},join,gap,yes,x\n{b},{n},join,gap,yes,x\n"
        for card in ("I1", "G1"):
            d, _, run = self.count(card, "train", new, pairs, "bridge")
            t = load(run / "tablets.pkl")
            self.assertEqual((len(t["torn"]), [t["half"][x] for x in t["torn"]]), (1, ["check"]))
            self.assertEqual(d["sizes"]["check_now"], d["sizes"]["check_before"])
        d, _, run = self.count("G1", "test", new, pairs, "bridge")
        self.assertGreater(d["sizes"]["left"], 0)
        self.assertEqual(d["sizes_of_numbers"]["old_before"]["program"], d["sizes_of_numbers"]["old_now"]["program"])

    def test_links_of_dropped_pairs_reach_the_texts(self):
        half = lambda i: int(hashlib.sha256(f"restore|{i}".encode()).hexdigest(), 16) % 2
        a, b = (next(f["_id"] for f in self.pieces if half(f["_id"]) == h) for h in (0, 1))  # tuning, check
        pairs = f"{a},K.990003,join,gap,yes,x\n{b},K.990003,join,gap,no,x\n"  # a piece that nobody has
        _, _, run = self.count("I1", "test", named_texts(4, 1, 970000), pairs, "absent")
        self.assertEqual(len(load(run / "tablets.pkl")["torn"]), 1)

    def test_two_old_tablets_that_are_one_are_one_on_both_sides(self):
        """Two copies of one text in the check turn out to be one tablet: the lines of one no longer help the other, neither before nor now."""
        half = lambda i: int(hashlib.sha256(f"restore|{i}".encode()).hexdigest(), 16) % 2
        works = [[f["_id"] for f in self.pieces[n : n + 4] if half(f["_id"])] for n in range(0, len(self.pieces), 4)]
        a, b = next(w for w in works if len(w) > 1)[:2]
        for card in ("I1", "G1"):
            d, _, run = self.count(card, "search", named_texts(6, 1, 975000), f"{a},{b},join,gap,yes,x\n", "one")
            B0, B = (load(p / "manuscripts.pkl")["R"] for p in (run / "before", run))
            tab = [{r["id"]: r["tab"] for r in R} for R in (B0, B)]
            self.assertEqual([t[a] == t[b] for t in tab], [True, True])
            n = d["sizes_of_numbers"]
            self.assertEqual(n["old_before"]["program"], n["old_now"]["program"])
            for k, c in n["common"].items():  # G1 may be sure of other answers now; only those it gave on both sides are compared
                self.assertTrue(c is None or c[0] <= min(n["old_before"][k][0], n["old_now"][k][0]), k)
            self.assertEqual(d["sizes"]["left"], 0)

    def test_nothing_learned_from_nothing(self):
        """If not one tablet enters, training gives the old program again, to the last digit."""
        new = named_texts(5, 1, 980000)
        self.count("G1", "train", new, name="same")
        base, run = self.base(), next((self.d / "work" / "reruns").glob("same-1-train-G1-*"))
        for f in ("manuscripts.pkl", "tablets.pkl"):
            (run / f).unlink()
        D = load(base / "manuscripts.pkl")
        with open(run / "manuscripts.pkl", "wb") as f:
            pickle.dump(D, f)
        info = json.loads((run / "data" / "added.json").read_text())
        (run / "data" / "added.json").write_text(json.dumps(info | dict(pieces=[], cdli=[])))
        shutil.rmtree(run / "out")
        env = os.environ | {"JOINS_DATA": str(run / "data"), "JOINS_WORK": str(run), "JOINS_BASE": str(base), "JOINS_PARSER": "old"}
        for step in ("texts", "gaps"):
            r = subprocess.run([sys.executable, "src/added.py", step, "train"], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.rows(run, "old-before"), self.rows(run, "old-now"))
        a, b = load(base / "manuscripts.pkl"), load(run / "manuscripts.pkl")
        self.assertEqual([(r["id"], r["tab"]) for r in a["R"]], [(r["id"], r["tab"]) for r in b["R"]])


if __name__ == "__main__":
    unittest.main()
