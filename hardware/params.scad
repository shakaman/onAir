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

// ELEGOO ESP32 board, 30 pins, USB-C. The outline is the PCB without the connector overhang.
board_l = 51.4;
board_w = 28.4;
board_h = 5;         // PCB and top side parts, measured 4.8.
board_clear = 10.5;  // Room under the board for the header pins and the soldered wires.
pcb_t = 1.6;

// LED strips.
strip_w = 8;
strip_l = 130;
strip_y = 12;
bed_depth = 0.6;
wire_x = -65;

// Cutouts. USB-C on the right end wall, switch on the left end wall, reset pinhole on the back wall.
usb_w = 10;
usb_h = 4;
// Outer recess so the overmold of the cable plug reaches the connector face.
usb_recess_w = 13;
usb_recess_h = 7;
usb_recess_d = 1.1;

// USB-C breakout, 6 pads and two holes beside the connector, measured with calipers.
usb_pcb_l = 16.3;
usb_pcb_w = 21.5;
usb_pcb_t = 1.4;
usb_total_h = 4.6;     // Underside of the PCB to the top of the connector.
usb_overhang = 1.6;    // Connector past the PCB edge.
usb_hole_d = 2.7;
usb_hole_pitch = 16.0; // 18.7 between the far edges of the holes.
usb_hole_inset = 2.4;  // PCB front edge to the hole centers, estimated from a photo.
usb_gap = 0.3;         // PCB front edge to the inner wall.
usb_boss_h = 4;        // Leaves room for solder under the board.
// KCD1 rocker switch. The opening is switch_w along y and switch_h along z.
// The wall is thinned from inside to switch_panel_t so the clips can snap behind it.
switch_w = 19.2;
switch_h = 13.2;
switch_panel_t = 1.3;
switch_relief = 1.5;  // Extra room for the clips at each end of the opening.
pin_hole_d = 2.0;
screw_pilot_d = 1.9;  // For M2 self-tapping screws. 1.8 printed too tight.
button_x = -(box_l / 2 - 15);
button_y = -17;  // Below the switch.

// Reset button: a 6 mm "Slim Tact" switch behind the paperclip pinhole.
// See: https://cdn-shop.adafruit.com/product-files/1489/C1779-001+datasheet.pdf
tact_l = 6.0;
tact_w = 3.5;
tact_h = 3.6;
tact_boss_h = 0.5;  // End bosses on the knob face, maximum.
tact_knob_h = 0.7;  // Knob above the case.
tact_seat = 1.0;    // Ledges that keep the knob off the back wall.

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
switch_z = back_wall + electronics_depth / 2;
usb_x1 = box_l / 2 - wall - usb_gap;  // PCB front edge.
usb_hole_x = usb_x1 - usb_hole_inset;
usb_pcb_z = back_wall + usb_boss_h;   // PCB underside.
usb_z = usb_pcb_z + usb_pcb_t + (usb_total_h - usb_pcb_t) / 2;  // Connector axis.
face_z0 = depth - face_t;

// Build-time checks.
assert(board_h + board_clear <= electronics_depth, "Board does not fit the electronics compartment.");
assert(board_l + 3 <= box_l - 2 * wall, "Board is longer than the cavity.");
assert(switch_h + 2 <= electronics_depth, "Switch does not fit the electronics compartment.");
assert(wall >= 2.0, "Walls must be at least 2.0 mm so the black body blocks light.");
assert(face_ledge >= 1.0, "The face must overlap the ledge by at least 1.0 mm.");
assert(abs(face_base_t + face_overlay_t - face_t) < 1e-9, "Face layers must add up to face_t.");
