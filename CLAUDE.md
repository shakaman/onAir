# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A two-file IoT project that lights up a USB "ON AIR" sign when the Mac camera is active.

- `esp32.ino` - Arduino firmware for an ESP32 microcontroller (C++)
- `webcam.py` - macOS daemon that watches camera state and drives the ESP32 (Python 3, stdlib only)

## Running

```bash
python3 webcam.py
```

No dependencies to install. Requires macOS (uses the native `log` CLI).

## Architecture

**Data flow:** macOS `log stream` -> `webcam.py` -> HTTP POST to ESP32 -> GPIO relay -> USB sign.

**ESP32 HTTP API** (served at `http://esp32-webcam.local/`):
- `GET /` - returns `"idle"` or `"on-air"`
- `POST /on` - fades sign in via PWM (LEDC, 1 kHz, 8-bit, duration set by `FADE_MS`)
- `POST /off` - cuts sign off immediately

**webcam.py** subscribes to `com.apple.cameracapture` log events and sends POST requests only on state transitions (deduped via `last_state`).

**Wi-Fi resilience:** the ESP32 uses `WiFi.setAutoReconnect(true)` plus a `ARDUINO_EVENT_WIFI_STA_DISCONNECTED` event handler that calls `WiFi.reconnect()`. mDNS is restarted in the `ARDUINO_EVENT_WIFI_STA_GOT_IP` handler so `esp32-webcam.local` resolves again after a reconnect.

## Configuration

`esp32.ino` - set `WIFI_SSID`, `WIFI_PASS`, and `API_KEY` before flashing. `RELAY_ACTIVE_HIGH` controls polarity. `FADE_MS` controls fade-in duration.

`webcam.py` - `ESP_HOST`, `ESP_PORT`, `REQUEST_TIMEOUT`, and `API_KEY` constants at the top of the file. `API_KEY` must match the value in `esp32.ino`.

## Flashing the ESP32

Upload `esp32.ino` via Arduino IDE with the ESP32 board package installed. On first boot the relay blinks once (200ms self-test).
