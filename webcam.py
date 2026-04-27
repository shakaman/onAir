#!/usr/bin/env python3
"""
Watch macOS camera state and notify an ESP32 light when it changes.

Usage:
    python3 webcam_light.py

Requires no external packages — only the stdlib + the `log` CLI that
ships with macOS. Run it with your laptop's user account; no sudo needed.
"""

from __future__ import annotations

import signal
import subprocess
import sys
import urllib.error
import urllib.request

# --- Config ---------------------------------------------------------------

ESP_HOST = "esp32-webcam.local"   # mDNS hostname the ESP32 advertises
ESP_PORT = 80
REQUEST_TIMEOUT = 3.0             # seconds
API_KEY  = "YOUR_API_KEY"         # must match esp32.ino

# The two notifications macOS emits when a camera session starts/stops.
# Filtering on the camera-capture subsystem keeps noise out.
CAMERA_ON_EVENT  = "AVCaptureSessionDidStartRunningNotification"
CAMERA_OFF_EVENT = "AVCaptureSessionDidStopRunningNotification"
SUBSYSTEM_FILTER = "com.apple.cameracapture"

# --- Networking -----------------------------------------------------------

def notify(state: str) -> None:
    """POST /on or /off to the ESP32. Silently survives network hiccups."""
    url = f"http://{ESP_HOST}:{ESP_PORT}/{state}"
    req = urllib.request.Request(url, method="POST", headers={"X-API-Key": API_KEY})
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            print(f"  -> {url} [{resp.status}]")
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"  -> {url} FAILED: {e}")

# --- Main loop ------------------------------------------------------------

def stream_camera_events() -> None:
    predicate = (
        f'eventMessage CONTAINS "{CAMERA_ON_EVENT}" '
        f'|| eventMessage CONTAINS "{CAMERA_OFF_EVENT}"'
    )
    cmd = ["log", "stream", "--predicate", predicate]

    print(f"Watching camera state, pushing to {ESP_HOST}. Ctrl-C to quit.")
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1,  # line-buffered
    )

    # Make Ctrl-C tear down the child process cleanly.
    def handle_sigint(*_):
        proc.terminate()
        sys.exit(0)
    signal.signal(signal.SIGINT, handle_sigint)

    assert proc.stdout is not None
    last_state: str | None = None
    for line in proc.stdout:
        if SUBSYSTEM_FILTER not in line:
            continue
        if CAMERA_ON_EVENT in line and last_state != "on":
            print("Camera ON")
            last_state = "on"
            notify("on")
        elif CAMERA_OFF_EVENT in line and last_state != "off":
            print("Camera OFF")
            last_state = "off"
            notify("off")

if __name__ == "__main__":
    stream_camera_events()
