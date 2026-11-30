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
        lo, hi = stl.bbox(render("cube([max(usb_w, pin_hole_d), 1, 1]);"))
        self.assertLessEqual(hi[0] - lo[0], 12)
        # The shallow recess for the cable plug.
        lo, hi = stl.bbox(render("cube([usb_recess_w, 1, 1]);"))
        self.assertLessEqual(hi[0] - lo[0], 13 + 1e-6)
        # The rocker switch only fits with its long side flat, so its opening is a longer bridge.
        lo, hi = stl.bbox(render("cube([switch_w, 1, 1]);"))
        self.assertLessEqual(hi[0] - lo[0], 19.2 + 1e-6)

    def test_switch_panel_can_be_snapped(self):
        # The KCD1 clips need a panel 1 to 1.5 mm thick next to both short sides of the opening.
        for sy in (-1, 1):
            with self.subTest(side=sy):
                strip = f"translate([-box_l / 2, {sy} * 10.2 - 0.25, 10]) cube([wall, 0.5, 1]);"
                thickness = vol(f"intersection() {{ {strip} body(); }}") / 0.5
                self.assertGreaterEqual(thickness, 1.0 - 1e-6)
                self.assertLessEqual(thickness, 1.5 + 1e-6)

    def test_cable_plug_reaches_the_connector(self):
        # The largest USB-C plug overmold, 12.35 x 6.5 mm, gets down to the connector face at x = 73.9.
        plug = "translate([73.9, -12.35 / 2, 9.4 - 3.25]) cube([3, 12.35, 6.5]);"
        alone = vol(plug)
        left = vol(f"difference() {{ {plug} body(); }}")
        self.assertAlmostEqual(left, alone, delta=1e-6)

    def test_breakout_screws(self):
        # A pilot under each board hole, open for an M2 screw and surrounded by plastic.
        for sy in (-1, 1):
            with self.subTest(side=sy):
                at = f"translate([69.9, {sy} * 8, 2.4 + 4 - 4])"
                pilot = f"{at} cylinder(d = 1.6, h = 4, $fn = 24);"
                alone = vol(pilot)
                self.assertAlmostEqual(vol(f"difference() {{ {pilot} body(); }}"), alone, delta=1e-6)
                ring = f"{at} difference() {{ cylinder(d = 3.6, h = 4, $fn = 24); cylinder(d = 2.5, h = 4, $fn = 24); }}"
                solid = vol(f"intersection() {{ {ring} body(); }}")
                self.assertAlmostEqual(solid, vol(ring), delta=1e-3)

    def test_screw_pilots_are_wide_enough(self):
        # 1.8 mm pilots printed too tight for the M2 screws.
        spots = [(69.9, -8, 2.4, 4), (69.9, 8, 2.4, 4), (-60, 21, 12.6, 6), (60, 21, 12.6, 6)]
        for x, y, z, h in spots:
            with self.subTest(at=(x, y)):
                pin = f"translate([{x}, {y}, {z}]) cylinder(d = 1.88, h = {h}, $fn = 48);"
                alone = vol(pin)
                self.assertAlmostEqual(vol(f"difference() {{ {pin} body(); }}"), alone, delta=1e-6)

    def test_breakout_rear_stop_is_sturdy(self):
        # The first 1 mm stop was too fragile. It must be a solid block at least 2 mm thick.
        block = "translate([usb_x1 - usb_pcb_l - 2.2, -8, back_wall]) cube([2, 16, usb_boss_h + usb_pcb_t]);"
        solid = vol(f"intersection() {{ {block} body(); }}")
        self.assertAlmostEqual(solid, vol(block), delta=1e-3)

    def test_room_for_breakout_screw_heads(self):
        # A screwdriver comes straight in from the open front onto each M2 head.
        for sy in (-1, 1):
            with self.subTest(side=sy):
                head = f"translate([69.9, {sy} * 8, 7.8]) cylinder(d = 3.8, h = 10, $fn = 24);"
                alone = vol(head)
                left = vol(f"difference() {{ {head} union() {{ body(); ghosts(); }} }}")
                self.assertAlmostEqual(left, alone, delta=1e-6)

    def test_room_for_switch_wires(self):
        # 5 mm past the terminal tips, 21.4 mm in from the outer face, for the soldered wires.
        room = "translate([-box_l / 2 + 21.4, -5, 8]) cube([5, 10, 5]);"
        alone = vol(room)
        left = vol(f"difference() {{ {room} union() {{ body(); ghosts(); }} }}")
        self.assertAlmostEqual(left, alone, delta=1e-6)

    def test_paperclip_reaches_the_knob(self):
        # A 1.2 mm paperclip goes from outside to the resting knob without touching the body.
        clip = "translate([button_x, button_y, -1]) cylinder(d = 1.2, h = back_wall + 1.75, $fn = 24);"
        alone = vol(clip)
        left = vol(f"difference() {{ {clip} body(); }}")
        self.assertAlmostEqual(left, alone, delta=1e-6)

    def test_room_for_pins_under_the_board(self):
        # The headers hang up to 9.5 mm under the board, plus 1 mm for the soldered wires.
        for sy in (-1, 1):
            with self.subTest(side=sy):
                row = (
                    f"translate([board_cx - board_l / 2, {sy} * 12.82 - 1.25, "
                    "back_wall + board_clear - 10.5]) cube([board_l, 2.5, 10.5]);"
                )
                alone = vol(row)
                left = vol(f"difference() {{ {row} body(); }}")
                self.assertAlmostEqual(left, alone, delta=1e-6)

    def test_board_stops_are_sturdy(self):
        # A 1 mm tab broke too easily, so the tall side stops are 2 mm thick.
        for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            with self.subTest(stop=(sx, sy)):
                inner = f"board_cy + {sy} * (board_w / 2 + 0.51) - ({sy} < 0 ? 1.98 : 0)"
                core = (
                    f"translate([board_cx + {sx} * 18 - 2.9, {inner}, back_wall]) "
                    "cube([5.8, 1.98, board_clear + pcb_t]);"
                )
                alone = vol(core)
                inside = vol(f"intersection() {{ {core} body(); }}")
                self.assertAlmostEqual(inside, alone, delta=1e-6)

    def test_room_for_usb_overhang(self):
        # The USB-C connector sticks out about 3.5 mm past one end, above the 1.6 mm PCB.
        for sx in (-1, 1):
            with self.subTest(end=sx):
                plug = (
                    f"translate([board_cx + {sx} * (board_l / 2 + 2) - 2, -5, "
                    "back_wall + board_clear + 1.6]) cube([4, 10, 3.5]);"
                )
                alone = vol(plug)
                left = vol(f"difference() {{ {plug} body(); }}")
                self.assertAlmostEqual(left, alone, delta=1e-6)

    def test_rebate_ledge(self):
        # Solid on the ledge just below the face seat, open just above it.
        below = "translate([73, 0, face_z0 - 0.5]) cube([1, 1, 0.5]);"
        above = "translate([72.8, 0, face_z0 + 0.1]) cube([1, 1, 0.5]);"
        self.assertGreater(vol(f"intersection() {{ {below} body(); }}"), 0)
        self.assertAlmostEqual(vol(f"difference() {{ {above} body(); }}"), 0.5, delta=1e-6)


if __name__ == "__main__":
    unittest.main()
