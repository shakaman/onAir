// Colored view of the closed box, used for the README image.
include <params.scad>
use <body.scad>
use <face.scad>

color("#1c1c1c") body();
translate([0, 0, face_z0]) {
    color("#d4202a") face();
    color("#ffffff") letters_solid();
}
