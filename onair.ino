/*
 * onair.ino
 *
 * ESP32 that controls a USB "ON AIR" sign via a MOSFET (or relay)
 * whenever the Mac camera state changes. The sign fades in via PWM on
 * the ON command and cuts off instantly on OFF.
 *
 * On first boot, after POST /reset, or after holding the reset button on
 * GPIO 4 for 3 seconds at power-on, the device starts a Wi-Fi access point named
 * "onair-setup". Connect to it and open the captive portal (or
 * http:4.1/) to set SSID, password, and API key. Settings are
 * stored in NVS flash and survive reboots.
 *
 * Normal-mode HTTP endpoints on http://<hostname>.loca//192.168.l/ (default: onair.local)
 *   GET  /      -> plain-text status ("idle" or "on-air")
 *   POST /on    -> fade sign in
 *   POST /off   -> cut sign off
 *   POST /reset -> clear saved credentials and reboot into portal
 *
 * Wiring (N-channel MOSFET, logic-level, low-side switch):
 *   USB-A VBUS      -> USB-C VBUS (pass through)
 *   USB-A GND       -> MOSFET source, ESP32 GND
 *   MOSFET drain    -> USB-C GND
 *   ESP32 GPIO 18   -> MOSFET gate + 10kΩ pulldown to GND
 *
 * For an active-LOW output (e.g. some relay modules), set
 * RELAY_ACTIVE_HIGH to false below.
 */

#include <DNSServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <WebServer.h>
#include <WiFi.h>

// --- Config --------------------------------------------------------------

static const char*    DEFAULT_HOSTNAME   = "onair";  // used if none saved

static const uint8_t  RELAY_PIN         = 18;
static const bool     RELAY_ACTIVE_HIGH = true;   // flip if sign toggles inverted

static const uint32_t PWM_FREQ_HZ       = 1000;
static const uint8_t  PWM_BITS          = 8;      // duty range: 0-255
static const uint32_t FADE_MS           = 600;

static const uint8_t  RESET_PIN         = 4;      // external momentary button to GND
static const uint32_t RESET_HOLD_MS     = 3000;   // hold duration to trigger portal reset

// --- State ---------------------------------------------------------------

WebServer   server(80);
DNSServer   dns;
Preferences prefs;

bool   portalMode = false;
bool   onAir      = false;
String storedSSID, storedPass, storedKey, storedHostname;

// --- PWM helpers ---------------------------------------------------------

// Write a brightness level (0=off, 255=full), honouring output polarity.
void setDuty(uint8_t level) {
  ledcWrite(RELAY_PIN, RELAY_ACTIVE_HIGH ? level : (255 - level));
}

// Drive the pin fully LOW via GPIO (not LEDC) to avoid partial gate drive from
// brief LEDC pulses that occur even at duty=0 on some ESP32 silicon.
void signOff() {
  ledcDetach(RELAY_PIN);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, RELAY_ACTIVE_HIGH ? LOW : HIGH);
}

void fadeIn() {
  ledcAttach(RELAY_PIN, PWM_FREQ_HZ, PWM_BITS);
  for (int i = 0; i <= 255; i++) {
    setDuty((uint8_t)i);
    delay(FADE_MS / 255);
  }
}

// --- Auth ----------------------------------------------------------------

bool authorized() {
  return server.hasHeader("X-API-Key") && server.header("X-API-Key") == storedKey;
}

// --- Normal-mode HTTP handlers -------------------------------------------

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
  signOff();
  server.send(200, "text/plain", "off");
  Serial.println("Camera OFF -> sign dark");
}

void handleReset() {
  if (!authorized()) { server.send(403, "text/plain", "forbidden"); return; }
  prefs.begin("onair", false);
  prefs.clear();
  prefs.end();
  server.send(200, "text/plain", "cleared, restarting");
  delay(500);
  ESP.restart();
}

// --- Preferences ---------------------------------------------------------

bool loadPrefs() {
  prefs.begin("onair", true);
  storedSSID      = prefs.getString("ssid",     "");
  storedPass      = prefs.getString("pass",     "");
  storedKey       = prefs.getString("apikey",   "");
  storedHostname  = prefs.getString("hostname", DEFAULT_HOSTNAME);
  prefs.end();
  return storedSSID.length() > 0 && storedKey.length() > 0;
}

// --- Captive portal ------------------------------------------------------

