// All dimensions are in millimeters.
// Coordinates: x along the length, y along the height, both centered on 0.
// z runs from 0 (outer back) to depth (outer front).

// Outer box.
box_l = 150;
box_h = 55;
depth = 40;
corner_r = 9;
wall = 2.4;
back_wall = 2.4;

// Face plate: a white base layer plus a red overlay with the letters cut out.
face_t = 1.0;
face_base_t = 0.6;
face_overlay_t = 0.4;
face_ledge = 1.2;
fit = 0.2;

// Face plate outline: the rebate opening minus the fit gap.
face_w = box_l - 2 * (wall - face_ledge) - fit;
face_h = box_h - 2 * (wall - face_ledge) - fit;
face_r = corner_r - (wall - face_ledge) - fit / 2;

// Internal layout along z.
chamber_depth = 18;
partition_t = 2.4;

// ESP32-S3 DevKitC-1 envelope. Confirm these with calipers.
board_l = 69.4;
board_w = 25.5;
board_h = 14;
board_clear = 1;

// LED strips.
strip_w = 8;
strip_l = 130;
strip_y = 12;
bed_depth = 0.6;
wire_x = -65;

// Cutouts. The USB-C opening is on the right end wall, the switch and button on the back wall.
usb_w = 10;
usb_h = 4;
usb_z = back_wall + 4;
switch_w = 9;
switch_h = 4.6;
switch_x = box_l / 2 - 22;
button_d = 6.2;
button_x = -(box_l / 2 - 15);

// Positions inside the electronics compartment.
board_cx = -20;
board_cy = 0;
post_x = 60;
post_y = 21;

$fn = 48;

// Lettering.
font = "Liberation Sans:style=Bold";
text_margin = 6;
// OpenSCAD cannot center the ink of a text, which sits about 0.4 mm off-center in the default font.
// The text is made this much narrower per side so the margin holds anyway.
text_slack = 1;

// Derived values.
electronics_depth = depth - back_wall - partition_t - chamber_depth - face_t;
partition_z0 = back_wall + electronics_depth;
chamber_z0 = partition_z0 + partition_t;
face_z0 = depth - face_t;

// Build-time checks.
assert(board_h + board_clear <= electronics_depth, "Board does not fit the electronics compartment.");
assert(board_l + 2 * board_clear <= box_l - 2 * wall, "Board is longer than the cavity.");
assert(wall >= 2.0, "Walls must be at least 2.0 mm so the black body blocks light.");
assert(face_ledge >= 1.0, "The face must overlap the ledge by at least 1.0 mm.");
assert(abs(face_base_t + face_overlay_t - face_t) < 1e-9, "Face layers must add up to face_t.");
