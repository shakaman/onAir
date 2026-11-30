// Renders one printable part. Select it with: openscad -D 'part="body"' parts.scad
include <params.scad>
use <body.scad>
use <partition.scad>
use <face.scad>

part = "body";

if (part == "body") {
    body();
} else if (part == "partition") {
    // Moved down to the build plate, LED beds facing up.
    translate([0, 0, -partition_z0]) partition();
} else if (part == "face") {
    face();
} else if (part == "fittest") {
    fittest();
} else if (part == "swatch") {
    swatch();
} else {
    assert(false, "Unknown part. Use body, partition, face, swatch or fittest.");
}
