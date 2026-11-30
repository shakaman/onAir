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
    "ghost_tact",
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

    def test_tact_switch_is_held(self):
        # The cradle stops the button sideways and toward the back wall. Hot glue holds it down.
        body = vol("body();")
        shifts = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1))
        for dx, dy, dz in shifts:
            with self.subTest(shift=(dx, dy, dz)):
                moved = f"translate([{dx}, {dy}, {dz}]) ghost_tact();"
                left = vol(f"difference() {{ body(); {moved} }}")
                self.assertGreater(body - left, 1e-3)

    def test_tact_switch_drops_in_without_bending_anything(self):
        # Thin snap tabs broke on the first print, so the way in must be completely clear.
        sweep = "for (dz = [0 : 0.5 : 8]) translate([0, 0, dz]) ghost_tact();"
        body = vol("body();")
        left = vol(f"difference() {{ body(); union() {{ {sweep} }} }}")
        self.assertAlmostEqual(left, body, delta=1e-3)

    def test_breakout_is_supported(self):
        # Pushing the breakout down, or back as a cable plug does, must hit the body.
        body = vol("body();")
        for dx, dz in ((0, -0.5), (-0.7, 0), (0.7, 0)):
            with self.subTest(shift=(dx, dz)):
                moved = f"translate([{dx}, 0, {dz}]) ghost_breakout();"
                left = vol(f"difference() {{ body(); {moved} }}")
                self.assertGreater(body - left, 1e-3)

    def test_breakout_connector_face(self):
        lo, hi = stl.bbox(render("ghost_breakout();"))
        self.assertAlmostEqual(hi[0], 73.9, places=5)
        self.assertAlmostEqual(hi[1] - lo[1], 21.5, places=5)

    def test_switch_leaves_room_for_led_wires(self):
        # The LED wires leave the partition slot above the switch and run along its top.
        # Only the part inside the cavity counts; the collar stays outside.
        inside = "intersection() { ghost_switch(); translate([-72.6, -25, 0]) cube([50, 50, 40]); }"
        lo, hi = stl.bbox(render(inside))
        self.assertGreaterEqual(18.6 - hi[2], 1.5)

    def test_switch_is_on_the_left_end_wall(self):
        lo, hi = stl.bbox(render("ghost_switch();"))
        self.assertLess(lo[0], -75)
        self.assertLess(hi[0], -50)

    def test_cutouts_clear_of_ghosts(self):
        self.assertGreater(vol("ghosts();"), 0)
        for probe in ("probe_button",):
            with self.subTest(probe=probe):
                alone = vol(f"{probe}();")
                left = vol(f"difference() {{ {probe}(); ghosts(); }}")
                self.assertAlmostEqual(left, alone, delta=1e-6)


if __name__ == "__main__":
    unittest.main()
