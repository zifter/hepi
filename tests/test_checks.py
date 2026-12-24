"""The repository checks catch what they should."""

import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_links, check_repo


class Repo(unittest.TestCase):
    def test_photos_and_large_files(self):
        self.assertTrue(check_repo.problems("a.png", b"\x89PNG\0\xff"))
        self.assertTrue(check_repo.problems("a.csv", b"1," * 200_000))
        self.assertFalse(check_repo.problems("a.csv", b"1,2\n"))
        self.assertFalse(check_repo.problems("a.bib", b"@misc{a,\n  title = {b}\n}\n"))

    def test_drawings_and_page(self):
        svg = b"<svg xmlns='http://www.w3.org/2000/svg'><a href='#x'/></svg>"
        self.assertFalse(check_repo.problems("assets/a.svg", svg))
        self.assertTrue(check_repo.problems("a.svg", svg))
        self.assertTrue(check_repo.problems("assets/a.svg", svg.replace(b"<a", b"<script/><a")))
        self.assertTrue(check_repo.problems("assets/a.png", b"x"))
        self.assertFalse(check_repo.problems("docs/index.html", b"<p>x</p>"))
        self.assertTrue(check_repo.problems("index.html", b"<p>x</p>"))
        self.assertFalse(check_repo.problems("a.md", b"!" + b"[x](assets/a.svg)"))

    def test_private_data(self):
        self.assertTrue(check_repo.problems("a.md", b"see " + b"/Us" + b"ers/me/x"))
        self.assertTrue(check_repo.problems("a.md", b"me" + b"@" + b"example.org"))
        self.assertTrue(check_repo.problems("a.md", b"!" + b"[x](http://a/b)"))

    def test_candidates(self):
        t = (ROOT / "candidates/TEMPLATE.md").read_text()
        self.assertFalse(check_repo.candidate("K.1--K.2.md", t))
        self.assertTrue(check_repo.candidate("K.1--K.2.md", t.replace("unverified", "confirmed")))
        self.assertFalse(check_repo.candidate("K.1--K.2.md", t.replace("unverified", "confirmed").replace("None yet.", "Same tablet: ...")))
        self.assertTrue(check_repo.candidate("K.1--K.2.md", t.replace("## Against", "")))
        self.assertTrue(check_repo.candidate("K.1--K.2.md", t.replace("## For", "## For\n\nThis is a new join.")))


class Links(unittest.TestCase):
    def test_log_entries(self):
        t = "# x\n" + "".join(f"- **{x}:** y\n" for x in check_repo.LOG)
        self.assertFalse(check_repo.problems("log/2026-12-31-a-test.md", t.encode()))
        self.assertTrue(check_repo.problems("log/a-test.md", t.encode()))
        self.assertTrue(check_repo.problems("log/2026-12-31-a-test.md", t.replace("**Verdict:** y", "**Verdict:**").encode()))

    def test_links(self):
        f = ROOT / "README.md"
        self.assertFalse(check_links.check(f, "[a](LICENSE) [b](HYPOTHESES.md#t7)")[0])
        self.assertEqual(len(check_links.check(f, "[a](nothing.md) [b](HYPOTHESES.md#nothing)")[0]), 2)


if __name__ == "__main__":
    unittest.main()
