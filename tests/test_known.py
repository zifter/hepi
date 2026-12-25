"""known.py finds what is on record, understands different spellings and never says "new"."""

import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import build_site, check_repo, known, known_build

SAME = [
    ("K.6765", "K 06765", "K. 6765", "k6765", "K 6765 "),
    ("Rm-II.33", "Rm 2, 33", "Rm 2, 033", "Rm.2,33", "Rm II 33", "rm-ii.33"),
    ("1881,0204.210", "1881-02-04, 0210", "81-2-4, 210", "81-2-4,210"),
    ("1888,0512.592", "1888-05-12 Bu, 0592", "Bu 88-5-12, 592"),
    ("BM.34050", "BM 034050"),
    ("Sp-II.600", "Sp 2, 600"),
    ("K.2018.A", "K 02018a"),
    ("SU-1951.207", "SU 1951, 207"),
    ("KBo 17.42", "KBo 17.042", "kbo 17.42"),
    ("1562/c", "1562/C"),
]


def run(*a, records=""):
    out = io.StringIO()
    env = {k: v for k, v in os.environ.items() if k != "EBL_RECORDS"} | ({"EBL_RECORDS": records} if records else {})
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()), mock.patch.dict(os.environ, env, clear=True):
        code = known.main(list(a))
    return code, out.getvalue()


