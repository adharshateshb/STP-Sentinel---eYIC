#include <DHT.h>

// STP Sentinel — standalone DHT11 diagnostic
// DHT11 DATA -> ESP32-S3 GPIO 4
// DHT11 VCC  -> 3V3
// DHT11 GND  -> GND

#define DHT_PIN 4
#define DHT_TYPE DHT11

DHT dht(DHT_PIN, DHT_TYPE);

void setup() {
  Serial.begin(115200);
  delay(2000);
  dht.begin();

  Serial.println("STP SENTINEL - DHT11 DIAGNOSTIC");
  Serial.println("Testing DHT11 on GPIO 4");
}

void loop() {
  const float humidity = dht.readHumidity();
  const float temperature = dht.readTemperature();

  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("DHT11 COMMUNICATION FAILED");
  } else {
    Serial.print("Temperature: ");
    Serial.print(temperature, 1);
    Serial.println(" C");

    Serial.print("Humidity: ");
    Serial.print(humidity, 1);
    Serial.println(" %");
  }

  Serial.println("------------------------");
  delay(2500);
}
