#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME680.h>
#include <HardwareSerial.h>
#include <ArduinoJson.h>

// ── PIN DEFINITIONS ──────────────────────────────────────
#define BUZZER_PIN  32
#define RELAY_1     25   // Class A
#define RELAY_2     26   // Class B
#define RELAY_3     27   // Class C
#define RELAY_4     14   // Class K

// ── PI UART PINS (matches current wiring) ────────────────
#define PI_RX_PIN   13   // ESP32 RX  <- Pi TXD (GPIO14, pin 8)
#define PI_TX_PIN   12   // ESP32 TX  -> Pi RXD (GPIO15, pin 10)

// ── THRESHOLDS ───────────────────────────────────────────
#define TEMP_THRESHOLD   60.0
#define PM25_THRESHOLD   35
#define VOC_THRESHOLD    150

// ── TIMING ───────────────────────────────────────────────
#define SENSOR_INTERVAL  2000
#define RELAY_ON_TIME    30000

// ── FORWARD DECLARATIONS ─────────────────────────────────
void sendToPi();
void relayAllOff();
void relayOn(uint8_t cls);
void buzzerOn();
void buzzerOff();
void readPMS();
void readBME();
void checkThresholds();
void processPi(String msg);
void printDebug();

// ── OBJECTS ──────────────────────────────────────────────
Adafruit_BME680 bme;
HardwareSerial pmsSerial(2);

// ── SENSOR DATA ──────────────────────────────────────────
float    temperature = 0;
float    humidity    = 0;
float    gas_res     = 0;
uint16_t voc_index   = 0;
uint16_t pm25        = 0;
uint16_t pm10        = 0;

// ── SYSTEM STATE ─────────────────────────────────────────
bool     fire_detected   = false;
uint8_t  fire_class      = 0;
bool     relay_active    = false;
uint32_t relay_start     = 0;
uint32_t last_sensor     = 0;
uint32_t last_debug      = 0;

// ── UART TO PI ───────────────────────────────────────────
String pi_rx_buffer = "";

// ── RELAY CONTROL ────────────────────────────────────────
void relayAllOff() {
  digitalWrite(RELAY_1, HIGH);
  digitalWrite(RELAY_2, HIGH);
  digitalWrite(RELAY_3, HIGH);
  digitalWrite(RELAY_4, HIGH);
  relay_active = false;
  fire_class   = 0;
}

void relayOn(uint8_t cls) {
  relayAllOff();
  switch (cls) {
    case 1: digitalWrite(RELAY_1, LOW); Serial.println("Relay: Class A"); break;
    case 2: digitalWrite(RELAY_2, LOW); Serial.println("Relay: Class B"); break;
    case 3: digitalWrite(RELAY_3, LOW); Serial.println("Relay: Class C"); break;
    case 4: digitalWrite(RELAY_4, LOW); Serial.println("Relay: Class K"); break;
  }
  relay_active = true;
  relay_start  = millis();
  fire_class   = cls;
}

// ── BUZZER ───────────────────────────────────────────────
void buzzerOn()  { digitalWrite(BUZZER_PIN, HIGH); }
void buzzerOff() { digitalWrite(BUZZER_PIN, LOW);  }

// ── READ PMS5003 ─────────────────────────────────────────
void readPMS() {
  if (pmsSerial.available() >= 32) {
    uint8_t buf[32];
    pmsSerial.readBytes(buf, 32);
    if (buf[0] == 0x42 && buf[1] == 0x4D) {
      pm25 = ((uint16_t)buf[10] << 8) | buf[11];
      pm10 = ((uint16_t)buf[14] << 8) | buf[15];
    }
  }
}

// ── READ BME688 ──────────────────────────────────────────
void readBME() {
  if (!bme.performReading()) return;
  temperature = bme.temperature;
  humidity    = bme.humidity;
  gas_res     = bme.gas_resistance / 1000.0;

  // Map gas resistance to VOC index 0-500
  if      (gas_res < 10)   voc_index = 500;
  else if (gas_res > 500)  voc_index = 0;
  else voc_index = (uint16_t)(500 - ((gas_res - 10) / 0.98));
}

// ── SEND TO PI ───────────────────────────────────────────
void sendToPi() {
  StaticJsonDocument<128> doc;
  doc["voc"]  = voc_index;
  doc["pm25"] = pm25;
  doc["temp"] = temperature;
  doc["hum"]  = humidity;
  String output;
  serializeJson(doc, output);
  output += "\n";
  Serial1.print(output);
  Serial.print("Sent to Pi: "); Serial.println(output);
}

