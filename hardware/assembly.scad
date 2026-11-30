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

// USB-C breakout screwed on its bosses, connector in the right end wall opening.
module ghost_breakout() {
    difference() {
        translate([usb_x1 - usb_pcb_l, -usb_pcb_w / 2, usb_pcb_z])
            cube([usb_pcb_l, usb_pcb_w, usb_pcb_t]);
        for (sy = [-1, 1])
            translate([usb_hole_x, sy * usb_hole_pitch / 2, usb_pcb_z - 1])
                cylinder(d = usb_hole_d, h = usb_pcb_t + 2);
    }
    translate([usb_x1 + usb_overhang - 7.5, -4.47, usb_pcb_z + usb_pcb_t - 0.01])
        cube([7.5, 8.94, usb_total_h - usb_pcb_t + 0.01]);
}

// KCD1 rocker in the left end wall: collar outside, then the body and the two terminals.
// The body depth takes 13.2 from under the collar, the worst case of the drawing.
module ghost_switch() {
    translate([-box_l / 2 - 2, -10.5, switch_z - 7.5])
        cube([2, 21, 15]);
    translate([-box_l / 2 - 0.01, -9.4, switch_z - 6.35])
        cube([13.21, 18.8, 12.7]);
    for (y = [-3.5, 3.5])
        translate([-box_l / 2 + 13.19, y - 0.3, switch_z - 2.4])
            cube([8.21, 0.6, 4.8]);
}

// Reset switch resting on its end bosses, knob toward the back wall. The legs are left out.
module ghost_tact() {
    translate([button_x, button_y, back_wall + tact_seat]) {
        for (sx = [-1, 1])
            translate([sx * 2.6 - 0.4, -1.25, 0])
                cube([0.8, 2.5, tact_boss_h + 0.01]);
        translate([-tact_l / 2, -tact_w / 2, tact_boss_h])
            cube([tact_l, tact_w, tact_h]);
        translate([-1.55, -0.85, tact_boss_h - tact_knob_h])
            cube([3.1, 1.7, tact_knob_h + 0.01]);
    }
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
    ghost_tact();
}

// For viewing only: everything in place, with the face front side up.
module assembly() {
    body();
    partition();
    translate([0, 0, face_z0]) face();
    ghosts();
}