String buildPortalHTML() {
  String html;
  html += "<!DOCTYPE html><html><head>"
          "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
          "<title>ON AIR Setup</title>"
          "<style>"
          "body{font-family:sans-serif;max-width:360px;margin:40px auto;padding:0 16px}"
          "input{width:100%;box-sizing:border-box;padding:8px;margin:6px 0 14px;"
          "border:1px solid #ccc;border-radius:4px}"
          "button{width:100%;padding:10px;background:#c00;color:#fff;border:none;"
          "border-radius:4px;font-size:1em;cursor:pointer}"
          "</style></head><body>"
          "<h2>ON AIR Setup</h2>"
          "<form method=\"POST\" action=\"/save\">"
          "<label>Wi-Fi SSID<br><input name=\"ssid\" required></label>"
          "<label>Password<br><input name=\"pass\" type=\"password\"></label>"
          "<label>API Key<br><input name=\"apikey\" required></label>"
          "<label>Hostname (.local)<br>"
          "<input name=\"hostname\" value=\"";
  html += storedHostname;
  html += "\"></label>"
          "<button type=\"submit\">Save &amp; Restart</button>"
          "</form></body></html>";
  return html;
}

void handlePortalSave() {
  String ssid     = server.arg("ssid");
  String pass     = server.arg("pass");
  String apikey   = server.arg("apikey");
  String hostname = server.arg("hostname");
  if (ssid.isEmpty() || apikey.isEmpty()) {
    server.send(400, "text/plain", "ssid and apikey are required");
    return;
  }
  if (hostname.isEmpty()) hostname = DEFAULT_HOSTNAME;
  prefs.begin("onair", false);
  prefs.putString("ssid",     ssid);
  prefs.putString("pass",     pass);
  prefs.putString("apikey",   apikey);
  prefs.putString("hostname", hostname);
  prefs.end();
  server.send(200, "text/html", "<p>Saved. Restarting...</p>");
  delay(1000);
  ESP.restart();
}

void startPortal() {
  portalMode = true;
  WiFi.mode(WIFI_AP);
  WiFi.softAP("onair-setup");
  Serial.printf("Portal up. Connect to 'onair-setup' -> http://%s/\n",
                WiFi.softAPIP().toString().c_str());

  dns.start(53, "*", WiFi.softAPIP());

  server.on("/save", HTTP_POST, handlePortalSave);
  server.on("/", HTTP_GET, []() {
    server.send(200, "text/html", buildPortalHTML());
  });
  // Redirect captive portal probes (iOS, Android, Windows) to the form.
  server.onNotFound([]() {
    server.sendHeader("Location", "http://192.168.4.1/");
    server.send(302, "text/plain", "");
  });
  server.begin();
}

// --- WiFi events ---------------------------------------------------------

void onWifiGotIP(WiFiEvent_t event, WiFiEventInfo_t info) {
  Serial.printf("WiFi connected. IP = %s\n", WiFi.localIP().toString().c_str());
  if (MDNS.begin(storedHostname.c_str())) {
    MDNS.addService("http", "tcp", 80);
    Serial.printf("mDNS up: http://%s.local/\n", storedHostname.c_str());
  }
}

void onWifiDisconnect(WiFiEvent_t event, WiFiEventInfo_t info) {
  Serial.println("WiFi lost, reconnecting...");
  WiFi.reconnect();
}

// --- Setup / loop --------------------------------------------------------

void setup() {
  Serial.begin(115200);
  delay(200);

  signOff();

  pinMode(RESET_PIN, INPUT_PULLUP);
  if (digitalRead(RESET_PIN) == LOW) {
    Serial.print("Reset button held - keep holding to enter portal");
    uint32_t held = 0;
    while (held < RESET_HOLD_MS && digitalRead(RESET_PIN) == LOW) {
      delay(100);
      held += 100;
      Serial.print(".");
    }
    if (held >= RESET_HOLD_MS) {
      Serial.println("\nClearing credentials.");
      prefs.begin("onair", false);
      prefs.clear();
      prefs.end();
    } else {
      Serial.println("\nCancelled.");
    }
  }

  if (!loadPrefs()) {
    startPortal();
    return;
  }

  WiFi.onEvent(onWifiGotIP,      ARDUINO_EVENT_WIFI_STA_GOT_IP);
  WiFi.onEvent(onWifiDisconnect, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);

  WiFi.mode(WIFI_STA);
  WiFi.setHostname(storedHostname.c_str());
  WiFi.setAutoReconnect(true);
  WiFi.setSleep(false);  // disable modem sleep to reduce response latency
  WiFi.begin(storedSSID.c_str(), storedPass.c_str());

  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(300);
    Serial.print(".");
  }
  Serial.println();

  const char* collected[] = { "X-API-Key" };
  server.collectHeaders(collected, 1);

  server.on("/",      HTTP_GET,  handleRoot);
  server.on("/on",    HTTP_POST, handleOn);
  server.on("/off",   HTTP_POST, handleOff);
  server.on("/reset", HTTP_POST, handleReset);
  server.on("/on",    HTTP_GET,  handleOn);    // allow curl testing without -X POST
  server.on("/off",   HTTP_GET,  handleOff);
  server.begin();

  // Quick self-test: blip the sign for 200ms so you can see wiring is alive.
  ledcAttach(RELAY_PIN, PWM_FREQ_HZ, PWM_BITS);
  setDuty(255);
  delay(200);
  signOff();
}

void loop() {
  if (portalMode) dns.processNextRequest();
  server.handleClient();
}
