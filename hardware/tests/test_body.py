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


class BodyTest(unittest.TestCase):
    def test_body_bbox(self):
        lo, hi = stl.bbox(render("body();"))
        for got, want in zip(lo, (-75, -27.5, 0)):
            self.assertAlmostEqual(got, want, delta=0.01)
        for got, want in zip(hi, (75, 27.5, 40)):
            self.assertAlmostEqual(got, want, delta=0.01)

    def test_body_watertight(self):
        self.assertTrue(stl.is_watertight(render("body();")))

    def test_cutouts_are_open(self):
        for probe in ("probe_usb", "probe_switch", "probe_button"):
            with self.subTest(probe=probe):
                alone = vol(f"{probe}();")
                left = vol(f"difference() {{ {probe}(); body(); }}")
                self.assertGreater(alone, 0)
                self.assertAlmostEqual(left, alone, delta=1e-6)

    def test_wall_is_closed_elsewhere(self):
        # A 2 mm cube inside the left end wall at mid height must be fully solid.
        probe = "translate([-box_l / 2 + 0.2, -1, 19]) cube([2, 2, 2]);"
        inside = vol(f"intersection() {{ {probe} body(); }}")
        self.assertAlmostEqual(inside, 8.0, delta=1e-6)

    def test_cutouts_bridgeable(self):
        lo, hi = stl.bbox(render("cube([max(usb_w, switch_w, button_d), 1, 1]);"))
        self.assertLessEqual(hi[0] - lo[0], 12)

    def test_rebate_ledge(self):
        # Solid on the ledge just below the face seat, open just above it.
        below = "translate([73, 0, face_z0 - 0.5]) cube([1, 1, 0.5]);"
        above = "translate([72.8, 0, face_z0 + 0.1]) cube([1, 1, 0.5]);"
        self.assertGreater(vol(f"intersection() {{ {below} body(); }}"), 0)
        self.assertAlmostEqual(vol(f"difference() {{ {above} body(); }}"), 0.5, delta=1e-6)


if __name__ == "__main__":
    unittest.main()
