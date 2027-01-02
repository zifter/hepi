"""The repository checks catch what they should."""

import hashlib, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_links, check_repo, progress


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
        img = b"<im" + b'g src="%s">'
        self.assertFalse(check_repo.problems("a.md", img % b"docs/cuneiform/a.webp"))
        self.assertTrue(check_repo.problems("a.md", img % b"docs/depth-networks/a.webp"))
        self.assertTrue(check_repo.problems("a.md", img % b"https://example.org/docs/cuneiform/a.webp"))

    def test_progress_is_up_to_date(self):
        for path, new in progress.built().items():
            self.assertEqual(path.read_text(encoding="utf-8"), new, f"{path.name}: run python tools/progress.py")

    def test_only_listed_pictures(self):
        photo, name = b"RIFF\x00\xff a photo", "docs/depth-networks/a.webp"
        line = {k: "x" for k in check_repo.MEDIA_FIELDS} | dict(sha256=hashlib.sha256(photo).hexdigest(), licence_url="https://a", source="https://b")
        ok = lambda path, data, line=line: not check_repo.problems(path, data, {name: line})
        self.assertTrue(ok(name, photo))
        self.assertFalse(ok("docs/depth-networks/b.webp", photo))  # the same photo, not in the list
        self.assertFalse(ok(name, photo + b"!"))  # another photo under a listed name
        self.assertFalse(check_repo.problems(name, photo, {}) == [])
        for k in check_repo.MEDIA_FIELDS:
            self.assertFalse(ok(name, photo, line | {k: ""}), k)
        big = b"\xff" * (check_repo.MEDIA_MAX + 1)
        self.assertFalse(ok(name, big, line | dict(sha256=hashlib.sha256(big).hexdigest())))
        self.assertTrue(check_repo.problems("photos/a.jpg", photo, {"photos/a.jpg": line}))  # the list opens one folder and two file types only
        page = lambda src: check_repo.problems("docs/x.html", b'<im' + b'g alt="" src="' + src + b'">', {name: line})
        self.assertFalse(page(b"depth-networks/a.webp"))
        self.assertTrue(page(b"depth-networks/b.webp"))
        self.assertTrue(page(b"https://example.org/depth-networks/a.webp"))
        good = b'src="depth-networks/a.webp"'
        whole = lambda inside: check_repo.problems("docs/x.html", b"<im" + b"g " + inside + b">", {name: line})
        self.assertFalse(whole(good))
        self.assertTrue(whole(b"data-" + good + b' src="https://example.org/b.jpg"'))  # a listed name in another attribute
        self.assertTrue(whole(good + b' srcset="https://example.org/b.jpg"'))  # another picture beside the listed one
        self.assertTrue(whole(b'src="https://example.org/b.jpg" ' + good))

    def test_listed_picture_in_a_drawing(self):
        listed = {"docs/cuneiform/a.webp": {}}
        page = lambda inside: check_repo.problems("docs/x.html", b"<svg><im" + b"age " + inside + b"/></svg>", listed)
        self.assertFalse(page(b'href="cuneiform/a.webp" width="5"'))
        for inside in (b'href="cuneiform/b.webp"', b'href="https://example.org/a.webp"', b'xlink:href="cuneiform/a.webp"', b'href="cuneiform/a.webp" xlink:href="b.webp"', b""):
            self.assertTrue(page(inside), inside)

    def test_listed_picture_in_markdown(self):
        listed = {"docs/candidates/a.webp": {}}
        md = lambda src: check_repo.problems("notes/x.md", b"!" + b"[x](" + src + b")", listed)
        self.assertFalse(md(b"../docs/candidates/a.webp"))
        for src in (b"../docs/candidates/b.webp", b"docs/candidates/a.webp", b"https://example.org/docs/candidates/a.webp"):
            self.assertTrue(md(src), src)

    def test_the_list_itself(self):
        files = check_repo.media()
        self.assertTrue(files)
        for f, line in files.items():
            self.assertEqual(check_repo.problems(f, (ROOT / f).read_bytes()), [], f)
            self.assertFalse("cdli" in line["source"] and "photo" in line["what"] and "without the photo" not in line["what"], f)  # no photos from CDLI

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
