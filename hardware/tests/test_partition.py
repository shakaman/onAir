import pathlib
import tempfile
import unittest

import stl


def render(expr):
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "out.stl"
        stl.export_expr(expr, out)
        return stl.read_stl(out)


def vol(expr):
    return stl.volume(render(expr))


class PartitionTest(unittest.TestCase):
    def test_partition_bbox(self):
        lo, hi = stl.bbox(render("partition();"))
        for got, want in zip(lo, (-72.5, -25.0, 18.6)):
            self.assertAlmostEqual(got, want, delta=0.01)
        for got, want in zip(hi, (72.5, 25.0, 21.0)):
            self.assertAlmostEqual(got, want, delta=0.01)

    def test_partition_watertight(self):
        self.assertTrue(stl.is_watertight(render("partition();")))

    def test_partition_no_collision_with_body(self):
        self.assertGreater(vol("partition();"), 0)
        body = vol("body();")
        left = vol("difference() { body(); partition(); }")
        self.assertAlmostEqual(left, body, delta=1e-3)

    def test_strip_beds_fit(self):
        beds = render("partition_beds();")
        lo, hi = stl.bbox(beds)
        plate_lo, plate_hi = stl.bbox(render("partition();"))
        self.assertGreaterEqual(hi[0] - lo[0], 130 - 1e-6)
        # Two beds, each strip_w + 0.4 wide and bed_depth deep.
        expected = 2 * (hi[0] - lo[0]) * (8 + 0.4) * 0.6
        self.assertAlmostEqual(stl.volume(beds), expected, delta=1e-3)
        for i in range(2):
            self.assertGreaterEqual(lo[i], plate_lo[i])
            self.assertLessEqual(hi[i], plate_hi[i])


if __name__ == "__main__":
    unittest.main()
