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
                translate([0, 0, h - 8]) cylinder(d = screw_pilot_d, h = 9);
                translate([0, 0, h - 0.5]) cylinder(d1 = screw_pilot_d, d2 = screw_pilot_d + 0.5, h = 0.51);
            }
}

// Pads between the two pin rows that hold the board off the floor by board_clear.
module standoffs() {
    for (sx = [-1, 1])
        translate([board_cx + sx * 20, board_cy, back_wall - 0.01])
            cylinder(d = 5, h = board_clear + 0.01);
}

// Blocks around the board footprint, 0.5 mm away from it, so it cannot slide.
// The partition above keeps the board from lifting out.
module board_stops() {
    gap = 0.5;
    t = 2;
    h = board_clear + pcb_t + 1.5;
    // The end blocks are split to leave room for the USB connector.
    for (sx = [-1, 1], sy = [-1, 1])
        translate([board_cx + sx * (board_l / 2 + gap + t / 2) - t / 2, board_cy + sy * 8 - 2, back_wall - 0.01])
            cube([t, 4, h]);
    for (sx = [-1, 1], sy = [-1, 1])
        translate([board_cx + sx * 18 - 3, board_cy + sy * (board_w / 2 + gap + t / 2) - t / 2, back_wall - 0.01])
            cube([6, t, h]);
}

// Rigid cradle for the reset switch, knob toward the back wall and legs pointing into the box.
// The switch drops in from the open side and a drop of hot glue holds it: nothing has to bend.
module tact_mount() {
    wall_y = tact_w / 2 + 0.2;  // Clears the widest switch in the datasheet tolerance.
    t = 1.5;
    end_x = tact_l / 2 + 0.7;
    side_h = tact_seat + tact_boss_h + tact_h - 0.5;  // Just below the top of the case.
    translate([button_x, button_y, back_wall - 0.01]) {
        // Ledges under the end bosses.
        for (sx = [-1, 1])
            translate([sx * 2.5 - 0.5, -wall_y - 0.01, 0])
                cube([1, 2 * wall_y + 0.02, tact_seat + 0.01]);
        // End stops, low enough to stay below the legs.
        for (sx = [-1, 1])
            translate([sx * end_x - 0.5, -wall_y - 0.01, 0])
                cube([1, 2 * wall_y + 0.02, tact_seat + 2]);
        // Side walls, joined to the end stops.
        for (sy = [-1, 1])
            translate([-end_x - 0.5, sy * (wall_y + t / 2) - t / 2, 0])
                cube([2 * end_x + 1, t, side_h]);
    }
}

// Two screw bosses under the breakout holes, and a block under its rear edge with a raised back
// that takes the push of the cable plug.
module usb_mount() {
    x0 = usb_x1 - usb_pcb_l;
    for (sy = [-1, 1])
        translate([usb_hole_x, sy * usb_hole_pitch / 2, back_wall - 0.01])
            cylinder(d = 5, h = usb_boss_h + 0.01);
    translate([x0 - 2.7, -9, back_wall - 0.01])
        cube([4.7, 18, usb_boss_h + 0.01]);
    translate([x0 - 2.7, -9, back_wall - 0.01])
        cube([2.5, 18, usb_boss_h + usb_pcb_t + 1]);
}

// M2 pilot holes. They reach 0.8 mm into the back wall for a 6 mm screw.
module usb_pilots() {
    for (sy = [-1, 1])
        translate([usb_hole_x, sy * usb_hole_pitch / 2, back_wall - 0.8])
            cylinder(d = screw_pilot_d, h = usb_boss_h + 0.9);
    // Lead-in that guides the screw.
    for (sy = [-1, 1])
        translate([usb_hole_x, sy * usb_hole_pitch / 2, usb_pcb_z - 0.5])
            cylinder(d1 = screw_pilot_d, d2 = screw_pilot_d + 0.5, h = 0.51);
}

module cutouts() {
    translate([box_l / 2 - usb_recess_d, -usb_recess_w / 2, usb_z - usb_recess_h / 2])
        cube([usb_recess_d + 1, usb_recess_w, usb_recess_h]);
    usb_pilots();
    translate([box_l / 2 - wall - 1, -usb_w / 2, usb_z - usb_h / 2])
        cube([wall + 2, usb_w, usb_h]);
    translate([-box_l / 2 - 1, -switch_w / 2, switch_z - switch_h / 2])
        cube([wall + 2, switch_w, switch_h]);
    // Recess on the inner face that leaves switch_panel_t of wall around the opening.
    translate([-box_l / 2 + switch_panel_t, -(switch_w / 2 + switch_relief), switch_z - switch_h / 2 - 0.5])
        cube([wall - switch_panel_t + 0.01, switch_w + 2 * switch_relief, switch_h + 1]);
    translate([button_x, button_y, -1])
        cylinder(d = pin_hole_d, h = back_wall + 2);
}

module body() {
    difference() {
        union() {
            shell();
            posts();
            standoffs();
            board_stops();
            tact_mount();
            usb_mount();
        }
        cutouts();
    }
}

// Print to check the fits before the whole body: both ends, cut at 20 mm high and set side by side.
// The left one holds the switch opening and the reset switch clip, the right one the USB-C mount.
module fittest() {
    l = 23;
    gap = 5;
    for (sx = [-1, 1])
        translate([-sx * (box_l / 2 - l - gap / 2), 0, 0])
            intersection() {
                body();
                translate([sx * (box_l / 2 - l / 2) - l / 2, -box_h / 2 - 1, -1])
                    cube([l, box_h + 2, 21]);
            }
}

// Test probes: solids placed in the middle of each cutout, each 1 mm smaller per side.
module probe_usb() {
    translate([box_l / 2 - wall, -(usb_w - 2) / 2, usb_z - (usb_h - 2) / 2])
        cube([wall, usb_w - 2, usb_h - 2]);
}

module probe_switch() {
    translate([-box_l / 2, -(switch_w - 0.2) / 2, switch_z - (switch_h - 0.2) / 2])
        cube([wall, switch_w - 0.2, switch_h - 0.2]);
}

module probe_button() {
    translate([button_x, button_y, 0]) cylinder(d = pin_hole_d - 0.5, h = back_wall);
}
