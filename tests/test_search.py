"""Runs the whole search on made-up tablets: no download, no real museum numbers, about a minute."""

import json, os, random, subprocess, sys, tempfile, unittest
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))


def record(number, lines, note=""):
    """One made-up fragment. lines: lists of (sign number, is it restored)."""
    atf, signs = ["@obverse"], []
    for k, l in enumerate(lines, 1):
        body = " ".join(f"[s{s}]" if lost else f"s{s}" for s, lost in l)
        atf.append(f"{k}'. [...] {body} [...]")
        signs.append(" ".join(f"ABZ{s}" for s, _ in l))
    empty = {"text": ""}
    return {
        "_id": f"K.{number}",
        "atf": "\n".join(atf),
        "signs": "\n".join(signs),
        "notes": {"text": note},
        "introduction": empty,
        "description": "",
        "publication": "",
        "genres": [{"category": ["CANONICAL"]}],
        "width": {"value": 5.0},
        "length": {"value": 4.0},
        "thickness": {},
        "script": {"period": "Neo-Assyrian"},
        "museumNumber": {"prefix": "K", "number": str(number), "suffix": ""},
        "accession": "",
        "externalNumbers": {},
        "collection": "Kuyunjik",
    }


def world(seed=5, compositions=40):
    """Each composition exists as two tablets. One tablet is broken into three pieces, two of which a scholar joined; the other one is a copy in two pieces."""
    rg = random.Random(seed)
    out = []
    n = 900001
    for _ in range(compositions):
        text = [[rg.randint(1, 250) for _ in range(12)] for _ in range(24)]
        full = [[(s, False) for s in l] for l in text]
        left = [l[:6] for l in full[:12]]
        right = [l[4:6] and [(l[5][0], True)] + l[6:] for l in full[:12]]
        low = full[12:]
        out += [
            record(n, left, f"+ K.{n + 1}"),
            record(n + 1, right),
            record(n + 2, low),
            record(n + 3, full[:14]),
            record(n + 4, full[10:]),
        ]
        n += 5
    return out


class Pipeline(unittest.TestCase):
    def test_all_steps(self):
        with tempfile.TemporaryDirectory() as d:
            data, work = Path(d, "data"), Path(d, "work")
            data.mkdir()
            (data / "fragments.json").write_text(json.dumps(world()))
            (data / "roles.json").write_text(json.dumps({f["_id"]: "dev" for f in world()}))
            env = os.environ | {"JOINS_DATA": str(data), "JOINS_WORK": str(work), "OMP_NUM_THREADS": "1", "JOINS_JOBS": "1"}
            for step in (
                "prepare.py",
                "parse.py",
                "labels.py",
                "edges.py 1 0",
                "blocks.py 1",
                "feats.py dev",
                "final.py half",
                "final.py train",
            ):
                r = subprocess.run([sys.executable, *step.split()], cwd=SRC, env=env, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, f"{step}\n{r.stdout}\n{r.stderr}")
            pairs = json.loads((work / "labels.json").read_text())
            joins = {(p["a"], p["b"]) for p in pairs if p["kind"] == "join"}
            copies = {(p["a"], p["b"]) for p in pairs if p["kind"] == "copy"}
            self.assertEqual(len(joins), 40)
            self.assertIn(("K.900001", "K.900002"), joins)
            self.assertGreater(len(copies), 40)
            self.assertFalse(joins & copies)
            half = json.loads((work / "results/half.json").read_text())
            self.assertGreater(half["queries"], 20)
            self.assertGreater(half["strict"]["top-10"][0], 0.5)


class Parts(unittest.TestCase):
    def test_restored_signs(self):
        import parse

        toks, _, _ = parse.read_line("s1 [s2] s3# <s4>", False)
        self.assertEqual([t[2] for t in toks], [0, 2, 1, 3])

    def test_bar_between_languages(self):
        import parse

        flags = lambda line: [t[2] for t in parse.read_line(line, False)[0]]
        # a lone bar divides two languages: what is restored after it stays restored
        self.assertEqual(flags("s1 | [s2 s3] s4"), flags("s1 [s2 s3] s4"))
        self.assertEqual(flags("s1 | [s2 s3] s4"), [0, 2, 2, 0])
        # inside a word the bars mark one compound sign
        self.assertEqual(len(flags("s1 |KA×GAR| s2")), 3)

    def test_comments_are_removed(self):
        import common

        self.assertEqual(common.clean_atf("1. a\n#note: joins K.1\n// parallel\n$ ruling"), "1. a")

    def test_remarks(self):
        import claims

        low = {"k.1": "K.1", "k.2": "K.2", "k.3": "K.3"}
        get = lambda s: [(c["kind"], c["type"], c["doubt"], c["neg"]) for c in claims.parse_line(s, "K.1", low, "notes") if c["b"] == "K.2"]
        self.assertEqual(get("+ K.2"), [("join", "contact", False, False)])
        self.assertEqual(get("(+) K.2"), [("join", "gap", False, False)])
        self.assertTrue(get("+ K.2?")[0][2])
        self.assertTrue(get("does not join K.2")[0][3] or not get("does not join K.2"))
        self.assertEqual(get("dupl K.2")[0][0], "copy")

    def test_halves_are_frozen(self):
        import common

        lines = (SRC.parent / "splits/heldout-sha256.txt").read_text().split()
        self.assertEqual(len(lines), 12735)
        self.assertEqual(lines, sorted(set(lines)))
        tuning = (SRC.parent / "splits/tuning-sha256.txt").read_text().split()
        self.assertEqual((len(tuning), set(tuning) & set(lines)), (11647, set()))
        self.assertEqual(common.halves(["K.11414", "K.11317"]), {"K.11414": "dev", "K.11317": "test"})
        with self.assertRaises(ValueError):  # a piece that is in neither list belongs to no half
            common.halves(["K.900001"])


if __name__ == "__main__":
    unittest.main()
