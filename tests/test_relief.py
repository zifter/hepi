"""relief.py: heights from the directions of the surface, on shapes that are known. Skipped without opencv, which only S6 needs, but never in CI."""

import os, subprocess, sys, unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
try:
    import relief
except ImportError:
    if os.environ.get("CI"):  # there a skipped test would look like a passed one
        raise
    relief = None


@unittest.skipUnless(relief, "opencv is not installed")
class Slopes(unittest.TestCase):
    def test_a_tilted_plane(self):
        """0.3 mm up per mm to the right, 0.1 mm down per mm downwards, towards the camera."""
        p, q, shape = 0.3, -0.1, (80, 120)
        n = np.broadcast_to(np.array([-p, -q, 1]) / np.sqrt(p * p + q * q + 1), (*shape, 3))
        z = relief.heights(n, np.ones(shape, bool))
        gy, gx = np.gradient(z, relief.PIXEL)
        self.assertAlmostEqual(np.median(gx), p, 2)
        self.assertAlmostEqual(np.median(gy), q, 2)

    def test_a_dome(self):
        y, x = np.mgrid[:101, :101] * relief.PIXEL - 5
        want = 0.4 * np.exp(-(x**2 + y**2) / 4)
        gy, gx = np.gradient(want, relief.PIXEL)
        n = np.stack([-gx, -gy, np.ones_like(want)], -1)
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        z = relief.heights(n, np.ones(want.shape, bool))
        self.assertLess(np.abs((z - z.mean()) - (want - want.mean())).max(), 0.01)
        with self.assertRaises(SystemExit):  # z away from the camera, as MoGe-2 gives it, must not pass in silence
            relief.heights(n * [1, 1, -1], np.ones(want.shape, bool))

    def test_the_stranger_is_another_tablet(self):
        r = subprocess.run([sys.executable, str(ROOT / "src/relief.py"), "score", "a", "--control", "stranger"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("two different names", r.stderr)

    def test_every_network_has_a_recipe(self):
        self.assertEqual(set(relief.SETTINGS["equal"]), set(relief.NETS))


if __name__ == "__main__":
    unittest.main()
