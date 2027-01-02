"""Cards: the verdict follows from the rule, changes are noticed, and the measures count correctly."""

import copy, hashlib, json, subprocess, sys, tempfile, unittest, unittest.mock
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import build_site, verify
import cards as C


def card(i="T7"):
    return copy.deepcopy(C.load()[i])


class Rules(unittest.TestCase):
    def test_verdict(self):
        c = card()
        got = lambda **k: C.verdict(c, C.numbers(c) | k)
        self.assertEqual(got(), "holds")
        self.assertEqual(got(gain=[0.02, -0.01, 0.04]), "fails")
        self.assertEqual(got(gain=[0.05, -0.02, 0.12]), "not proven")
        self.assertEqual(got(gain_clean=[0.01, -0.02, 0.04]), "not proven")  # a control does not hold
        self.assertEqual(got(gain_clean=[None] * 3), "not proven")  # never measured

    def test_a_written_verdict_must_follow(self):
        c = card()
        c.update(id="T99", verdict="fails")
        self.assertTrue(any("the rule gives 'holds'" in x for x in C.problems("T99", c)))
        c["verdict_differs"] = {"en": "x", "ru": "x"}
        self.assertTrue(C.problems("T99", c))  # only the first 44 may explain a difference

    def test_rules_are_data(self):
        for bad in ({"metric": "gain", "bound": "ci_low", "op": ">", "value": "__import__('os')"}, {"metric": "gain", "bound": "x", "op": ">", "value": 0}):
            c = card()
            c["rule"]["success"] = [bad]
            self.assertTrue(C.problems("T7", c))
        c = card()
        c["full"]["steps"] = ["src/final.py; rm x"]
        self.assertTrue(C.problems("T7", c))

    def test_numbers_are_in_the_log(self):
        text = C.entry("T7")
        c = card()
        self.assertEqual(C.problems("T7", c, text=text), [])
        c["metrics"]["gain"]["value"] = 0.15
        self.assertTrue(any("is not in README.md" in x for x in C.problems("T7", c, text=text)))

    def test_intervals_in_prose(self):
        c = dict(metrics=dict(a=dict(value=0.135, low=0.088, high=0.184), b=dict(value=-0.014, low=-0.067, high=0.041)))
        self.assertEqual(C.wrong_intervals(c, "+0.135 [0.088; 0.184], 13.5% [8.8; 18.4], −0.014 [−0.067; 0.041], 0.14 [0.09; 0.18]"), [])
        self.assertEqual(C.wrong_intervals(c, "another number: 0.222 [0.1; 0.3]"), [])
        self.assertEqual(len(C.wrong_intervals(c, "+0.135 [0.086; 0.187]")), 1)

    def test_all_cards(self):
        self.assertEqual(C.all_problems(), [])
        self.assertEqual(build_site.old(build_site.pages()), [])

    def test_a_second_rule_does_not_replace_the_first(self):
        c = card("T13")
        self.assertEqual((C.verdict(c), C.problems("T13", c)), ("not proven", []))
        c["second_rule"]["verdict"] = "fails"
        self.assertTrue(any("second rule gives 'holds'" in x for x in C.problems("T13", c)))

    def test_level(self):
        c = card()
        self.assertEqual(C.level(c, [])[0], "exploratory")
        c["prereg"] = {"rule_sha256": C.rule_hash(c)}
        c["plan"]["variants"] = 1
        self.assertEqual(C.level(c, [])[0], "preregistered")
        again = dict(result="match", by="someone", same_code=True, new_data=False)
        self.assertEqual(C.level(c, [again])[0], "preregistered")
        self.assertEqual(C.level(c, [again | {"same_code": False}])[0], "independently repeated")
        c["plan"]["variants"] = 9
        self.assertEqual(C.level(c, [])[0], "exploratory")
        c["plan"]["variants"] = 1
        c["rule"]["success"][0]["value"] = -0.1
        self.assertEqual(C.level(c, [])[0], "exploratory")

    def test_last_check_comes_last(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "X1" / "checks"
            f.mkdir(parents=True)
            for n, name in enumerate(("2026-12-24-b", "2026-12-25-a", "2026-12-25-a-2", "2026-12-25-a-10")):
                (f / f"{name}.json").write_text(json.dumps({"date": name[:10], "n": n}))
            self.assertEqual([c["n"] for c in C.checks("X1", Path(d))], [0, 1, 2, 3])

    def test_stale(self):
        c = card()
        data, code = C.files(c, "T7")
        done = dict(date="2026-01-01", result="match", data_sha256=C.digest(data), code_sha256=C.digest(code), rule_sha256=C.rule_hash(c))
        why = lambda d, day: [r[0] for r in C.stale(c, "T7", d, date.fromisoformat(day))]
        self.assertEqual(why([done], "2026-02-01"), [])
        self.assertEqual(why([done], "2026-12-01"), ["old"])
        self.assertEqual(why([done | {"code_sha256": "x", "result": "mismatch"}], "2026-02-01"), ["changed", "mismatch"])
        self.assertEqual(why([], "2026-02-01"), ["never"])

    def test_only_the_parser_changed(self):
        """The mark stays; the explanation stands beside it only if nothing else changed."""
        c = card()
        data, code = C.files(c, "T7")
        done = dict(date="2026-01-01", result="match", data_sha256=C.digest(data), code_sha256="before", rule_sha256=C.rule_hash(c))
        for i, words in (("T7", "numbers are the same."), ("K2", "was measured separately.")):  # K2: the shift is known
            now = done | {"data_sha256": C.digest(C.files(c, i)[0])}
            with unittest.mock.patch.object(C, "PARSER_FIX", {i: ("before", C.digest(code))}):
                notes = lambda last: [(r, "was corrected" in n["en"], "Исправлен разбор" in n["ru"]) for r, n, _ in C.stale(c, i, [last]) if r == "changed"]
                self.assertEqual(notes(now), [("changed", True, True)])
                self.assertTrue(C.parser_only(c, i, now)["en"].endswith(words))
                self.assertEqual(notes(now | {"rule_sha256": "x"}), [("changed", False, False)] * 2)
                self.assertEqual(notes(now | {"data_sha256": "x"}), [("changed", False, False)] * 2)
                self.assertEqual(notes(now | {"code_sha256": "earlier"}), [("changed", False, False)])
            with unittest.mock.patch.object(C, "PARSER_FIX", {i: ("before", "code right after the correction")}):  # the code changed once more
                self.assertEqual(notes(now), [("changed", False, False)])


class Planned(unittest.TestCase):
    """What has been counted cannot hide behind the word "planned"."""

    def wrong(self, change=None, table="group,marigold\n", check=False):
        c = card("S6")  # as it was before its count
        c.update(status="planned", verdict="not proven", result=dict(C.PLANNED), conclusion=dict(C.PLANNED))
        c.pop("reviewers", None)  # they saw the real code, here it is empty files
        for m in c["metrics"].values():
            m.update(value=None, low=None, high=None)
        for k in ("answer", "result"):
            c["page"][k] = dict(C.PLANNED)
        if change:
            change(c)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for f in c["code"]:
                (root / f).parent.mkdir(parents=True, exist_ok=True)
                (root / f).write_text("")
            (root / "hypotheses/S6/checks").mkdir(parents=True)
            (root / "hypotheses/S6/data.csv").write_text(table)
            if check:
                (root / "hypotheses/S6/checks/2026-12-26-x.json").write_text(json.dumps(dict(date="2026-12-26", result="match")))
            return C.problems("S6", c, root)

    def test_nothing_counted(self):
        self.assertEqual(self.wrong(), [])

    def test_rows_in_the_table(self):
        self.assertTrue(any("rows" in x for x in self.wrong(table="group,marigold\n1,0.5\n")))

    def test_a_recorded_check(self):
        self.assertTrue(any("recorded checks" in x for x in self.wrong(check=True)))

    def test_no_verdict_in_the_entry_and_the_summary(self):
        c = card("T7") | {"status": "planned"}
        self.assertEqual(C.entry_problems("T7", c, "# T7. A question?\n\nNot counted yet.\n"), [])
        self.assertTrue(C.entry_problems("T7", c, "# T7. A question?\n\n- **Verdict: holds.**\n"))
        row = build_site.summary({"T7": c}).split("<!-- T7 -->")[1]
        self.assertIn("<td>planned</td>", row)
        self.assertNotIn("<td>holds</td>", row)

    def test_numbers_in_words(self):
        for k in ("result", "conclusion"):
            self.assertTrue(any("nothing else" in x for x in self.wrong(lambda c: c[k].update(en="0.99 against 0.10"))), k)
        for k in ("answer", "result"):
            for l, t in (("en", "It holds: 0.99 against 0.10"), ("ru", "Лучше на 8 из 8")):
                self.assertTrue(any("may not give numbers" in x for x in self.wrong(lambda c: c["page"][k].update({l: t}))), (k, l))
        self.assertTrue(self.wrong(lambda c: c["metrics"]["gain"].update(value=0.1)))


class Entries(unittest.TestCase):
    """hypotheses/<ID>/README.md beside the card."""

    def test_the_verdict_is_the_one_of_the_card(self):
        c, text = card(), C.entry("T7")
        self.assertEqual(C.entry_problems("T7", c, text), [])
        self.assertTrue(any("says 'fails'" in x for x in C.entry_problems("T7", c, text.replace("Verdict: holds", "Verdict: fails"))))
        self.assertTrue(any("write '**Verdict: holds" in x for x in C.entry_problems("T7", c, text.replace("Verdict: holds", "Good"))))
        for i in C.SAID_OTHERWISE:  # the older entries with other words are read too
            self.assertEqual(C.entry_problems(i, card(i), C.entry(i)), [])
            self.assertTrue(C.entry_problems(i, card(i) | {"verdict": "fails"}, C.entry(i)))

    def test_missing_or_of_another_question(self):
        self.assertTrue(C.entry_problems("T7", card(), None))
        self.assertTrue(C.entry_problems("T7", card(), C.entry("T6")))


class Built(unittest.TestCase):
    """Two pull requests must not have to change the same line of a built file."""

    def test_no_totals(self):
        cards = C.load()
        less = {i: c for i, c in cards.items() if i != "T5"}
        a, b = (build_site.summary(x).split("\n") for x in (cards, less))
        k = a.index("<!-- T5 -->")
        self.assertEqual(a[:k] + a[k + 9 :], b)  # one entry is nine lines, and nothing else changes

    def test_every_question_of_a_track_is_on_its_page(self):
        made = build_site.track_pages()
        self.assertEqual({p.stem for p in made}, {"identify", "joins", "restore"})
        for p, text in made.items():
            self.assertEqual(text.count("\n| ") - 2, len(list(p.with_suffix("").glob("*.md"))) - 1)


class LogTables(unittest.TestCase):
    def test_a_row_speaks_of_its_own_entry(self):
        text = "Both.\n| T7 | gain | 1 |\n| T13 | gain | 2 |"
        self.assertEqual(C.own_rows("T7", text), "Both.\n| T7 | gain | 1 |")
        c = card("T7")
        m = next(x for x in c["metrics"].values() if x.get("low") is not None)
        row = f"| T7 | gain | {m['value']:.3f} [0.900; 0.990] |"
        self.assertTrue(C.wrong_intervals(c, C.own_rows("T7", row), earlier=True))
        self.assertFalse(C.wrong_intervals(c, C.own_rows("T7", row.replace("T7", "T6")), earlier=True))


class MadeWith(unittest.TestCase):
    now = {"claude-opus": "claude-opus-9"}

    def why(self, c, done=()):
        return [r[0] for r in C.model_reasons(c, list(done), self.now)]

    def test_an_old_model_asks_for_another_count(self):
        c = card("T1")
        for m in c["made_with"]["llm"]:
            m.update(model="claude-opus-9", effort="high", program_version="1.0")
        self.assertEqual(self.why(c), [])
        c["made_with"]["llm"][0]["model"] = "claude-opus-8"
        self.assertEqual(self.why(c), ["old model"])
        self.assertEqual(C.verdict(c), "holds")
        self.assertEqual(self.why(c, [dict(llm=dict(model="claude-opus-9", effort="high", program_version="2"))]), [])
        c["made_with"]["llm"][0]["effort"] = C.NOT_RECORDED
        self.assertEqual(self.why(c), ["old model", "no version"])
        self.assertEqual(self.why(card("T7")), [])

    def test_a_new_entry_records_everything(self):
        c = card("T1")
        self.assertEqual(C.made_with_problems("T1", c), [])
        self.assertTrue(any("effort must be recorded" in x for x in C.made_with_problems("T99", c)))
        c["made_with"]["llm"] = []
        self.assertTrue(any("names no language model" in x for x in C.made_with_problems("T1", c)))
        del c["made_with"]
        self.assertTrue(C.made_with_problems("T1", c))

    def test_another_model_is_a_new_test(self):
        c = card("T1")
        c["made_with"]["llm"][0]["effort"] = "high"
        same = dict(model="claude-opus-5-6", effort="high", program="Claude Code", program_version="1")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "mine.csv"
            head, *rest = (C.CARDS / "T1" / "data.csv").read_text().splitlines()
            f.write_text("\n".join([head, *rest[:20]]) + "\n")
            self.assertEqual(verify.check("T1", c, answers=f, llm=same)["result"], "mismatch")
            self.assertEqual(verify.check("T1", c, answers=f, llm=same | {"effort": "low"})["result"], "other model")
        done = dict(date="2026-12-31", by="x", result="other model", scope="answers", commit="", data_sha256="", code_sha256="", rule_sha256="", numbers={})
        self.assertTrue(C.check_problems("2026-12-31-x.json", done, c))
        self.assertEqual(C.check_problems("2026-12-31-x.json", done | {"llm": same}, c), [])


class Reviewers(unittest.TestCase):
    def reviewed(self):
        c = card()
        c["id"], now = "T7", C.saw("T7", c)
        one = lambda k: dict(by=f"zifter, {k} session", kind="model", model="claude-opus-5-6", effort="max", program_version="1", date=c["first_done"], decision="go", saw=now[k], findings=[])
        c["reviewers"] = {k: one(k) for k in C.REVIEWERS}
        c["reviewers"]["code"]["ran"] = "a case worked out by hand"
        c["reviewers"]["verifier"].update(numbers={"gain": c["metrics"]["gain"]["value"]}, verdict=c["verdict"])
        return c

    def says(self, c, words):
        self.assertTrue(any(words in x for x in C.reviewer_problems("T7", c)), C.reviewer_problems("T7", c))

    def test_all_three(self):
        self.assertEqual(C.reviewer_problems("T7", self.reviewed()), [])
        for k in C.REVIEWERS:
            c = self.reviewed()
            del c["reviewers"][k]
            self.says(c, f"the {k} is missing")

    def test_a_new_card_cannot_skip_them(self):
        c = card()
        c["id"] = "T99"
        self.assertTrue(any("critic is missing" in x for x in C.problems("T99", c)))
        self.assertEqual(len(C.NO_REVIEWERS), 49)
        self.assertEqual(C.reviewer_problems("T7", c | {"status": "planned"}), [])  # a draft may wait for its critic

    def test_nobody_reviews_twice_or_their_own_work(self):
        c = self.reviewed()
        c["reviewers"]["code"]["by"] = c["reviewers"]["critic"]["by"]
        self.says(c, "three different")
        c = self.reviewed()
        c["reviewers"]["verifier"]["by"] = c["author"]
        self.says(c, "three different")

    def test_a_change_voids_the_review(self):
        c = self.reviewed()
        c["rule"]["success"][0]["value"] = -0.1
        self.says(c, "the rule changed")
        c = self.reviewed()
        c["code"] = c["code"][:-1]
        self.says(c, "the code changed")
        c = self.reviewed()
        c["reviewers"]["verifier"]["saw"] = "0"
        self.says(c, "the table changed")

    def test_the_answers_count(self):
        c = self.reviewed()
        c["reviewers"]["critic"]["decision"] = "stop"
        self.says(c, "did not say go")
        c = self.reviewed()
        c["reviewers"]["critic"]["findings"] = [{"what": "two things differ", "answer": ""}]
        self.says(c, "findings must be")
        c = self.reviewed()
        c["reviewers"]["verifier"]["numbers"]["gain"] += 0.02
        self.says(c, "own number")
        c = self.reviewed()
        c["reviewers"]["critic"]["date"] = "2099-01-01"
        self.says(c, "the order is")


class Recorded(unittest.TestCase):
    def test_plan_before_result(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run = lambda *a: subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x", *a], cwd=d, check=True, capture_output=True, text=True).stdout.strip()
            run("init", "-q")
            f = root / "hypotheses" / "T99" / "card.json"
            f.parent.mkdir(parents=True)

            def commit(c):
                f.write_text(json.dumps(c))
                run("add", ".")
                run("commit", "-qm", "x")
                return run("rev-parse", "HEAD")

            done = card()
            plan = copy.deepcopy(done)
            for m in plan["metrics"].values():
                m.update(value=None, low=None, high=None)
            alone = commit(plan)
            plan["reviewers"] = {"critic": {"decision": "go"}}
            first = commit(plan)
            done["prereg"] = {"draft_pr": "https://github.com/zifter/hepi/pull/1", "plan_commit": first, "rule_sha256": C.rule_hash(done)}
            second = commit(done)
            old, C.ROOT = C.ROOT, root
            try:
                self.assertIs(C.prereg("T99", done)[0], True)
                moved = copy.deepcopy(done)
                moved["rule"]["success"][0]["value"] = -1
                self.assertIs(C.prereg("T99", moved)[0], False)
                done["prereg"]["plan_commit"] = alone  # no critic yet
                self.assertIn("critic", C.prereg("T99", done)[1])
                done["prereg"]["plan_commit"] = second  # it already had numbers
                self.assertIs(C.prereg("T99", done)[0], False)
                done["prereg"]["plan_commit"] = "0" * 40
                self.assertIsNone(C.prereg("T99", done)[0])
            finally:
                C.ROOT = old


class Counting(unittest.TestCase):
    @unittest.mock.patch.object(verify, "run_steps")
    def test_full_inputs(self, run_steps):
        """The files requested before a run are also the ones credited in its report."""
        cat, texts = "cdli/cdli_cat.csv", "cdli/cdliatf_unblocked.atf"
        for i, files in [("S7", [cat]), ("K2", ["fragments.json"]), ("I1", ["fragments.json", texts, cat])]:
            with self.subTest(i=i), tempfile.TemporaryDirectory() as d, unittest.mock.patch.multiple(verify, DATA=Path(d), WORK=Path(d)):
                c = card(i)
                c["needs"]["memory_gb"] = 0
                self.assertEqual(len(verify.missing(c)), len(files))
                expected = {}
                for name in files:
                    path = Path(d, name)
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(name.encode())
                    expected[name] = hashlib.md5(name.encode()).hexdigest()
                self.assertEqual(verify.missing(c), [])
                self.assertEqual(verify.check(i, c, full=True)["md5"], expected)

    def count(self, text, **spec):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.csv"
            p.write_text(text)
            return verify.count(spec, p)

    def test_measures(self):
        t = "group,kind,a,b\n1,join,1,20\n1,join,2,3\n2,copy,30,4\n3,copy,40,50\n"
        self.assertEqual(self.count(t, kind="top", column="a", top=10)[0], 0.5)
        self.assertEqual(self.count(t, kind="top_gain", column="a", over="b", top=10)[0], 0)
        self.assertEqual(self.count(t, kind="auc", column="a", positive="join", negative="copy")[0], 1)
        self.assertEqual(self.count(t, kind="auc", column="a", positive="join", negative="copy", higher=True)[0], 0)
        self.assertEqual(self.count(t, kind="mean", column="a", where={"kind": "copy"})[0], 35)
        self.assertAlmostEqual(self.count(t, kind="mean_drop", column="a", over="b")[0], 1 - 73 / 77)  # all rows
        self.assertAlmostEqual(self.count(t, kind="mean_drop", column="a", over="b", per="group")[0], 1 - 71.5 / 65.5)  # each group once
        self.assertEqual(self.count(t, kind="mean_drop", column="a", over="a"), [0, 0, 0])
        lo, hi = self.count(t, kind="above", column="a", limit=100, interval="exact")[1:]
        self.assertEqual(lo, 0)
        self.assertAlmostEqual(hi, 1 - 0.025 ** (1 / 4), 6)  # nothing seen in 4 does not mean nothing there

    def test_every_group_counts_once(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.csv"
            p.write_text("group,set,rank\n1,join,1\n1,join,1\n1,join,1\n2,join,99\n2,join,\n1,cut,99\n2,cut,99\n")
            s = dict(kind="top", column="rank", top=10, where={"set": "join"})
            self.assertAlmostEqual(verify.count(s, p)[0], 0.6)
            self.assertAlmostEqual(verify.count(s | {"per": "group"}, p)[0], 0.5)
            self.assertAlmostEqual(verify.count(s | {"per": "group", "against": {"set": "cut"}}, p)[0], 0.5)

    def test_every_table_gives_the_published_numbers(self):
        for i, c in C.load().items():
            r = verify.check(i, c)
            if (C.checks(i) or [{}])[-1].get("result") != "mismatch":
                self.assertNotEqual(r["result"], "mismatch", i)


if __name__ == "__main__":
    unittest.main()
