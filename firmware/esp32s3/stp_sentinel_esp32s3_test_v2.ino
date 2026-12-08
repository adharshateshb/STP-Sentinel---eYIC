#include <DHT.h>

/*
  STP SENTINEL - ESP32-S3 SENSOR TEST FIRMWARE

  Current wiring:
    DHT11 DATA       -> GPIO 4
    Sound sensor AO  -> GPIO 5
    Green LED        -> GPIO 6
    Yellow LED       -> GPIO 7
    Red LED          -> GPIO 15

  Sends one JSON object per sample for STP Sentinel Command Centre V3.

  This sketch reads only DHT11 + sound sensor.
  Pressure, voltage, current and vibration are not connected yet.
*/

// ---------------- SENSOR PINS ----------------
#define DHT_PIN       4
#define DHT_TYPE      DHT11
#define SOUND_PIN     5

// ---------------- LED PINS ----------------
#define GREEN_LED     6
#define YELLOW_LED    7
#define RED_LED       15

// ---------------- TIMING ----------------
const unsigned long SAMPLE_INTERVAL_MS = 2500;
const unsigned long SOUND_WINDOW_MS = 100;

// Provisional sound ADC peak-to-peak thresholds.
// Calibrate these from actual readings.
const int SOUND_WARNING = 500;
const int SOUND_ALERT = 1000;

DHT dht(DHT_PIN, DHT_TYPE);
unsigned long lastSampleTime = 0;

// Measure analogue sound variation over a short time window.
int readSoundPeakToPeak() {
  int minimumReading = 4095;
  int maximumReading = 0;
  unsigned long startTime = millis();

  while (millis() - startTime < SOUND_WINDOW_MS) {
    int reading = analogRead(SOUND_PIN);

    if (reading < minimumReading) minimumReading = reading;
    if (reading > maximumReading) maximumReading = reading;
  }

  return maximumReading - minimumReading;
}

// LEDs indicate sound-level thresholds only.
// They do not represent confirmed STP faults or DHT health.
const char* updateSoundLEDs(int soundLevel) {
  digitalWrite(GREEN_LED, LOW);
  digitalWrite(YELLOW_LED, LOW);
  digitalWrite(RED_LED, LOW);

  if (soundLevel < SOUND_WARNING) {
    digitalWrite(GREEN_LED, HIGH);
    return "GREEN";
  }

  if (soundLevel < SOUND_ALERT) {
    digitalWrite(YELLOW_LED, HIGH);
    return "YELLOW";
  }

  digitalWrite(RED_LED, HIGH);
  return "RED";
}

// Emit JSON compatible with the STP Sentinel V3 dashboard.
// Failed DHT readings are sent as null, not as fabricated numbers.
void printJsonSample(bool dhtOK, float temperature,
                     float humidity, int soundLevel,
                     const char* ledState) {
  Serial.print("{");

  Serial.print("\"temperature_c\":");
  if (dhtOK) Serial.print(temperature, 1);
  else Serial.print("null");

  Serial.print(",\"humidity_pct\":");
  if (dhtOK) Serial.print(humidity, 1);
  else Serial.print("null");

  Serial.print(",\"sound_adc_pp\":");
  Serial.print(soundLevel);

  Serial.print(",\"dht_ok\":");
  Serial.print(dhtOK ? "true" : "false");

  Serial.print(",\"led_state\":\"");
  Serial.print(ledState);
  Serial.println("\"}");
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);  // ESP32-S3 ADC: 0-4095

  pinMode(SOUND_PIN, INPUT);

  pinMode(GREEN_LED, OUTPUT);
  pinMode(YELLOW_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);

  digitalWrite(GREEN_LED, LOW);
  digitalWrite(YELLOW_LED, LOW);
  digitalWrite(RED_LED, LOW);

  dht.begin();

  Serial.println();
  Serial.println("========================================");
  Serial.println("             STP SENTINEL");
  Serial.println("          ESP32-S3 SENSOR TEST");
  Serial.println("========================================");
  Serial.println("DHT11 DATA       : GPIO 4");
  Serial.println("SOUND SENSOR AO  : GPIO 5");
  Serial.println("GREEN LED        : GPIO 6");
  Serial.println("YELLOW LED       : GPIO 7");
  Serial.println("RED LED          : GPIO 15");
  Serial.println("SERIAL BAUD      : 115200");
  Serial.println("JSON DATA STREAM : ENABLED");
  Serial.println("----------------------------------------");

  delay(2000);
  lastSampleTime = millis() - SAMPLE_INTERVAL_MS;
}

void loop() {
  unsigned long now = millis();

  if (now - lastSampleTime >= SAMPLE_INTERVAL_MS) {
    lastSampleTime = now;

    float humidity = dht.readHumidity();
    float temperature = dht.readTemperature();
    bool dhtOK = !isnan(temperature) && !isnan(humidity);

    int soundLevel = readSoundPeakToPeak();
    const char* ledState = updateSoundLEDs(soundLevel);

    if (!dhtOK) {
      Serial.println(
        "DHT_ERROR: Check sensor type, pin order, DATA wire, VCC and GND."
      );
    }

    printJsonSample(dhtOK, temperature, humidity, soundLevel, ledState);
  }
}