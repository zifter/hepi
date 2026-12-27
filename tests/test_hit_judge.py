"""The task and the counting of T14 on made-up texts. No model is asked."""

import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
CARD = SRC.parent / "hypotheses/T14/card.json"

# In a process of its own: importing hit_read.py moves the work folder of the whole program.
CHECK = r'''
import json, sys, types
import hit_judge as J, hit_judge_table as T

out = {"prompt": J.prompt_sha()}
rows = [("s0", "a-na …", 1), ("s0", "…", 0), ("s0", "", 1), ("s1", "DINGIR", 0), ("s1", "", 2)]
out["render"] = J.render(rows)

texts = {f"p{k}": f"1. x{k}-y{k} …\n———\n2. … z{k}" for k in range(4)}
z = dict(arm="main", q="p0", order=["p1", "p2", "p3"], seed=None)
out["plain"] = J.prompt(z, texts).split("=== QUERY")[1]
out["mixed"] = J.prompt(z | {"seed": "s"}, texts).split("=== QUERY")[1]

say = lambda c: json.dumps({"reason": "r", "candidates": c, "p_none": 0.1})
good = dict(result="Here: " + say([{"id": "C2", "p": 0.6}, {"id": "C2", "p": 0.1}, {"id": "C9", "p": 0.1}, {"id": "C1", "p": 0.2}]), said=[J.MODEL], tools=[])
out["parsed"] = J.judged(z, good)["items"]
out["bad"] = [J.judged(z, good | x).get("bad") for x in ({"said": ["other"]}, {"said": []}, {"fallback": ["other"]}, {"tools": ["Read"]}, {"is_error": True}, {"result": "no"})]

k = dict(names=["KBo 999.1"], joins=["KUB 999.2"])
ask = lambda **a: T.remembered(dict(answer=dict(dict(number="", cth="", joins=[]), **a)), k)
out["remembered"] = [ask(number="KBo 999.1"), ask(joins=["kub 999.2"]), ask(joins="KUB 999.2"), T.remembered({"bad": "x"}, k), ask(number="KBo 999.11"), ask()]
out["named"] = [T.named(x) for x in ("the Telipinu myth", "a treaty of Muršili", "see KUB 999.1", "both list offerings of bread", None)]

line = lambda on, lab, lost=False: dict(on=on, lab=lab, side="Vs.", twice=False, toks=[["a", None, 2 if lost else 0, 1, ""]])
out["cut"] = [
    T.cut_line([line([1], "{€1} Vs. 5′"), line([2], "{€2} Vs. 5′")], 1, 2),
    T.cut_line([line([1], "{€1} Vs. 5′"), line([2], "{€2} Vs. 6′")], 1, 2),
    T.cut_line([line([1], "{€1} Vs. 5′"), line([2], "{€2} Vs. 5′", True)], 1, 2),
    T.cut_line([line([k], "{€%d} Vs. %d′" % (k, n)) for k, n in ((1, 5), (2, 1), (1, 6), (2, 2))], 1, 2),
    T.cut_line([line([1, 2], "{€1+2} 7′/5′"), line([1], "{€1} 8′"), line([2], "{€2} 6′")], 1, 2),
]

# asking, with a stand-in for the model
J.OUT.mkdir(parents=True)
item = lambda i, phase, arm: dict(id=i, phase=phase, arm=arm, q="p0", order=["p1", "p2", "p3"], seed="s" if arm == "mix" else None)
J.write(dict(items=[item(f"m{k}", "dev", "main") for k in range(4)] + [item("x0", "dev", "mix")], text=texts), J.OUT / "items-dev.json")
J.write(dict(items=[item("t0", "test", "main")], text=texts), J.OUT / "items-test.json")
key = dict(q="p0", answers=["p2"], b=["p1", "p2", "p3"])
J.write({f"m{k}": key | {"tablet": f"T{k}"} for k in range(4)} | {"x0": key | {"tablet": "T0"}}, J.OUT / "key-dev.json")
rank = lambda *b: J.write({"p0": dict(zip(("p1", "p2", "p3"), b))}, J.OUT / "v8-dev.json")
rank(0, 1, 0)  # K6 is right too: no gain
J.subprocess = types.SimpleNamespace(run=lambda *a, **k: types.SimpleNamespace(stdout="0"))
calls = []


def run(phase, reply):
    """(stopped with a message?, number of calls, saved answers)"""
    calls.clear()
    J.call = lambda p: calls.append(p) or dict(reply)
    try:
        J.ask(phase)
        end = False
    except SystemExit as e:
        end = str(e)
    return end, len(calls), {p.stem: J.read(p).get("bad") for p in J.RAW.glob("*.json")} if J.RAW.is_dir() else {}


out["limit"] = run("dev", dict(is_error=True, result="session limit"))
out["early"] = run("test", good)
out["refused"] = run("dev", dict(is_error=True, result="against our Usage Policy"))
for p in J.RAW.glob("*.json"):
    p.unlink()
out["again"] = run("dev", good)
out["stop"] = run("test", good)
rank(1, 0, 0)
J.write({f"m{k}": key | {"tablet": f"T{k}"} for k in range(4)} | {"x0": key | {"tablet": "T0", "answers": ["p3"]}}, J.OUT / "key-dev.json")
out["go"] = run("test", good)
print(json.dumps(out))
'''


