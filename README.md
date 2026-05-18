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
