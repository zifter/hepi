"""Counting again with added material, on made-up tablets only: what may enter, what is thrown out, and that the old numbers do not move."""

import contextlib, copy, csv, hashlib, io, json, os, pickle, subprocess, sys, tempfile, unittest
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

    def test_a_changed_file_is_noticed(self):
        folder(self.p, world(1, 1))
        (self.p / "fragments.json").write_text(json.dumps(world(2, 1)))
        self.says("raise the version too")


class Merge(unittest.TestCase):
    def merge(self, pieces, pairs=""):
        with tempfile.TemporaryDirectory() as d:
            return A.merge(world(5, 2), A.Addition(folder(Path(d), pieces, pairs)))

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


class Records(unittest.TestCase):
    def one(self, **more):
        c = C.load()["T7"]
        now = C.numbers(c)
        d = dict(
            kind=C.ADDED, date="2026-12-31", by="someone", result="done", to="test", base={"fragments.json": c["made_with"]["data"][0]["md5"]},
            addition=dict(name="x", version="1", source="s", licence="CC0", date="2026-12-30", files={"pairs.csv": "0"}), sizes={}, dropped={}, run=1,
            rule=c["rule"], rule_sha256=C.rule_hash(c), commit="0", code_sha256="0", programs={}, numbers=dict(old_before=now, old_now=now, new=now),
            change={}, verdict="holds", independent=True, tested=["0"], tested_before=0, model_md5=dict(before="1", now="1"),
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
        self.says("not frozen", model_md5=dict(before="1", now="2"))
        self.says("stand apart", numbers=dict(old_now={}))
        self.says("not counted from the open data", base={"fragments.json": "0"})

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
        self.assertEqual({i for i, c in cards.items() if c["status"] == "runs"}, set(A.SUPPORT) | {i for i in A.NOT_HERE if isinstance(i, str)})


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
            self.assertEqual(found, ["it was not counted from the open data that the card names"])
        return d, say.getvalue(), runs[0]

    def test_test_uses_a_frozen_program_and_keeps_old_and_new_apart(self):
        new = renumber(world(77, 6), 50000)
        d, said, run = self.count("T7", "test", new)
        self.assertIn("TRIAL", said)
        self.assertFalse((run / "model.pkl").exists())  # nothing was fitted
        self.assertEqual(d["model_md5"]["before"], d["model_md5"]["now"])
        self.assertEqual(set(d["numbers"]), {"old_before", "old_now", "new"})
        self.assertEqual((d["sizes"]["new"], d["independent"]), (dict(cases=12, tablets=6), True))
        self.assertEqual(d["sizes_of_numbers"]["new"]["gain"], [12, 6])
        self.assertEqual(d["sizes_of_numbers"]["old_now"]["gain"], [len(self.held), len(self.held) // 2])
        self.assertIn("independent check", said)
        again, _, _ = self.count("K1", "test", new)  # the same tables, without another run
        self.assertEqual(again["tables_md5"], d["tables_md5"])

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
        env = os.environ | {"JOINS_DATA": str(self.d / "data"), "JOINS_WORK": str(self.base())}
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
    import random

    rg, pieces, cat, atf = random.Random(seed), [], [], []
    for w in range(works):
        text = [[rg.randrange(80) for _ in range(9)] for _ in range(14)]
        for t in range(tablets):
            n = first + w * tablets + t
            a = rg.randrange(4)
            f = record(n, [[(0, False)]])
            rows = [(k + 1, [x if rg.random() > 0.08 else (x + 1) % 80 for x in text[k]]) for k in range(a, a + 10)]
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
        self.assertEqual(d["sizes"]["new"], dict(cases=32, tablets=32))
        self.assertEqual(d["sizes_of_numbers"]["new"]["gain"], [16, 16])  # the tablets of CDLI
        self.assertTrue(d["independent"])
        d, said, run = self.count("I1", "train", new)
        self.assertEqual(d["sizes"]["train_now"]["tablets"], d["sizes"]["train_before"]["tablets"] + 32)
        self.assertEqual(d["change"]["gain"], [0, 0, 0])  # this number does not depend on training
        self.assertNotEqual(d["model_md5"]["before"], d["model_md5"]["now"])
        d, said, run = self.count("I1", "search", new)
        self.assertEqual(d["sizes"]["searched"]["now"] - d["sizes"]["searched"]["before"], 32)
        self.assertEqual(d["sizes_of_numbers"]["old_before"]["place"], d["sizes_of_numbers"]["old_now"]["place"])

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

    def test_nothing_learned_from_nothing(self):
        """If not one tablet enters, training gives the old program again, to the last digit."""
        import shutil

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
        env = os.environ | {"JOINS_DATA": str(run / "data"), "JOINS_WORK": str(run), "JOINS_BASE": str(base)}
        for step in ("texts", "gaps"):
            r = subprocess.run([sys.executable, "src/added.py", step, "train"], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.rows(run, "old-before"), self.rows(run, "old-now"))
        a, b = load(base / "manuscripts.pkl"), load(run / "manuscripts.pkl")
        self.assertEqual([(r["id"], r["tab"]) for r in a["R"]], [(r["id"], r["tab"]) for r in b["R"]])


if __name__ == "__main__":
    unittest.main()
