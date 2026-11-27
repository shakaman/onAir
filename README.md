# onair

Automatically lights up a USB "ON AIR" sign when your Mac's camera is active.

An ESP32 controls a relay via HTTP. A Python daemon on macOS watches the camera state and POSTs to the ESP32 when it changes.

## Hardware

- ESP32 development board
- N-channel logic-level MOSFET (e.g. IRLZ44N)
- Momentary push button (normally open)
- USB "ON AIR" sign

![Wiring diagram](mosfet_low_side_switch_wiring.svg)

The MOSFET is wired as a low-side switch: VBUS passes through unchanged, and the GND wire is interrupted by the MOSFET. A 10 kΩ pulldown on the gate keeps the sign off when the GPIO is floating.

```
USB-A VBUS  -> USB-C VBUS (pass through)
USB-A GND   -> MOSFET source, ESP32 GND
MOSFET drain -> USB-C GND
ESP32 GPIO 18 -> MOSFET gate + 10kΩ pulldown to GND
```

A relay can also be used but cannot fade - it will switch instantly.

## Setup

### ESP32

1. Open `esp32.ino` in the Arduino IDE with the ESP32 board package installed.
2. If your output is active-LOW, set `RELAY_ACTIVE_HIGH = false`.
3. Adjust `FADE_MS` to control how long the sign takes to fade in (default: 600 ms).
4. Flash to the board.

On first boot the ESP32 starts a Wi-Fi access point named `onair-setup`. Connect to it - your device should show a captive portal prompt automatically, or open `http://192.168.4.1/` manually. Enter your Wi-Fi SSID, password, API key, and optionally a custom hostname (default: `esp32-webcam`), then tap Save. The device reboots and connects to your network.

To reconfigure, either send `POST /reset` with the correct `X-API-Key` header, or hold the reset button (GPIO 4) for 3 seconds while powering on. Wire the button between GPIO 4 and GND - no external resistor needed, the internal pull-up is used. Both clear saved credentials and reboot into portal mode.

Once on the network, the ESP32 advertises itself as `esp32-webcam.local` via mDNS and reconnects automatically if the connection drops.

| Method | Path   | Effect |
|--------|--------|--------|
| GET    | /      | Returns `idle` or `on-air` |
| POST   | /on    | Fades sign in |
| POST   | /off   | Cuts sign off |
| POST   | /reset | Clears credentials, reboots into portal |

### macOS daemon

Set `API_KEY` in `webcam.py` to the same value entered in the captive portal.

**Run once manually:**

```bash
python3 webcam.py
```

**Install as a login service** (starts automatically, restarts on crash):

```bash
sed "s|__REPO_DIR__|$(pwd)|g" com.onair.webcam.plist \
  > ~/Library/LaunchAgents/com.onair.webcam.plist
launchctl load ~/Library/LaunchAgents/com.onair.webcam.plist
```

Logs are written to `/tmp/onair.log` and `/tmp/onair.err`.

To uninstall:

```bash
launchctl unload ~/Library/LaunchAgents/com.onair.webcam.plist
rm ~/Library/LaunchAgents/com.onair.webcam.plist
```

## Enclosure

A 3D-printed ON AIR sign with its own light, built around an ESP32-S3 DevKitC-1. The source is parametric OpenSCAD in `hardware/`; every dimension lives in `hardware/params.scad`. The design is in `docs/superpowers/specs/2026-11-04-onair-enclosure-design.md`.

![3D render of the enclosure](hardware/images/enclosure.png)

Outer size is 150 x 55 x 40 mm. The firmware is unchanged. Regenerate the image with `make -C hardware image`.

### Build the files

Requires OpenSCAD (`brew install --cask openscad@snapshot`).

```bash
make -C hardware test   # checks sizes, fits and collisions
make -C hardware stl    # writes hardware/stl/*.stl
```

### Bill of materials

- ESP32-S3 DevKitC-1 N16R8
- Two 5 V white COB LED strips, 8 mm wide, cut to 130 mm (non-addressable, +5 V and GND only)
- N-channel logic-level MOSFET (for example IRLZ44N) and a 10 kOhm resistor, on a small perfboard (30 x 20 mm)
- Momentary push button, 6 mm panel mount
- Slide switch, 1 A or more, with a body of about 9 x 4 x 8 mm
- USB-C breakout board with solder or screw pads
- Two M2 self-tapping screws, about 6 mm long, for the partition
- PLA: black for the body, white and red for the face

### Parts and print settings

| File | Print | Notes |
|------|-------|-------|
| `body.stl` | Back down, open side up | Black. At least 3 walls so no light shows through. |
| `partition.stl` | LED beds up | Black. |
| `face.stl` | Front side up | White for the first 0.6 mm, then red for the last 0.4 mm. Use 0.1 or 0.2 mm layers. |
| `swatch.stl` | Front side up | Same colors as the face. Print it first and hold it over a lit LED strip. |

For the face, add a color change at 0.6 mm in the slicer (white, then red). The letters stay white because the red layer is cut away there. If the red looks brown or the white looks pink, change `face_base_t` and `face_overlay_t` in `params.scad` (they must add up to `face_t`) and export again.

Measure the board with calipers and compare with `board_l`, `board_w` and `board_h` before printing the body.

### Wiring

![Enclosure wiring diagram](hardware/images/wiring.svg)

The diagram shows connections, not physical pin positions. A dot marks joined wires.

```
USB-C breakout VBUS -> slide switch -> board 5V pin and both LED strips (+)
USB-C breakout GND  -> board GND and MOSFET source
MOSFET drain        -> both LED strips (-)
ESP32 GPIO 18       -> MOSFET gate + 10 kOhm pulldown to GND
ESP32 GPIO 4        -> push button -> GND
```

- IRLZ44N, marked face toward you and legs down: gate, drain, source from left to right. The metal tab is connected to the drain, so keep it away from ground and other metal.
- The 10 kOhm resistor goes between the gate and ground, not in series with GPIO 18.
- On a 3-pin slide switch, the middle pin is usually the common one. Check with a multimeter in continuity mode.
- Follow the + and - marks on the LED strips.

The slide switch cuts power to the whole box. Flash the board with the external USB-C unplugged and the switch off, since the board is also powered from its 5V pin.

### Assembly order

1. Print and check the swatch.
2. Flash the firmware, then wire the board, perfboard, breakout, switch and button.
3. Fit the breakout, switch and button in the body, and the board on its pads.
4. Screw the partition on the posts, with the LED wires through its slot.
5. Stick the LED strips in the beds, then glue the face in the front rebate.
