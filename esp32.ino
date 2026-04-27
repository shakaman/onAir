/*
 * esp32_webcam_light.ino
 *
 * ESP32 that power-cycles a USB "ON AIR" sign via a relay (or MOSFET)
 * whenever the Mac camera state changes.
 *
 * Exposes three HTTP endpoints on http://esp32-webcam.local/
 *   GET  /      -> plain-text status ("idle" or "on-air")
 *   POST /on    -> energise relay (sign lights up)
 *   POST /off   -> release relay (sign goes dark)
 *
 * Wiring (5V relay module, active-HIGH variant):
 *   ESP32 3V3 or 5V -> relay VCC
 *   ESP32 GND       -> relay GND
 *   ESP32 GPIO 5    -> relay IN
 *   USB VBUS (red)  -> relay COM, NO -> USB VBUS toward sign
 *   USB GND (black) -> pass through untouched
 *
 * If your relay module is ACTIVE-LOW (sign lights up when IN is LOW),
 * set RELAY_ACTIVE_HIGH to false below.
 */

#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>

// --- Config --------------------------------------------------------------

static const char* WIFI_SSID = "YOUR_WIFI_SSID";
static const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
static const char* HOSTNAME  = "esp32-webcam";   // -> esp32-webcam.local

static const uint8_t RELAY_PIN = 5;
static const bool RELAY_ACTIVE_HIGH = true;      // flip if sign toggles inverted

static const char* API_KEY = "YOUR_API_KEY";     // must match webcam.py

// --- State ---------------------------------------------------------------

WebServer server(80);
bool onAir = false;

// --- Helpers -------------------------------------------------------------

void setRelay(bool energised) {
  digitalWrite(RELAY_PIN, (energised == RELAY_ACTIVE_HIGH) ? HIGH : LOW);
}

// --- HTTP handlers -------------------------------------------------------

bool authorized() {
  return server.hasHeader("X-API-Key") && server.header("X-API-Key") == API_KEY;
}

void handleRoot() {
  if (!authorized()) { server.send(403, "text/plain", "forbidden"); return; }
  server.send(200, "text/plain", onAir ? "on-air" : "idle");
}

void handleOn() {
  if (!authorized()) { server.send(403, "text/plain", "forbidden"); return; }
  onAir = true;
  setRelay(true);
  server.send(200, "text/plain", "on");
  Serial.println("Camera ON -> sign lit");
}

void handleOff() {
  if (!authorized()) { server.send(403, "text/plain", "forbidden"); return; }
  onAir = false;
  setRelay(false);
  server.send(200, "text/plain", "off");
  Serial.println("Camera OFF -> sign dark");
}

// --- Setup / loop --------------------------------------------------------

void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(RELAY_PIN, OUTPUT);
  setRelay(false);  // start off

  WiFi.mode(WIFI_STA);
  WiFi.setHostname(HOSTNAME);
  WiFi.begin(WIFI_SSID, WIFI_PASS);

  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(300);
    Serial.print(".");
  }
  Serial.printf("\nConnected. IP = %s\n", WiFi.localIP().toString().c_str());

  if (MDNS.begin(HOSTNAME)) {
    MDNS.addService("http", "tcp", 80);
    Serial.printf("mDNS up: http://%s.local/\n", HOSTNAME);
  }

  const char* collected[] = { "X-API-Key" };
  server.collectHeaders(collected, 1);

  server.on("/",    HTTP_GET,  handleRoot);
  server.on("/on",  HTTP_POST, handleOn);
  server.on("/off", HTTP_POST, handleOff);
  server.on("/on",  HTTP_GET,  handleOn);   // allow curl testing without -X POST
  server.on("/off", HTTP_GET,  handleOff);
  server.begin();

  // Quick self-test: blip the sign for 200ms so you can see wiring is alive.
  setRelay(true);
  delay(200);
  setRelay(false);
}

void loop() {
  server.handleClient();
}
