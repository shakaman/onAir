# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A two-file IoT project that lights up a USB "ON AIR" sign when the Mac camera is active.

- `onair.ino` - Arduino firmware for an ESP32 microcontroller (C++)
- `webcam.py` - macOS daemon that watches camera state and drives the ESP32 (Python 3, stdlib only)

## Running

```bash
python3 webcam.py
```

No dependencies to install. Requires macOS (uses the native `log` CLI).

## Architecture

**Data flow:** macOS `log stream` -> `webcam.py` -> HTTP POST to ESP32 -> GPIO MOSFET -> USB sign.

**ESP32 boot modes:**
- No saved credentials: starts AP `onair-setup`, runs `DNSServer` on port 53 to redirect all DNS to itself, serves a config form at `/`. Credentials (SSID, password, API key) are written to NVS via `Preferences` and the device reboots.
- Credentials present: connects as STA, serves the normal API at `onair.local`.

**ESP32 HTTP API** (normal mode, served at `http://onair.local/`):
- `GET /` - returns `"idle"` or `"on-air"`
- `POST /on` - fades sign in via PWM (LEDC, 1 kHz, 8-bit, duration set by `FADE_MS`)
- `POST /off` - cuts sign off immediately
- `POST /reset` - clears NVS credentials and reboots into portal mode

**webcam.py** subscribes to `com.apple.cameracapture` log events and sends POST requests only on state transitions (deduped via `last_state`).

**Wi-Fi resilience:** `WiFi.setAutoReconnect(true)` plus `ARDUINO_EVENT_WIFI_STA_DISCONNECTED` calls `WiFi.reconnect()`. mDNS restarts in `ARDUINO_EVENT_WIFI_STA_GOT_IP`.

## Configuration

`onair.ino` - only `RELAY_ACTIVE_HIGH` and `FADE_MS` need to be set before flashing. SSID, password, API key, and hostname are configured at runtime via the captive portal and stored in NVS (`DEFAULT_HOSTNAME` = `"onair"` is used if hostname is left blank).

`webcam.py` - `ESP_HOST`, `ESP_PORT`, `REQUEST_TIMEOUT`, and `API_KEY` constants at the top of the file. `ESP_HOST` must match the hostname configured in the portal (e.g. `myhostname.local`). `API_KEY` must match the value entered in the portal. Must run as root (via a LaunchDaemon in `/Library/LaunchDaemons/`) because `log stream` requires admin.

## Flashing the ESP32

Upload `onair.ino` via Arduino IDE with the ESP32 board package installed. On first boot the relay blinks once (200ms self-test).