class Numbers(unittest.TestCase):
    def test_spellings(self):
        for group in SAME:
            self.assertEqual(len({known.key(x) for x in group}), 1, group)
        self.assertEqual(len({known.key(g[0]) for g in SAME}), len(SAME))
        self.assertNotEqual(known.key("Rm.33"), known.key("Rm-II.33"))
        self.assertNotEqual(known.key("K.3061"), known.key("K.3061.A"))

    def test_the_page_reads_numbers_the_same_way(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed")
        page = (ROOT / "docs/index.html").read_text(encoding="utf8")
        js = page[page.index("function tidyNo") : page.index("const loadK=")]
        some = [x for g in SAME for x in g] + sorted({r[c] for r in known.rows() for c in "ab"})[::7]
        code = (
            js
            + "const X=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(X.map(x=>[keyNo(x),partOf(keyNo(x),32)])))"
        )
        got = json.loads(subprocess.run([node, "-e", code], input=json.dumps(some), capture_output=True, text=True, check=True).stdout)
        self.assertEqual(got, [[known.key(x), build_site.part(known.key(x), 32)] for x in some])
        parts = dict(re.findall(r"'?([\w-]+)'?:(\d+)", re.search(r"const PARTS=\{(.*?)\}", page)[1]))
        self.assertEqual({k: int(v) for k, v in parts.items()}, {k: v[0] for k, v in build_site.PARTS.items()})


class Lookup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = known.Registry()

    def test_the_join_we_overlooked(self):
        self.assertTrue({known.key(x) for x in ("K.8464", "K.18020")} <= self.R.tablet("K 06765"))
        code, out = run("K.6765", "K.18020")
        self.assertEqual(code, 1)
        self.assertIn("ALREADY KNOWN", out)
        self.assertIn("https://cdli.earth/P396784", out)

    def test_chain(self):
        p = self.R.pair("ND.5566", "ND 05556")
        self.assertEqual((p["verdict"], p["direct"]), ("same", False))
        self.assertGreater(len(self.R.path("ND.5566", "ND.5556")), 1)

    def test_a_suggestion_is_not_a_join(self):
        for a, b in (("Rm-II.33", "K.6765"), ("K 6765", "Rm 2, 33")):
            self.assertEqual(self.R.pair(a, b)["verdict"], "suggested")
        self.assertNotIn(known.key("Rm-II.33"), self.R.tablet("K.6765"))

    def test_a_doubted_link_is_shown_and_kept(self):
        for a, b, direct in (("K.1289", "K.2351", True), ("K 08105", "K.12938", False), ("1879,0708.30", "79-7-8, 37", True)):
            code, out = run(a, b)
            self.assertEqual(code, 1)
            self.assertIn("ALREADY KNOWN", out)  # the source said so, and its line stays
            self.assertIn("DOUBTED BY US, text contradicts", out.split("\nPAIR")[1])
            self.assertEqual(self.R.pair(a, b)["direct"], direct)
        self.assertIn("source disagrees with itself", run("K.4639", "K.16958")[1])
        self.assertNotIn("DOUBTED", run("K.6765", "K.8464")[1])

    def test_a_mark_can_be_for_one_line_only(self):
        self.assertEqual(len(self.R.doubts("K.2351", "K.1289", "K.1289 notes")), 2)
        self.assertEqual([m["status"] for m in self.R.doubts("K.2351", "K.1289", "another record")], ["text contradicts"])

    def test_rejected(self):
        self.assertIn("rejected", {r["relation"] for r in self.R.pair("K.3426", "DT.71")["lines"]})

    def test_nothing_found_is_not_new(self):
        code, out = run("K.1", "K.2")
        self.assertEqual(code, 0)
        self.assertIn("not found in these sources", out)
        self.assertIn("does NOT mean that it is new", out)
        self.assertIn("NOT CHECKED", out)
        self.assertIn("https://www.ebl.lmu.de/library/K.1", out)

    def test_wrong_input(self):
        self.assertEqual(run()[0], 2)
        self.assertEqual(run("hello", "K.1")[0], 2)

    def test_own_records(self):
        n = lambda x: dict(prefix="Zz", number=str(x), suffix="")
        with tempfile.TemporaryDirectory() as d:
            for i, J in ((1, [[dict(museumNumber=n(1)), dict(museumNumber=n(2))], [dict(museumNumber=n(3))]]), (4, [])):
                (Path(d) / f"Zz.{i}.json").write_text(json.dumps(dict(museumNumber=n(i), joins=J)))
            (Path(d) / "list.json").write_text("[]")
            code, out = run("Zz.1", "Zz.3", records=d)
            self.assertEqual(code, 1)
            self.assertIn("ALREADY KNOWN", out)
            self.assertIn("SAME TABLET (GAP), your eBL records", out)
            code, out = run("Zz.4", "Zz.5", records=d)
            self.assertEqual(code, 0)
            self.assertIn("the record is there and lists no join", out)  # looked at, nothing there
            self.assertIn("NO RECORD of this piece, so its joins are unknown", out)  # not looked at

    def test_many_pairs(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.csv"
            f.write_text('K.6765,K.8464\nK.1,K.2\n"Rm 2, 33",K.6765\n')
            code, out = run("--file", str(f))
        self.assertEqual(code, 1)
        self.assertEqual(
            [l.split("\t")[-1] for l in out.split("\n")[:3]], ["already known", "not found in these sources", "already suggested"]
        )


class Build(unittest.TestCase):
    def test_cdli(self):
        f = lambda v, cut=False: known_build.links(known_build.cdli_chain(v, cut)[0])
        self.assertEqual(f("K 06765 + K 08464 (+) K 18020"), [("K.6765", "K.8464", "join"), ("K.8464", "K.18020", "same tablet (gap)")])
        self.assertEqual(f("Bo 1 + (?) Bo 2 + Bo 3"), [("Bo 1", "Bo 2", "suggested"), ("Bo 1", "Bo 3", "join")])
        self.assertEqual(f("BM 034067 + 035010"), [("BM.34067", "BM.35010", "join")])
        self.assertEqual(f("ND 01 + ND 02 + ND 0", True), [("ND.1", "ND.2", "join")])
        self.assertEqual(f("W 14363 + W 14364,a + b"), [])  # what is "b"? It goes to unresolved.csv
        self.assertEqual(known_build.cdli_chain("BM 1 +", False)[1], ["a piece without a number"])

    def test_tlhdig(self):
        f = lambda h: known_build.links(known_build.tlh_chain(h)[0])
        T = "<AO:TxtPubl>{}</AO:TxtPubl>".format
        self.assertEqual(f(T("KBo 1.1 {€1} (+) KBo 1.2 {€2}")), [("KBo 1.1", "KBo 1.2", "same tablet (gap)")])
        self.assertEqual(f(T("KBo 1.1") + "<AO:DirectJoin/>" + T("KBo 1.2")), [("KBo 1.1", "KBo 1.2", "join")])
        self.assertEqual(f(T("KBo 1.1 + KBo 1.2") + "<AO:InvNr>1/a + 2/b</AO:InvNr>"), [("KBo 1.1", "KBo 1.2", "join")])
        self.assertEqual(f(T("KBo 1.1") + "+ <AO:InvNr>Bo 5</AO:InvNr>"), [("KBo 1.1", "Bo 5", "join")])
        self.assertEqual(f(T("KBo 1.1 KBo 1.2 + KBo 1.3")), [])

    def test_marks(self):
        head, good = ",".join(known.MARKS) + "\n", "K.1289,K.2351,text contradicts,K.1289 notes,known-joins/contradicted.md#the-surviving-text-contradicts-the-link,2026-12-25\n"
        check = lambda t: check_repo.problems("known-joins/contradicted.csv", t.encode())
        self.assertFalse(check(head + good))
        self.assertTrue(check(head + good + good))
        for a, b in (("K.2351", "K.2"), ("text contradicts", "wrong"), ("K.1289 notes", "K.7 notes"), ("#the-", "#no-"), ("2026-12-25", "today")):
            self.assertTrue(check(head + good.replace(a, b, 1)), b)

    def test_format(self):
        head = ",".join(known.COLUMNS) + "\n"
        good = "K.1,K.2,join,cdli,P000001 museum_no,https://cdli.earth/P000001,,,2026-12-25\n"
        check = lambda t, p="known-joins/cdli/links.csv": check_repo.problems(p, t.encode())
        self.assertFalse(check(head + good))
        self.assertTrue(check(good))
        self.assertTrue(check(head + good + good))
        self.assertTrue(check(head + good, "known-joins/tlhdig/links.csv"))
        for a, b in (
            ("K.2", "K 01"),
            ("K.2", "K 02"),
            ("join", "maybe"),
            ("P000001 museum_no", ""),
            ("cdli.earth", "example.org"),
            ("2026-12-25", "today"),
        ):
            self.assertTrue(check(head + good.replace(a, b, 1)), b)


if __name__ == "__main__":
    unittest.main()
