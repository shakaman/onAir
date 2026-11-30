import pathlib
import tempfile
import unittest

import stl


class ParamsTest(unittest.TestCase):
    def render(self, expr, defines=None):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "out.stl"
            stl.export_expr(expr, out, defines)
            return stl.read_stl(out)

    def test_electronics_depth_value(self):
        tris = self.render("cube([electronics_depth, 1, 1]);")
        lo, hi = stl.bbox(tris)
        self.assertAlmostEqual(hi[0] - lo[0], 16.2, places=6)

    def test_board_matches_elegoo_outline(self):
        lo, hi = stl.bbox(self.render("cube([board_l, board_w, 1]);"))
        self.assertAlmostEqual(hi[0] - lo[0], 51.4, places=5)
        self.assertAlmostEqual(hi[1] - lo[1], 28.4, places=5)

    def test_switch_cutout_matches_kcd1_drawing(self):
        lo, hi = stl.bbox(self.render("cube([switch_w, switch_h, 1]);"))
        self.assertAlmostEqual(hi[0] - lo[0], 19.2, places=6)
        self.assertAlmostEqual(hi[1] - lo[1], 13.2, places=6)

    def test_breakout_matches_measurements(self):
        lo, hi = stl.bbox(self.render("cube([usb_pcb_l, usb_pcb_w, usb_pcb_t]);"))
        for got, want in zip(hi, (16.3, 21.5, 1.4)):
            self.assertAlmostEqual(got, want, places=5)
        # 18.7 between the far edges of the two 2.7 mm holes.
        lo, hi = stl.bbox(self.render("cube([usb_hole_pitch + usb_hole_d, 1, 1]);"))
        self.assertAlmostEqual(hi[0], 18.7, places=5)

    def test_oversized_board_fails_build(self):
        with self.assertRaises(Exception):
            self.render("cube(1);", {"board_h": "30"})

    def test_thin_wall_fails_build(self):
        with self.assertRaises(Exception):
            self.render("cube(1);", {"wall": "1.5"})

    def test_face_ledge_required(self):
        with self.assertRaises(Exception):
            self.render("cube(1);", {"face_ledge": "0.5"})


if __name__ == "__main__":
    unittest.main()
