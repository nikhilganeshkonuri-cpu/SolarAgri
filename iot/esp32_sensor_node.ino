/*
 * SOLAR FARM AI — ESP32 Agrivoltaic Sensor Node Firmware (Reference Sketch)
 * Streams Soil Moisture, Soil/Ambient Temp, Humidity, pH & Solar Irradiance
 * over MQTT or HTTP REST (/api/v1/sensors/ingest).
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <HTTPClient.h>
#include <DHT.h>

const char* WIFI_SSID = "YOUR_FARM_WIFI";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
const char* MQTT_HOST = "192.168.1.50";
const int   MQTT_PORT = 1883;
const char* API_URL   = "http://192.168.1.50:8000/api/v1/sensors/ingest";

const char* NODE_ID   = "ESP32-Z1-NORTH";
const int   ZONE_ID   = 1;

#define SOIL_PIN 34
#define PH_PIN   35
#define LUX_PIN  32
#define DHT_PIN  4
#define DHT_TYPE DHT22

DHT dht(DHT_PIN, DHT_TYPE);
WiFiClient espClient;
PubSubClient mqtt(espClient);

void setup() {
  Serial.begin(115200);
  dht.begin();
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) { delay(500); }
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
}

void loop() {
  float moisture = map(analogRead(SOIL_PIN), 4095, 1400, 0, 100);
  float ph       = 6.4; // Calibrate analog pH probe voltage
  float irr      = map(analogRead(LUX_PIN), 0, 4095, 0, 1200);
  float temp     = dht.readTemperature();
  float hum      = dht.readHumidity();

  String json = String("{\"node_id\":\"") + NODE_ID +
                "\",\"zone_id\":" + ZONE_ID +
                ",\"soil_moisture_pct\":" + moisture +
                ",\"soil_temp_c\":" + (temp - 2.5) +
                ",\"ambient_temp_c\":" + temp +
                ",\"humidity_pct\":" + hum +
                ",\"soil_ph\":" + ph +
                ",\"solar_irradiance_wm2\":" + irr +
                ",\"is_simulated\":false}";

  if (mqtt.connect(NODE_ID)) {
    mqtt.publish("solarfarm/sensors/ESP32-Z1-NORTH/telemetry", json.c_str());
  }

  HTTPClient http;
  http.begin(API_URL);
  http.addHeader("Content-Type", "application/json");
  http.POST(json);
  http.end();

  delay(15000);
}
