include <params.scad>
use <body.scad>

// The text "ON AIR", scaled to the face width minus the margin and slack on each side.
// Resizing keeps the width fixed even when OpenSCAD substitutes a different font.
module letters_2d() {
    resize([face_w - 2 * (text_margin + text_slack), 0], auto = true)
        text("ON AIR", font = font, halign = "center", valign = "center");
}

// The letters occupy the top face_overlay_t of the plate.
module letters_solid(over = 0) {
    translate([0, 0, face_base_t])
        linear_extrude(face_overlay_t + over) letters_2d();
}

// Printed front side up: white for the first face_base_t, then red with the letters cut out.
module face() {
    difference() {
        rrect(face_w, face_h, face_r, face_t);
        letters_solid(0.1);
    }
}

// A 40 x 20 mm crop of the face around the letter O, for a light test.
module swatch() {
    translate([50, 0, 0])
        intersection() {
            face();
            translate([-70, -10, -1]) cube([40, 20, face_t + 2]);
        }
}
