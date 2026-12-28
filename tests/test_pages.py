"""The page of a hypothesis: complete, its numbers come from the card, and it stands without a script."""

import copy, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import build_site, page, scenes
import cards as C

CARDS = C.load()


def wrong(change):
    c = copy.deepcopy(CARDS["R5"])
    change(c)
    return C.page_problems(c, C.entry("R5"))


class Bars(unittest.TestCase):
    def test_wrong_bar_is_refused(self):
        """A bar with a changed count, or a changed total, does not pass."""
        for field, bad in (("count", 70), ("count", -1), ("total", 97)):
            c = copy.deepcopy(CARDS["R7"])
            plot = c["page"]["comparison"]
            (plot["bars"][0] if field == "count" else plot)[field] = bad
            self.assertTrue(any("comparison" in x for x in C.page_problems(c, C.entry("R7"))), (field, bad))


class Planned(unittest.TestCase):
    def test_no_verdict_before_the_count(self):
        """A planned test shows that it is planned, claims no number and links to what was seen before."""
        for i, c in CARDS.items():
            if c["status"] == "planned":
                h = (ROOT / f"docs/h/{i}.html").read_text(encoding="utf8")
                self.assertIn("v-planned", h)
                self.assertNotIn("v-not", h.split("<main>")[1])
                self.assertTrue(all(m["value"] is None for m in c["metrics"].values()), i)
        self.assertIn("../depth-networks.html", (ROOT / "docs/h/S6.html").read_text(encoding="utf8"))


class Texts(unittest.TestCase):
    def test_a_good_page(self):
        self.assertEqual(wrong(lambda c: None), [])

    def test_missing(self):
        self.assertTrue(wrong(lambda c: c.pop("page")))
        self.assertTrue(wrong(lambda c: c["page"].pop("sizes")))
        self.assertTrue(wrong(lambda c: c["page"]["sizes"]["test"].update(source="")))
        self.assertTrue(wrong(lambda c: c["page"]["claim"].update(ru="")))
        self.assertTrue(wrong(lambda c: c.update(stage="x")))

    def test_numbers(self):
        self.assertTrue(wrong(lambda c: c["page"]["meaning"].update(en="It found 77.7 more.", ru="Нашлось на 77,7 больше.")))  # from nowhere
        self.assertTrue(wrong(lambda c: c["page"]["meaning"].update(en="Of 257 pieces.", ru="Из 275 кусков.")))  # the languages differ
        self.assertEqual(C.figures("15 635 и 0,4", "ru"), ["15635", "0.4"])
        self.assertTrue(C.same("0.4", 0.0039))
        self.assertFalse(C.same("0.5", 0.0039))

    def test_a_circle_in_the_diagram(self):
        self.assertTrue(wrong(lambda c: c["page"]["flow"]["edges"].append(c["page"]["flow"]["edges"][0][::-1])))


class Pages(unittest.TestCase):
    def test_every_hypothesis_has_its_drawing(self):
        self.assertEqual(set(scenes.SCENES), set(CARDS))

    def test_one_example_above_the_folds(self):
        for i, card in CARDS.items():
            main = page.html(i, card, list(CARDS), None, None).split("<main>")[1]
            overview, compare, *_ = main.split("<details>")
            self.assertEqual(overview.count('aria-labelledby="scene-'), 1, i)
            self.assertEqual(compare.count('aria-labelledby="scene-'), 1, i)
            for key in ("true", "false"):
                self.assertEqual(main.count(f'id="scene-{key}"'), 1, i)
            self.assertLessEqual(main.count('<dl class="glossary">'), 1, i)
            if i in ("K1", "T14", "G1", "T7"):
                self.assertIn('<dl class="glossary">', overview)
            if '<figure class="comparison">' in overview:
                self.assertLess(overview.index('<figure class="comparison">'), overview.index('<figure class="idea'), i)

    def test_program_names_on_the_chart_and_links_in_the_details(self):
        c = CARDS["T14"]
        html = page.html("T14", c, list(CARDS), None, None)
        for code in ("K6", "T13"):
            self.assertNotIn(code, page.comparison(c))
            self.assertNotIn(code, page.chart(c, c["page"]))
            self.assertIn(f'href="{code}.html">{code}</a>', html.split("<details>", 1)[1])

    def test_catalogue_answers(self):
        for i, (en, ru) in build_site.ANSWERS.items():
            c = CARDS[i]
            self.assertEqual(set(C.figures(en)), set(C.figures(ru, "ru")), i)
            source = [C.entry(i)] + [text["en"] for _, text in C.page_texts(c["page"])]
            figures = {float(n) for text in source for n in C.figures(text)}
            for n in C.figures(en):
                self.assertTrue(any(C.same(n, value) for value in figures), (i, n))
            for answer in (en, ru):
                self.assertEqual(len(re.findall(r"[.!?](?:\s|$)", answer)), 1, i)
            plan = c | {"status": "planned", "page": c["page"] | {"answer": C.PLANNED}}
            self.assertEqual(build_site.one(i, plan, [])["answer"], build_site.two(C.PLANNED))

    def test_without_a_script(self):
        order = list(CARDS)
        for i, c in CARDS.items():
            t = page.html(i, c, order, build_site.picture(i, c), None).replace("\u00a0", " ")
            for l in ("en", "ru"):
                for k in ("answer", "claim", "doubt"):
                    self.assertIn(page.escape(c["page"][k][l], quote=False).replace("\u00a0", " "), t, i)
            self.assertNotRegex(t, r">\s*(not recorded|not measured|не записано|не измерено)\.?\s*<", i)  # no empty rows; a sentence may say it
            for x in c["made_with"]["data"] or []:
                if re.fullmatch(r"[0-9a-f]{32}", x.get("md5") or ""):
                    self.assertNotIn(x["md5"], t, i)
        self.assertNotIn('rel="prev"', page.html(order[0], CARDS[order[0]], order, None, None))
