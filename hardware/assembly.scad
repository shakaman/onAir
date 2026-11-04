include <params.scad>
use <body.scad>
use <partition.scad>
use <face.scad>

// Envelopes of the parts that go inside the box, for collision checks only.

// The board lies flat on the standoffs.
module ghost_board() {
    translate([board_cx - board_l / 2, board_cy - board_w / 2, back_wall + board_clear])
        cube([board_l, board_w, board_h]);
}

// The strips sit in the beds on the front face of the partition.
module ghost_strips() {
    for (sy = [-1, 1])
        translate([-strip_l / 2, sy * strip_y - strip_w / 2, chamber_z0 - bed_depth])
            cube([strip_l, strip_w, 1]);
}

// USB-C breakout against the right end wall, connector toward the opening.
module ghost_breakout() {
    translate([box_l / 2 - wall - 14, -5.5, usb_z - 2.5])
        cube([14, 11, 5]);
}

// Slide switch body behind the back wall hole.
module ghost_switch() {
    translate([switch_x - 4.5, -2, back_wall])
        cube([9, 4, 8]);
}

// Perfboard with the MOSFET and the pulldown resistor.
module ghost_perfboard() {
    translate([16.7, -10, back_wall])
        cube([30, 20, 10]);
}

module ghosts() {
    ghost_board();
    ghost_strips();
    ghost_breakout();
    ghost_switch();
    ghost_perfboard();
}

// For viewing only: everything in place, with the face front side up.
module assembly() {
    body();
    partition();
    translate([0, 0, face_z0]) face();
    ghosts();
}
