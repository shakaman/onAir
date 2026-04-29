/*
 * esp32_webcam_light.ino
 *
 * ESP32 that controls a USB "ON AIR" sign via a MOSFET (or relay)
 * whenever the Mac camera state changes. The sign fades in via PWM on
 * the ON command and cuts off instantly on OFF.
 *
 * Exposes three HTTP endpoints on http://esp32-webcam.local/
 *   GET  /      -> plain-text status ("idle" or "on-air")
 *   POST /on    -> fade sign in
 *   POST /off   -> cut sign off
 *
 * Wiring (N-channel MOSFET, logic-level, active-HIGH):
 *   ESP32 3V3 or 5V -> sign VCC
 *   ESP32 GND       -> MOSFET source, sign GND
 *   ESP32 GPIO 5    -> MOSFET gate (via 100R resistor)
 *   MOSFET drain    -> sign GND rail
 *
 * For an active-LOW output (e.g. some relay modules), set
 * RELAY_ACTIVE_HIGH to false below.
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

static const uint8_t  PWM_CHANNEL = 0;
static const uint32_t PWM_FREQ_HZ = 1000;
static const uint8_t  PWM_BITS    = 8;           // duty range: 0-255
static const uint32_t FADE_MS     = 600;

// --- WiFi events ---------------------------------------------------------

void onWifiGotIP(WiFiEvent_t event, WiFiEventInfo_t info) {
  Serial.printf("WiFi connected. IP = %s\n", WiFi.localIP().toString().c_str());
  if (MDNS.begin(HOSTNAME)) {
    MDNS.addService("http", "tcp", 80);
  }
}

void onWifiDisconnect(WiFiEvent_t event, WiFiEventInfo_t info) {
  Serial.println("WiFi lost, reconnecting...");
  WiFi.reconnect();
}

// --- State ---------------------------------------------------------------

WebServer server(80);
bool onAir = false;

// --- Helpers -------------------------------------------------------------

// Write a brightness level (0=off, 255=full), honouring output polarity.
void setDuty(uint8_t level) {
  ledcWrite(PWM_CHANNEL, RELAY_ACTIVE_HIGH ? level : (255 - level));
}

void fadeIn() {
  for (int i = 0; i <= 255; i++) {
    setDuty((uint8_t)i);
    delay(FADE_MS / 255);
  }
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
  server.send(200, "text/plain", "on");
  Serial.println("Camera ON -> fading in");
  fadeIn();
}

void handleOff() {
  if (!authorized()) { server.send(403, "text/plain", "forbidden"); return; }
  onAir = false;
  setDuty(0);
  server.send(200, "text/plain", "off");
  Serial.println("Camera OFF -> sign dark");
}

// --- Setup / loop --------------------------------------------------------

void setup() {
  Serial.begin(115200);
  delay(200);

  ledcSetup(PWM_CHANNEL, PWM_FREQ_HZ, PWM_BITS);
  ledcAttachPin(RELAY_PIN, PWM_CHANNEL);
  setDuty(0);  // start off

  WiFi.onEvent(onWifiGotIP,      ARDUINO_EVENT_WIFI_STA_GOT_IP);
  WiFi.onEvent(onWifiDisconnect, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);

  WiFi.mode(WIFI_STA);
  WiFi.setHostname(HOSTNAME);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASS);

  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(300);
    Serial.print(".");
  }
  Serial.println();

  const char* collected[] = { "X-API-Key" };
  server.collectHeaders(collected, 1);

  server.on("/",    HTTP_GET,  handleRoot);
  server.on("/on",  HTTP_POST, handleOn);
  server.on("/off", HTTP_POST, handleOff);
  server.on("/on",  HTTP_GET,  handleOn);   // allow curl testing without -X POST
  server.on("/off", HTTP_GET,  handleOff);
  server.begin();

  // Quick self-test: blip the sign for 200ms so you can see wiring is alive.
  setDuty(255);
  delay(200);
  setDuty(0);
}

void loop() {
  server.handleClient();
}