class Judge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, "-c", CHECK], cwd=SRC, env=os.environ | {"JOINS_WORK": d, "JOINS_DATA": d, "PYTHONPATH": str(SRC), "PYTHONUTF8": "1"}, capture_output=True, text=True)
        if r.returncode:
            raise AssertionError(r.stderr)
        cls.o = json.loads(r.stdout.splitlines()[-1])

    def test_the_task_is_the_one_that_was_asked(self):
        for m in json.loads(CARD.read_text(encoding="utf8"))["made_with"]["llm"]:
            self.assertEqual(self.o["prompt"], m["prompt_sha256"])

    def test_lost_lines_leave_no_trace(self):
        self.assertEqual(self.o["render"], "1. a-na …\n———\n(new side or column)\n1. DINGIR")

    def test_mixed_signs_keep_the_layout(self):
        a, b = self.o["plain"], self.o["mixed"]
        self.assertNotEqual(a, b)
        self.assertEqual(a.split("=== C1")[0], b.split("=== C1")[0])  # the query stays
        signs = lambda t: sorted(t.replace("-", " ").split())
        self.assertEqual(signs(a), signs(b))
        self.assertEqual([len(l.split()) for l in a.split("\n")], [len(l.split()) for l in b.split("\n")])

    def test_answers(self):
        self.assertEqual(self.o["parsed"], [["p2", 0.6], ["p1", 0.2]])  # a candidate counts once, an unknown one not at all
        self.assertEqual(self.o["bad"], ["another model"] * 3 + ["tools within reach"] + ["refusal or unreadable"] * 2)

    def test_a_failed_call_is_not_saved_and_stops_the_queue(self):
        end, calls, saved = self.o["limit"]
        self.assertIn("session limit", end)
        self.assertEqual(saved, {})
        self.assertLess(calls, 5 * 3)
        end, calls, saved = self.o["refused"]  # a refusal is an answer, asked once
        self.assertEqual((end, calls, set(saved.values()), len(saved)), (False, 5, {"refusal or unreadable"}, 5))
        self.assertEqual(self.o["again"][:2], [False, 5])

    def test_the_test_part_waits_for_the_first_stage(self):
        self.assertIn("not asked yet", self.o["early"][0])
        self.assertIn("says stop", self.o["stop"][0])
        self.assertEqual([self.o[k][1] for k in ("early", "stop", "go")], [0, 0, 1])
        self.assertIn("t0", self.o["go"][2])

    def test_memory_names_and_cut_lines(self):
        self.assertEqual(self.o["remembered"], [True, True, True, True, False, False])
        self.assertEqual(self.o["named"], [True, True, True, False, False])
        self.assertEqual(self.o["cut"], [True, False, False, True, True])


if __name__ == "__main__":
    unittest.main()
