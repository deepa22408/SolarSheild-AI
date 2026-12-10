/*
  SolarShield AI 3.0
  ESP32 + LDR Light Sensor
  INA219 is not used in this firmware.

  LDR connections:
    VCC -> ESP32 3.3V
    GND -> ESP32 GND
    AO  -> GPIO34

  Backend:
    Flask API on port 5000
*/

#include <WiFi.h>
#include <HTTPClient.h>

// Configure these locally before uploading.
// Do not commit real Wi-Fi credentials or private server details.
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// Replace with the address of the computer running your Flask backend.
const char* SERVER_URL = "http://YOUR_SERVER_IP:5000/api/readings";

// Device settings
const char* DEVICE_ID = "ESP32-SOLAR-01";
const char* PANEL_ID = "PANEL-01";
const char* FIRMWARE_VERSION = "3.0.0";

// Sensor settings
const int LDR_PIN = 34;
const unsigned long SAMPLE_INTERVAL = 3000;
unsigned long lastSample = 0;

void connectWiFi() {
  Serial.println();
  Serial.print("[WiFi] Connecting to ");
  Serial.println(WIFI_SSID);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }

  Serial.println();
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("[WiFi] Connected!");
    Serial.print("[WiFi] ESP32 IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("[WiFi] Connection failed!");
  }
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println();
  Serial.println("================================");
  Serial.println("   SolarShield AI 3.0 ESP32");
  Serial.println("================================");
  Serial.println("[Hardware] ESP32 + LDR");
  Serial.println("[INA219] Not used");

  analogReadResolution(12);
  pinMode(LDR_PIN, INPUT);
  connectWiFi();
}

int readLDR() {
  long total = 0;
  for (int i = 0; i < 8; i++) {
    total += analogRead(LDR_PIN);
    delay(5);
  }

  int reading = total / 8;
  return constrain(reading, 0, 4095);
}

void sendTelemetry(int lightValue) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("[HTTP] WiFi disconnected!");
    return;
  }

  HTTPClient http;
  http.begin(SERVER_URL);
  http.addHeader("Content-Type", "application/json");
  http.setTimeout(5000);

  String payload = "{";
  payload += "\"device_id\":\"";
  payload += DEVICE_ID;
  payload += "\",";
  payload += "\"panel_id\":\"";
  payload += PANEL_ID;
  payload += "\",";
  payload += "\"light_intensity\":";
  payload += String(lightValue);
  payload += ",";
  payload += "\"voltage\":0,";
  payload += "\"current\":0,";
  payload += "\"power\":0,";
  payload += "\"voltage_available\":false,";
  payload += "\"current_available\":false,";
  payload += "\"sensor_status\":\"LDR_ONLY\",";
  payload += "\"mode\":\"hardware_ldr_only\",";
  payload += "\"firmware_version\":\"";
  payload += FIRMWARE_VERSION;
  payload += "\",";
  payload += "\"uptime_ms\":";
  payload += String(millis());
  payload += "}";

  Serial.println();
  Serial.println("[Telemetry]");
  Serial.println(payload);

  int responseCode = http.POST(payload);
  if (responseCode > 0) {
    Serial.print("[HTTP] POST Status: ");
    Serial.println(responseCode);
    String response = http.getString();
    Serial.print("[HTTP] Response: ");
    Serial.println(response);
  } else {
    Serial.print("[HTTP] POST Failed: ");
    Serial.println(http.errorToString(responseCode));
  }

  http.end();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("[WiFi] Reconnecting...");
    connectWiFi();
  }

  unsigned long currentTime = millis();
  if (currentTime - lastSample >= SAMPLE_INTERVAL) {
    lastSample = currentTime;
    int lightValue = readLDR();

    Serial.print("[LDR] Light ADC: ");
    Serial.println(lightValue);

    sendTelemetry(lightValue);
  }

  delay(50);
}
