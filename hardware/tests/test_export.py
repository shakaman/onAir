import subprocess
import unittest

import stl

PARTS = ("body", "partition", "face", "swatch", "fittest")


class ExportTest(unittest.TestCase):
    def test_all_stls_exist_and_are_watertight(self):
        subprocess.run(["make", "-C", str(stl.HARDWARE), "stl"], check=True, capture_output=True)
        for name in PARTS:
            with self.subTest(part=name):
                path = stl.HARDWARE / "stl" / f"{name}.stl"
                self.assertTrue(path.exists(), f"{path} is missing")
                self.assertTrue(stl.is_watertight(stl.read_stl(path)))

    def test_fittest_holds_both_ends_of_the_body(self):
        # Both ends of the body, 23 mm long and 20 mm high, side by side with a 5 mm gap.
        subprocess.run(["make", "-C", str(stl.HARDWARE), "stl"], check=True, capture_output=True)
        tris = stl.read_stl(stl.HARDWARE / "stl" / "fittest.stl")
        lo, hi = stl.bbox(tris)
        for got, want in zip(lo, (-25.5, -27.5, 0)):
            self.assertAlmostEqual(got, want, delta=0.01)
        for got, want in zip(hi, (25.5, 27.5, 20)):
            self.assertAlmostEqual(got, want, delta=0.01)
        gap = [v for tri in tris for v in tri if abs(v[0]) < 2.49]
        self.assertEqual(gap, [])

    def test_partition_is_exported_on_the_build_plate(self):
        subprocess.run(["make", "-C", str(stl.HARDWARE), "stl"], check=True, capture_output=True)
        lo, hi = stl.bbox(stl.read_stl(stl.HARDWARE / "stl" / "partition.stl"))
        self.assertAlmostEqual(lo[2], 0.0, delta=1e-6)
        self.assertAlmostEqual(hi[2], 2.4, delta=1e-6)


if __name__ == "__main__":
    unittest.main()
