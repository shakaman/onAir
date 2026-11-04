include <params.scad>
use <body.scad>

// Recesses on the front face of the partition that hold the LED strips.
// The over argument extends the cut above the face so a difference leaves no skin.
module partition_beds(over = 0) {
    for (sy = [-1, 1])
        translate([-strip_l / 2, sy * strip_y - (strip_w + 0.4) / 2, chamber_z0 - bed_depth])
            cube([strip_l, strip_w + 0.4, bed_depth + over]);
}

// Wall between the light chamber and the electronics, seated on the body posts.
module partition() {
    gap = fit / 2;
    difference() {
        translate([0, 0, partition_z0])
            rrect(box_l - 2 * wall - fit, box_h - 2 * wall - fit, corner_r - wall - gap, partition_t);
        partition_beds(0.1);
        // M2 clearance holes over the body posts.
        for (sx = [-1, 1])
            translate([sx * post_x, post_y, partition_z0 - 1])
                cylinder(d = 2.4, h = partition_t + 2);
        // Slot that lets the LED wires reach the electronics.
        translate([wire_x - 3, -1.5, partition_z0 - 1])
            cube([6, 3, partition_t + 2]);
    }
}
