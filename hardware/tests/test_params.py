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
