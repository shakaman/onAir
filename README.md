# onair

Automatically lights up a USB "ON AIR" sign when your Mac's camera is active.

An ESP32 controls a relay via HTTP. A Python daemon on macOS watches the camera state and POSTs to the ESP32 when it changes.

## Hardware

- ESP32 development board
- N-channel logic-level MOSFET (e.g. IRLZ44N)
- USB "ON AIR" sign

**Wiring (active-HIGH MOSFET):**

```
ESP32 3V3/5V -> sign VCC
ESP32 GND    -> MOSFET source, sign GND
ESP32 GPIO 5 -> MOSFET gate (via 100R resistor)
MOSFET drain -> sign GND rail
```

A relay can also be used but cannot fade - it will switch instantly.

## Setup

### ESP32

1. Open `esp32.ino` in the Arduino IDE with the ESP32 board package installed.
2. Set `WIFI_SSID` and `WIFI_PASS` to your network credentials.
3. Set `API_KEY` to a secret string of your choice.
4. If your output is active-LOW, set `RELAY_ACTIVE_HIGH = false`.
5. Adjust `FADE_MS` to control how long the sign takes to fade in (default: 600 ms).
6. Flash to the board. On first boot the sign blinks once as a wiring self-test.

The ESP32 advertises itself as `esp32-webcam.local` via mDNS and serves a small HTTP API on port 80. It reconnects to Wi-Fi automatically if the connection drops, and restarts mDNS once the IP is re-acquired.

| Method | Path  | Effect              |
|--------|-------|---------------------|
| GET    | /     | Returns `idle` or `on-air` |
| POST   | /on   | Energises relay (sign on) |
| POST   | /off  | Releases relay (sign off) |

### macOS daemon

No dependencies beyond the Python 3 stdlib.

```bash
python3 webcam.py
```

Set `API_KEY` in `webcam.py` to the same value as in `esp32.ino`, then run the script. It streams macOS camera capture notifications via the `log` CLI and POSTs to the ESP32 whenever the camera turns on or off. Press Ctrl-C to quit.
