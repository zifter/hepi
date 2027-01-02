"""Which fragment of a Hittite tablet has which number. The headers are made up, but every form of them occurs in TLHdig."""

import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
P, V = "<AO:TxtPubl>%s</AO:TxtPubl>", "<AO:InvNr>%s</AO:InvNr>"
HEADERS = {
    # the reader used until 2027-01-02 had these wrong
    "mark before the number": P % "{€1} KBo 999.1 + {€2} KBo 999.2",
    "both lists with marks before": P % "{€1}KBo 999.1 + {€2}KBo 999.2" + V % "{€1}901/b + {€2}902/c",
    "two lists": P % "KUB 999.1 {€1} + KUB 999.2 {€2}" + V % "Bo 99901 {€1} + Bo 99902 {€2}",
    "one number, two marks": P % "KBo 999.1" + "{€2} (+) " + P % "KBo 999.2" + "{€1} (+) " + P % "KBo 999.1" + "{€3}",
    "first without its mark": "KBo 999.1(+) " + P % "KBo 999.1" + "{€1} (+) " + P % "KBo 999.2" + "{€2}",
    "two numbers side by side": P % "KUB 999.1 Bo 99901",
    "lost bracket": P % "KBo 999.1 {€1}" + " + " + P % "KBo 999.2<del_in/>€2}",
    "other marks in the tag": '<AO:TxtPubl nr="1">KBo 999.1</AO:TxtPubl><AO:DirectJoin/><AO:TxtPubl nr="{€2}">KBo 999.2</AO:TxtPubl>',
    "a remark": P % "KBo 999.1 {€1} see the file" + P % "KBo 999.2 {€2}",
    # and these right
    "joiner cut by a tag": "<AO:TxtPubl>KBo 999.1</AO:TxtPubl>{€1} (+ <AO:TxtPubl>) KBo 999.2</AO:TxtPubl>{€2}",
    "a name without a figure": P % "Kelly A",
    "the same with a mark": P % "KBo 999.1 {€1} + Fragment {€2}",
    "plain": P % "KUB 999.1 {€1} + KBo 999.2 {€2} (+) KBo 999.3 {€3}",
    "attribute": '<AO:TxtPubl nr="€1">KBo 999.1</AO:TxtPubl><AO:DirectJoin/><AO:TxtPubl nr="€2">KBo 999.2</AO:TxtPubl>',
    "slip in the tag": '<AO:TextPubl nr="€1">KBo 999.1</AO:TextPubl><AO:InDirectJoin/><AO:TextPubl nr="€2">KBo 999.2</AO:TextPubl>',
    "mark of the piece before": P % "KBo 999.1a +" + V % "Bo 99901" + P % " {€1} (+) KBo 999.1b {€2}",
    "one piece": P % "KUB 999.1" + V % "Bo 99901",
    "doubt": P % "KUB 999.1 {€1} (+)? KUB 999.2 {€2}",
}

# In a process of its own: importing hit_read.py moves the work folder of the whole program.
CHECK = """
import json, sys
from hit_read import document
page = "<AO:Manuscripts>%s</AO:Manuscripts><text><lb lnr='{€1} Vs. 1'/></text>"
print(json.dumps({k: document("TLH/CTH 1_XML_X/a.xml", page % h) for k, h in json.load(sys.stdin).items()}))
"""


def read(src):
    with tempfile.TemporaryDirectory() as d:
        env = os.environ | {"JOINS_WORK": d, "JOINS_DATA": d, "PYTHONPATH": str(src), "PYTHONUTF8": "1"}
        r = subprocess.run([sys.executable, "-c", CHECK], cwd=src, env=env, input=json.dumps(HEADERS), capture_output=True, text=True, encoding="utf8")
    if r.returncode:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout.splitlines()[-1])


class Header(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = read(SRC)

    def marks(self, k):
        return [(m, n) for n, m, *_ in self.o[k]["names"]]

    def test_a_mark_belongs_to_its_own_number(self):
        two = [(1, "KBo 999.1"), (2, "KBo 999.2")]
        for k in ("mark before the number", "both lists with marks before", "first without its mark", "lost bracket", "other marks in the tag", "a remark", "attribute", "slip in the tag", "joiner cut by a tag"):
            self.assertEqual(self.marks(k), two, k)
        self.assertEqual(self.marks("plain"), [(1, "KUB 999.1"), (2, "KBo 999.2"), (3, "KBo 999.3")])
        self.assertEqual(self.marks("mark of the piece before"), [(None, "KBo 999.1a"), (1, "Bo 99901"), (2, "KBo 999.1b")])

    def test_the_second_list_names_the_same_pieces(self):
        self.assertEqual(self.marks("two lists"), [(1, "KUB 999.1"), (2, "KUB 999.2")])
        self.assertEqual(self.o["two lists"]["also"], ["Bo 99901", "Bo 99902"])
        self.assertEqual(self.o["two lists"]["alias"], [])  # other numbers of the tablet, but of no single piece
        self.assertEqual(self.marks("a name without a figure"), [(None, "Kelly A")])
        self.assertEqual(self.marks("the same with a mark"), [(1, "KBo 999.1"), (2, "Fragment")])
        for k in ("one piece", "two numbers side by side"):
            self.assertEqual((self.marks(k), self.o[k]["alias"]), ([(None, "KUB 999.1")], ["Bo 99901"]), k)

    def test_one_number_may_have_two_marks(self):
        self.assertEqual(self.marks("one number, two marks"), [(2, "KBo 999.1"), (1, "KBo 999.2"), (3, "KBo 999.1")])

    def test_joiners(self):
        self.assertEqual([(j, q) for *_, j, q in self.o["plain"]["names"]], [("", False), ("+", False), ("(+)", False)])
        for k in ("slip in the tag", "joiner cut by a tag"):
            self.assertEqual([j for *_, j, _ in self.o[k]["names"]], ["", "(+)"], k)
        self.assertEqual([(j, q) for *_, j, q in self.o["doubt"]["names"]], [("", False), ("(+)", True)])


if __name__ == "__main__":
    unittest.main()
