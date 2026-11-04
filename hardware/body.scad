include <params.scad>

// Rounded rectangle plate of thickness t, centered on x and y.
module rrect(l, h, r, t) {
    linear_extrude(t) offset(r) square([l - 2 * r, h - 2 * r], center = true);
}

module shell() {
    ledge_wall = wall - face_ledge;
    difference() {
        rrect(box_l, box_h, corner_r, depth);
        // Cavity, open at the front.
        translate([0, 0, back_wall])
            rrect(box_l - 2 * wall, box_h - 2 * wall, corner_r - wall, depth);
        // Rebate that seats the face, flush with the front rim.
        translate([0, 0, face_z0])
            rrect(box_l - 2 * ledge_wall, box_h - 2 * ledge_wall, corner_r - ledge_wall, face_t + 1);
    }
}

// Screw posts that carry the partition, with an M2 pilot hole in the top.
module posts() {
    h = partition_z0 - back_wall + 0.01;
    for (sx = [-1, 1])
        translate([sx * post_x, post_y, back_wall - 0.01])
            difference() {
                cylinder(d = 6, h = h);
                translate([0, 0, h - 8]) cylinder(d = 1.8, h = 9);
            }
}

// Low pads that hold the board off the floor by board_clear.
module standoffs() {
    for (sx = [-1, 1])
        translate([board_cx + sx * 25, board_cy, back_wall - 0.01])
            cylinder(d = 5, h = board_clear + 0.01);
}

// Blocks around the board footprint, 0.5 mm away from it, so it cannot slide.
// The partition above keeps the board from lifting out.
module board_stops() {
    gap = 0.5;
    t = 1;
    h = board_clear + 4;
    for (sx = [-1, 1])
        translate([board_cx + sx * (board_l / 2 + gap + t / 2) - t / 2, board_cy - 5, back_wall - 0.01])
            cube([t, 10, h]);
    for (sx = [-1, 1], sy = [-1, 1])
        translate([board_cx + sx * 25 - 3, board_cy + sy * (board_w / 2 + gap + t / 2) - t / 2, back_wall - 0.01])
            cube([6, t, h]);
}

module cutouts() {
    translate([box_l / 2 - wall - 1, -usb_w / 2, usb_z - usb_h / 2])
        cube([wall + 2, usb_w, usb_h]);
    translate([switch_x - switch_w / 2, -switch_h / 2, -1])
        cube([switch_w, switch_h, back_wall + 2]);
    translate([button_x, 0, -1])
        cylinder(d = button_d, h = back_wall + 2);
}

module body() {
    difference() {
        union() {
            shell();
            posts();
            standoffs();
            board_stops();
        }
        cutouts();
    }
}

// Test probes: solids placed in the middle of each cutout, each 1 mm smaller per side.
module probe_usb() {
    translate([box_l / 2 - wall, -(usb_w - 2) / 2, usb_z - (usb_h - 2) / 2])
        cube([wall, usb_w - 2, usb_h - 2]);
}

module probe_switch() {
    translate([switch_x - (switch_w - 2) / 2, -(switch_h - 2) / 2, 0])
        cube([switch_w - 2, switch_h - 2, back_wall]);
}

module probe_button() {
    translate([button_x, 0, 0]) cylinder(d = button_d - 2, h = back_wall);
}
