#!/usr/bin/env python3
"""
Watch macOS camera state and notify an ESP32 light when it changes.

Usage:
    python3 webcam.py

Requires no external packages — only the stdlib + the `log` CLI that
ships with macOS. Must run as root (e.g. via a LaunchDaemon) so that
`log stream` is permitted.
"""

from __future__ import annotations

import http.client
import signal
import socket
import subprocess
import sys
import threading

# Force line-buffered stdout so log lines appear immediately in launchd log files.
sys.stdout.reconfigure(line_buffering=True)

# --- Config ---------------------------------------------------------------

ESP_HOST = "onair.local"   # mDNS hostname the ESP32 advertises
ESP_PORT = 80
REQUEST_TIMEOUT = 3.0      # seconds
API_KEY  = "YOUR_API_KEY"  # must match value entered in captive portal

CAMERA_ON_EVENT  = "AVCaptureSessionDidStartRunningNotification"
CAMERA_OFF_EVENT = "running -> 0"
SUBSYSTEM_FILTER = "com.apple.cameracapture"

# --- Networking -----------------------------------------------------------

_conn: http.client.HTTPConnection | None = None
_esp_ip: str | None = None

def _resolve() -> str:
    global _esp_ip
    if _esp_ip is None:
        _esp_ip = socket.gethostbyname(ESP_HOST)
        print(f"Resolved {ESP_HOST} -> {_esp_ip}")
    return _esp_ip

def _get_conn() -> http.client.HTTPConnection:
    global _conn
    if _conn is None:
        _conn = http.client.HTTPConnection(_resolve(), ESP_PORT, timeout=REQUEST_TIMEOUT)
    return _conn

def notify(state: str) -> None:
    global _conn
    headers = {"X-API-Key": API_KEY, "Connection": "keep-alive"}
    for attempt in range(2):
        try:
            conn = _get_conn()
            conn.request("POST", f"/{state}", headers=headers)
            resp = conn.getresponse()
            resp.read()
            print(f"  -> /{state} [{resp.status}]")
            return
        except Exception as e:
            # Connection dropped - reconnect once then give up.
            print(f"  -> /{state} FAILED: {e}")
            _conn = None
            _esp_ip = None
            if attempt == 1:
                return

# --- Main loop ------------------------------------------------------------

def watch() -> None:
    predicate = (
        f'eventMessage CONTAINS "{CAMERA_ON_EVENT}" '
        f'|| eventMessage CONTAINS "running -> 0"'
    )
    cmd = ["log", "stream", "--predicate", predicate]

    print(f"Watching camera state, pushing to {ESP_HOST}. Ctrl-C to quit.")
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1,
    )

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
            threading.Thread(target=notify, args=("on",), daemon=True).start()
        elif CAMERA_OFF_EVENT in line and last_state != "off":
            print("Camera OFF")
            last_state = "off"
            threading.Thread(target=notify, args=("off",), daemon=True).start()

if __name__ == "__main__":
    watch()
