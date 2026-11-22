/*
 * NexAlert ESP32 Wi-Fi Field Node
 * Application-layer integration with the Raspberry Pi gateway.
 * This firmware uses local Wi-Fi + HTTP. It is NOT LoRa firmware.
 *
 * Arduino IDE libraries:
 *   - Adafruit GFX Library
 *   - Adafruit SSD1306
 *   - ArduinoJson (6.x or 7.x)
 * ESP32 board package: esp32 by Espressif Systems
 */
#include <WiFi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <ArduinoJson.h>

// EDIT THESE FOUR VALUES FOR EACH BOARD.
#define WIFI_SSID       "NEXALERT"
#define WIFI_PASSWORD   "CHANGE_WIFI_PASSWORD"
#define NODE_ID         "NODE-01"
#define NODE_NAME       "Field Node 01"
#define NODE_TYPE       "slave"  // Use "master" only for the gateway-side controller.
#define NODE_TOKEN      "PASTE_NEXALERT_NODE_TOKEN_FROM_PI_ENV"
#define PI_BASE_URL     "http://192.168.50.1:5000"

#define OLED_SDA 21
#define OLED_SCL 22
#define OLED_ADDR 0x3C
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);
unsigned long lastHeartbeat = 0;
unsigned long lastPoll = 0;
String lastMessage = "Waiting for gateway";
String linkState = "BOOT";

String urlEncode(const String &s) {
  String out;
  const char *hex = "0123456789ABCDEF";
  for (size_t i = 0; i < s.length(); i++) {
    uint8_t c = (uint8_t)s[i];
    if (isalnum(c) || c == '-' || c == '_' || c == '.' || c == '~') out += (char)c;
    else { out += '%'; out += hex[c >> 4]; out += hex[c & 15]; }
  }
  return out;
}

void showStatus(const String &line1, const String &line2 = "", const String &line3 = "") {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0); display.println("NEXALERT FIELD NODE");
  display.drawLine(0, 11, 127, 11, SSD1306_WHITE);
  display.setCursor(0, 17); display.println(NODE_ID);
  display.setCursor(0, 29); display.println(line1.substring(0, 21));
  display.setCursor(0, 40); display.println(line2.substring(0, 21));
  display.setCursor(0, 52); display.println(line3.substring(0, 21));
  display.display();
}

bool postJson(const String &path, const String &body, String *response = nullptr) {
  if (WiFi.status() != WL_CONNECTED) return false;
  HTTPClient http;
  http.setTimeout(2500);
  http.begin(String(PI_BASE_URL) + path);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-NexAlert-Node-Token", NODE_TOKEN);
  int code = http.POST(body);
  if (response) *response = http.getString();
  http.end();
  return code >= 200 && code < 300;
}

void sendHeartbeat() {
  if (WiFi.status() != WL_CONNECTED) return;
  StaticJsonDocument<256> doc;
  doc["node_id"] = NODE_ID;
  doc["name"] = NODE_NAME;
  doc["node_type"] = NODE_TYPE;
  doc["firmware_version"] = "1.0.0-wifi";
  doc["rssi_dbm"] = WiFi.RSSI();
  doc["uptime_s"] = millis() / 1000;
  doc["ip"] = WiFi.localIP().toString();
  String body; serializeJson(doc, body);
  bool ok = postJson("/api/field-nodes/heartbeat", body);
  linkState = ok ? "ONLINE" : "API ERROR";
  showStatus(linkState, WiFi.localIP().toString(), "RSSI " + String(WiFi.RSSI()) + " dBm");
}

void pollCommands() {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  http.setTimeout(2500);
  String url = String(PI_BASE_URL) + "/api/field-nodes/commands?node_id=" + urlEncode(NODE_ID);
  http.begin(url);
  http.addHeader("X-NexAlert-Node-Token", NODE_TOKEN);
  int code = http.GET();
  String payload = http.getString();
  http.end();
  if (code != 200 || payload.length() < 2) return;

  StaticJsonDocument<2048> doc;
  if (deserializeJson(doc, payload)) return;
  for (JsonObject cmd : doc.as<JsonArray>()) {
    String commandId = cmd["command_id"] | "";
    String commandType = cmd["command_type"] | "MESSAGE";
    String content = cmd["payload"] | "";
    if (commandId.length() == 0) continue;
    lastMessage = content;
    showStatus("NEW " + commandType, content, "Acknowledging...");
    StaticJsonDocument<160> ack;
    ack["node_id"] = NODE_ID;
    String body; serializeJson(ack, body);
    postJson("/api/field-nodes/commands/" + commandId + "/ack", body);
    delay(250);
  }
}

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  showStatus("Connecting Wi-Fi", WIFI_SSID);
  unsigned long started = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - started < 20000) {
    delay(300);
  }
  if (WiFi.status() == WL_CONNECTED) {
    linkState = "WIFI CONNECTED";
    showStatus(linkState, WiFi.localIP().toString(), "Gateway " PI_BASE_URL);
  } else {
    linkState = "WIFI OFFLINE";
    showStatus(linkState, "Check SSID/password");
  }
}

void setup() {
  Serial.begin(115200);
  Wire.begin(OLED_SDA, OLED_SCL);
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println("OLED init failed; continuing headless");
  } else {
    showStatus("Starting firmware", "v1.0.0-wifi");
  }
  connectWiFi();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    linkState = "WIFI RECONNECT";
    WiFi.reconnect();
    showStatus(linkState, "Retrying gateway");
    delay(1500);
    return;
  }
  unsigned long now = millis();
  if (now - lastHeartbeat >= 8000) {
    lastHeartbeat = now;
    sendHeartbeat();
  }
  if (now - lastPoll >= 1800) {
    lastPoll = now;
    pollCommands();
  }
  delay(20);
}
