# ESP32-S3 Test Circuit — Pin Map

This table transcribes the pin assignments provided for the current breadboard circuit.

| Part | Signal | ESP32-S3 connection |
|---|---|---|
| DHT11 module | VCC | 3V3 |
| DHT11 module | DATA | GPIO 4 |
| DHT11 module | GND | GND |
| Analogue sound module | VCC | 3V3 (as shown in the user's circuit plan; verify module supply requirement) |
| Analogue sound module | GND | GND |
| Analogue sound module | AO | GPIO 5 |
| Green LED | Anode through series resistor | GPIO 6 |
| Yellow LED | Anode through series resistor | GPIO 7 |
| Red LED | Anode through series resistor | GPIO 15 |
| All LEDs | Cathode | GND |

The initial wiring table specified 1 kΩ LED resistors. Use one series resistor per LED. Confirm actual LED polarity and board silk-screen labels before powering.

## Firmware behaviour

- DHT11 is read periodically.
- Sound signal peak-to-peak ADC variation is sampled over a short window.
- The three LEDs indicate provisional sound ADC ranges:
  - Green: below 500
  - Yellow: 500–999
  - Red: 1000 or greater

These thresholds are demonstration defaults and require calibration against collected baseline data. They are not validated STP fault thresholds.

## Current diagnostic note

The DHT11 module's power indicator being on does not prove successful data communication. Confirm its `VCC`, `DATA/S`, and `GND` markings and continuity to 3V3, GPIO 4, and GND respectively. Some breakout boards include a pull-up resistor; a bare DHT sensor generally requires an external DATA pull-up.

The sound channel is an acoustic sensor reading, not an accelerometer measurement.
