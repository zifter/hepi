"""The decision table of I2, on its saved table and on made-up counts at the edges."""

import csv, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src")]
import sure_names as S

GOOD = {"first": (200, 318), "sure": (58, 441), "sure_right": (53, 58), "false_removed": (6, 441), "false_letters": (2, 400), "false_shuffled": (0, 441)}


class Outcomes(unittest.TestCase):
    def say(self, low=0.05, **change):
        return S.outcome(GOOD | change, low)

    def test_saved_table(self):
        with open(S.TABLE, encoding="utf8", newline="") as f:
            n = S.count(list(csv.DictReader(f)))
        self.assertEqual((n["first"], n["sure"], n["sure_right"]), ((147, 318), (58, 441), (53, 58)))
        self.assertEqual(S.outcome(n, 0.065), "only the list of sure names is fit")

    def test_every_outcome(self):
        self.assertEqual(self.say(), "fit for use")
        self.assertEqual(self.say(low=-0.01), "only the list of sure names is fit")
        self.assertEqual(self.say(first=(147, 318), sure_right=(52, 58)), "not proven")  # one answer fewer
        self.assertEqual(self.say(first=(141, 318), sure=(8, 441), sure_right=(8, 8)), "does not work")
        self.assertEqual(self.say(false_removed=(10, 441)), "the count is void")
        self.assertEqual(self.say(false_removed=(9, 441)), "fit for use")

    def test_limits_of_the_first_condition(self):
        self.assertGreater(S.limits(177, 318)[0], 0.5)
        self.assertLess(S.limits(176, 318)[0], 0.5)
        self.assertLess(S.limits(141, 318)[1], 0.5)
        self.assertGreater(S.limits(142, 318)[1], 0.5)


if __name__ == "__main__":
    unittest.main()
