# onair

Automatically lights up a USB "ON AIR" sign when your Mac's camera is active.

An ESP32 controls a relay via HTTP. A Python daemon on macOS watches the camera state and POSTs to the ESP32 when it changes.

## Hardware

- ESP32 development board
- USB relay module (active-HIGH or active-LOW)
- USB "ON AIR" sign

**Wiring (active-HIGH relay):**

```
ESP32 3V3/5V -> relay VCC
ESP32 GND    -> relay GND
ESP32 GPIO 5 -> relay IN
USB VBUS     -> relay COM -> relay NO -> sign VBUS
USB GND      -> sign GND (pass through)
```

## Setup

### ESP32

1. Open `esp32.ino` in the Arduino IDE with the ESP32 board package installed.
2. Set `WIFI_SSID` and `WIFI_PASS` to your network credentials.
3. Set `API_KEY` to a secret string of your choice.
4. If your relay is active-LOW, set `RELAY_ACTIVE_HIGH = false`.
5. Flash to the board. On first boot the relay blinks once as a wiring self-test.

The ESP32 advertises itself as `esp32-webcam.local` via mDNS and serves a small HTTP API on port 80:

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
