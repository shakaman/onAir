# ON AIR enclosure - design

## Intent

Build a self-contained, 3D-printed "ON AIR" desk sign that lights up when the Mac camera is active. It replaces the bought USB sign that the current hardware setup passes power through: the printed box holds its own light, the ESP32 and the MOSFET, and is driven by the existing firmware (`onair.ino`) and macOS daemon (`webcam.py`).

The reference is a photo of a commercial desk sign: a small, rounded, rectangular box, with a red face and white "ON AIR" lettering that glows when lit. The owner wants something that looks like that sitting on a desk.

The why: the owner wants a nicer, fully owned object instead of an inline adapter box hanging off a bought sign, and wants to print it on their own printer.

## Goals

- A box that looks like the reference photo: rounded rectangular body, red face, white bold "ON AIR" lettering, lit from behind.
- Outer size about 150 x 55 mm on the face, about 40 mm deep.
- Black body (opaque, no visible light leaks), red and white face.
- Even light across the face, with no visible LED hot spots.
- Printable on a Bambu Lab P2S, with bought filament.
- Runs the existing firmware unchanged (GPIO 18 drives the MOSFET gate, GPIO 4 is the reset button, 600 ms fade).
- Single USB-C power cable, entering from the side (short end) of the box.
- Reset button reachable without opening the box.
- Physical power switch that cuts all power to the box (ESP32 and LEDs), reachable without opening the box.
- Parametric source (dimensions in variables) so the size can be adjusted after a test print.

## Non-goals

- No firmware or daemon changes.
- No battery, no wall mount, no outdoor or water resistance.
- No multi-color body.
- No custom PCB. Wiring stays on a small perfboard or point-to-point.

## Anti-goals (failure even if it technically works)

- Visible bright spots or stripes behind the face.
- Light leaking through the black walls or around the face edge.
- The ESP32 or wiring visible through the face.
- Electronics that can only be reached by destroying the box (glue only).
- A face where the white letters are dim or pink, or the red looks brown.

## Constraints

- Printer: Bambu Lab P2S. The part set must fit its build plate comfortably.
- Board: ESP32-S3 DevKitC-1 N16R8, roughly 69 x 26 mm (the owner should confirm with calipers; the model reads the board size from variables). It has two USB-C ports on one short end. With the power switch, external power enters through a separate USB-C breakout and feeds the board 5 V pin, so the board own USB-C ports stay inside the box and are used only for flashing (the box must be opened to reflash; the firmware has no OTA update).
- MOSFET: logic-level N-channel as in the README (for example IRLZ44N), low-side switch, 10 kOhm pulldown on the gate. Wiring as in `mosfet_low_side_switch_wiring.svg`.
- Reset button: momentary push button between GPIO 4 and GND.
- Power switch: in series with the 5 V (VBUS) line coming from the USB-C input, before the board and the LEDs. It is a hardware cut only; no firmware involvement.
- Light: two 5 V white COB LED strips, about 8 mm wide, about 130 mm each, non-addressable (+5 V and GND only). Total draw is about 0.4 A (typical COB strips draw 1 to 1.5 A per meter). Power comes from the USB-C input.
- Filament: black for the body; white and red for the face. The owner buys them.

## Decided by the owner

- Whole box is printed, including its own light.
- Target size about 150 x 55 mm.
- ESP32-S3 DevKitC-1 N16R8 stays; USB port moves to the side.
- Body is black.
- Bambu Lab P2S.
- Output is code-based CAD (OpenSCAD proposed by me, owner did not object).
- A physical on/off power switch cuts power to the whole box (confirmed to mean power, not a manual light toggle).

## My calls (owner has not confirmed these)

- Depth about 40 mm: roughly 20 mm light chamber, 20 mm electronics compartment, separated by a partition.
- LEDs: two white COB strips glued to the partition, facing the face. White (cool, about 6000 K) so the lettering stays white through the red.
- Face: a two-layer plate. A white base layer, then a red layer with the letters cut out. Letters show white light (white layer only); the background shows red (white plus red). This needs only one filament change at a set layer height, so it works with or without an AMS. Total face thickness about 0.8 to 1.2 mm, to be tuned with a test swatch.
- Lettering: a bold sans font such as Arial Black or Helvetica Bold, filling the face width with a small margin.
- Parts: body (open at the front), partition with LED bed, face plate. The face is held in a rebate at the front.
- Serviceable: the partition and electronics are held with small screws or friction and standoffs, not glue. Face may be glued.
- Corner radius about 8 to 10 mm on the outside, to match the photo.
- Port and button placement: USB-C on the right short end; reset button on the back or the left short end.
- Power switch: a small panel-mount slide switch (about 8 x 4 mm body, rated for at least 1 A at 5 V) on the back wall near the USB-C end. Wired between the USB-C VBUS and the board 5 V input. The USB-C breakout used to bring VBUS and GND to the switch is up to the builder (a small USB-C breakout board with screw or solder pads).
- Orientation: the box stands on its long bottom edge with the face vertical, facing the user. Flat feet on the bottom (no tilt). Rubber feet optional.
- Power path: LEDs are fed from the 5 V rail of the board (USB VBUS), switched on the ground side by the MOSFET, as in the existing wiring.

## Left to the builder

- Wall thickness, tolerances, rebate depth, screw or insert choice, standoffs for the board and perfboard.
- Exact LED strip mounting and the gap between strips and face for even light. Diffusion can be improved with a thicker white base or a printed diffuser layer.
- Cable strain relief at the USB-C port.
- Print orientation, split of parts, and print settings notes (layer height for the face, color-change layer).
- Tooling. OpenSCAD is not installed on this machine yet (`brew install --cask openscad`). CadQuery is an acceptable alternative if the owner prefers Python.

## Deliverables

- Parametric source file(s) in the repository (for example under `enclosure/`).
- Exported STL (or 3MF with the color change) for each part: body, partition, face.
- A short section in the README: bill of materials, print settings, assembly order, and wiring inside the box.
- A face test swatch (small flat plate at the chosen thickness) to check how the red and white glow before printing the full face.

## Open risks

- Light transmission through red and white PLA depends on the specific filaments and thickness. The test swatch exists to settle this before printing the full face.
- If the DevKitC-1 board or its USB-C ports are larger or placed differently than assumed, the electronics compartment dimensions change. The board size is a variable.