// ── CHECK THRESHOLDS ─────────────────────────────────────
void checkThresholds() {
  uint8_t triggers = 0;
  if (temperature >= TEMP_THRESHOLD) triggers++;
  if (pm25        >= PM25_THRESHOLD) triggers++;
  if (voc_index   >= VOC_THRESHOLD)  triggers++;

  if (triggers >= 2 && !fire_detected) {
    fire_detected = true;
    buzzerOn();
    Serial.println("ALERT: Fire detected by sensors!");
    sendToPi();
  }
}

// ── PROCESS PI RESPONSE ──────────────────────────────────
void processPi(String msg) {
  msg.trim();
  Serial.print("Pi says: "); Serial.println(msg);
  if      (msg == "CLASS_A") relayOn(1);
  else if (msg == "CLASS_B") relayOn(2);
  else if (msg == "CLASS_C") relayOn(3);
  else if (msg == "CLASS_K") relayOn(4);
  else if (msg == "NO_FIRE") {
    relayAllOff();
    buzzerOff();
    fire_detected = false;
    Serial.println("No fire confirmed — system reset");
  }
}

// ── PRINT DEBUG ──────────────────────────────────────────
void printDebug() {
  Serial.print("TEMP:"); Serial.print(temperature);
  Serial.print(" HUM:");  Serial.print(humidity);
  Serial.print(" VOC:");  Serial.print(voc_index);
  Serial.print(" PM25:"); Serial.print(pm25);
  Serial.print(" PM10:"); Serial.print(pm10);
  Serial.print(" Gas:");  Serial.print(gas_res); Serial.print("kOhm");
  Serial.print(" Fire:"); Serial.print(fire_detected ? "YES" : "NO");
  Serial.print(" Relay:"); Serial.println(relay_active ? "ON" : "OFF");
}

// ══════════════════════════════════════════════════════════
// SETUP
// ══════════════════════════════════════════════════════════
void setup() {
  Serial.begin(115200);
  Serial1.begin(115200, SERIAL_8N1, PI_RX_PIN, PI_TX_PIN); // Pi UART: RX=GPIO13, TX=GPIO12

  // GPIO init
  pinMode(BUZZER_PIN, OUTPUT); buzzerOff();
  pinMode(RELAY_1, OUTPUT);
  pinMode(RELAY_2, OUTPUT);
  pinMode(RELAY_3, OUTPUT);
  pinMode(RELAY_4, OUTPUT);
  relayAllOff();

  // BME688
  Wire.begin(21, 22);
  Wire.setClock(100000);

  if (!bme.begin(0x76)) {
    if (!bme.begin(0x77)) {
      Serial.println("BME688: NOT FOUND — check wiring");
    } else {
      Serial.println("BME688: OK (address 0x77)");
      bme.setTemperatureOversampling(BME680_OS_8X);
      bme.setHumidityOversampling(BME680_OS_2X);
      bme.setPressureOversampling(BME680_OS_4X);
      bme.setIIRFilterSize(BME680_FILTER_SIZE_3);
      bme.setGasHeater(320, 150);
    }
  } else {
    Serial.println("BME688: OK (address 0x76)");
    bme.setTemperatureOversampling(BME680_OS_8X);
    bme.setHumidityOversampling(BME680_OS_2X);
    bme.setPressureOversampling(BME680_OS_4X);
    bme.setIIRFilterSize(BME680_FILTER_SIZE_3);
    bme.setGasHeater(320, 150);
  }

  // PMS5003
  pmsSerial.begin(9600, SERIAL_8N1, 17, 16);
  Serial.println("PMS5003: OK");

  Serial.println("\n=== Fire Detection System ===");
  Serial.println("Monitoring started\n");
}

// ══════════════════════════════════════════════════════════
// LOOP
// ══════════════════════════════════════════════════════════
void loop() {
  uint32_t now = millis();

  // Read sensors every 2 seconds
  if (now - last_sensor >= SENSOR_INTERVAL) {
    last_sensor = now;
    readBME();
    readPMS();
    checkThresholds();
    sendToPi();
  }

  // Auto turn off relay after 30 seconds
  if (relay_active && (now - relay_start >= RELAY_ON_TIME)) {
    relayAllOff();
    buzzerOff();
    fire_detected = false;
    Serial.println("Relay auto OFF — 30 second timeout");
  }

  // Read Pi UART response
  while (Serial1.available()) {
    char c = Serial1.read();
    if (c == '\n') {
      processPi(pi_rx_buffer);
      pi_rx_buffer = "";
    } else {
      pi_rx_buffer += c;
    }
  }

  // Debug every 5 seconds
  if (now - last_debug >= 5000) {
    last_debug = now;
    printDebug();
  }
}
