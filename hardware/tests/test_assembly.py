import pathlib
import tempfile
import unittest

import stl

GHOSTS = (
    "ghost_board",
    "ghost_strips",
    "ghost_breakout",
    "ghost_switch",
    "ghost_perfboard",
)


def render(expr):
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "out.stl"
        stl.export_expr(expr, out)
        return stl.read_stl(out)


def vol(expr):
    return stl.volume(render(expr))


class AssemblyTest(unittest.TestCase):
    def test_ghosts_do_not_touch_body(self):
        self.assertGreater(vol("ghosts();"), 0)
        body = vol("body();")
        left = vol("difference() { body(); ghosts(); }")
        self.assertAlmostEqual(left, body, delta=1e-3)

    def test_ghosts_do_not_touch_partition(self):
        self.assertGreater(vol("ghosts();"), 0)
        part = vol("partition();")
        left = vol("difference() { partition(); ghosts(); }")
        self.assertAlmostEqual(left, part, delta=1e-3)

    def test_ghosts_do_not_touch_each_other(self):
        each = sum(vol(f"{g}();") for g in GHOSTS)
        self.assertAlmostEqual(vol("ghosts();"), each, delta=1e-3)

    def test_board_inside_electronics_compartment(self):
        lo, hi = stl.bbox(render("ghost_board();"))
        self.assertGreaterEqual(lo[2], 2.4 - 1e-6)
        self.assertLessEqual(hi[2], 18.6 + 1e-6)

    def test_board_cannot_slide(self):
        # Shifting the board 1 mm in any direction must hit a stop on the body.
        body = vol("body();")
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            with self.subTest(shift=(dx, dy)):
                moved = f"translate([{dx}, {dy}, 0]) ghost_board();"
                left = vol(f"difference() {{ body(); {moved} }}")
                self.assertGreater(body - left, 0)

    def test_cutouts_clear_of_ghosts(self):
        self.assertGreater(vol("ghosts();"), 0)
        for probe in ("probe_usb", "probe_switch", "probe_button"):
            with self.subTest(probe=probe):
                alone = vol(f"{probe}();")
                left = vol(f"difference() {{ {probe}(); ghosts(); }}")
                self.assertAlmostEqual(left, alone, delta=1e-6)


if __name__ == "__main__":
    unittest.main()
