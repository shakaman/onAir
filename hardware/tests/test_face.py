import pathlib
import tempfile
import unittest

import stl

FACE_W = 147.4
FACE_H = 52.4
PLATE = "rrect(147.4, 52.4, 7.7, face_t);"


def render(expr):
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "out.stl"
        stl.export_expr(expr, out)
        return stl.read_stl(out)


def vol(expr):
    return stl.volume(render(expr))


class FaceTest(unittest.TestCase):
    def test_face_bbox(self):
        lo, hi = stl.bbox(render("face();"))
        for got, want in zip(lo, (-FACE_W / 2, -FACE_H / 2, 0)):
            self.assertAlmostEqual(got, want, delta=0.01)
        for got, want in zip(hi, (FACE_W / 2, FACE_H / 2, 1.0)):
            self.assertAlmostEqual(got, want, delta=0.01)

    def test_face_watertight(self):
        self.assertTrue(stl.is_watertight(render("face();")))

    def test_face_fits_in_rebate(self):
        placed = "translate([0, 0, face_z0]) face();"
        self.assertGreater(vol(placed), 0)
        body = vol("body();")
        left = vol(f"difference() {{ body(); {placed} }}")
        self.assertAlmostEqual(left, body, delta=1e-3)

    def test_face_overlaps_ledge(self):
        # The face covers at least 1 mm of the ledge on the end walls and on the top and bottom walls.
        placed = "translate([0, 0, face_z0]) face();"
        end_band = "translate([72.6, -1, face_z0 + 0.1]) cube([1.0, 2, 0.3]);"
        top_band = "translate([-1, 25.1, face_z0 + 0.1]) cube([2, 1.0, 0.3]);"
        for band, volume in ((end_band, 0.6), (top_band, 0.6)):
            with self.subTest(band=band):
                covered = vol(f"intersection() {{ {band} {placed} }}")
                self.assertAlmostEqual(covered, volume, delta=1e-6)

    def test_letters_inside_margin(self):
        lo, hi = stl.bbox(render("letters_solid();"))
        self.assertGreaterEqual(lo[0], -FACE_W / 2 + 6)
        self.assertLessEqual(hi[0], FACE_W / 2 - 6)
        self.assertGreaterEqual(lo[1], -FACE_H / 2 + 6)
        self.assertLessEqual(hi[1], FACE_H / 2 - 6)

    def test_letter_pocket_depth(self):
        overlay = vol("rrect(147.4, 52.4, 7.7, face_overlay_t);")
        letters = vol(PLATE) - vol("face();")
        self.assertGreater(letters, 0.15 * overlay)
        self.assertLess(letters, 0.40 * overlay)

    def test_swatch_bbox(self):
        lo, hi = stl.bbox(render("swatch();"))
        for got, want in zip(lo, (-20, -10, 0)):
            self.assertAlmostEqual(got, want, delta=0.01)
        for got, want in zip(hi, (20, 10, 1.0)):
            self.assertAlmostEqual(got, want, delta=0.01)

    def test_swatch_watertight(self):
        self.assertTrue(stl.is_watertight(render("swatch();")))


if __name__ == "__main__":
    unittest.main()
