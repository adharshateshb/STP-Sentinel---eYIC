# STP Sentinel — Proposed System Architecture

## Functional blocks

```text
      AIR PUMP / BLOWER
              |
         AIR PIPELINE
              |
      PRESSURE MEASUREMENT
              |
   RESTRICTION / LEAK TEST POINTS
              |
        DIFFUSER / TANK

Electrical / mechanical measurements:
  Supply voltage  ─┐
  Motor current   ─┼──> ESP32-S3 sensor acquisition
  Vibration       ─┤
  Pressure        ─┘
                         |
                    USB / Wi-Fi
                         |
                    Raspberry Pi 4
                         |
             Processing / Logging / UI
                         |
                  STP Sentinel Dashboard
```

This is a conceptual block-level view, not a final electrical wiring diagram.

## Current implementation

The existing ESP32-S3 firmware currently reads:
- DHT11 temperature
- DHT11 relative humidity
- Analogue sound variation

The dashboard can read these values from a USB serial JSON stream.

## Planned expansion

Additional measurement channels are planned:
- Air pressure
- Pump supply voltage (measurement method depends on AC/DC supply)
- Pump current
- Mechanical vibration using an accelerometer
- Airflow, if a suitable measurement method/sensor is selected

The ESP32-S3 is intended to perform sensor acquisition. The Raspberry Pi 4 is intended to host higher-level processing, logging and dashboard services.

## Future JSON data contract

The dashboard parser is prepared for one JSON object per line, for example:

```json
{
  "temperature_c": 28.1,
  "humidity_pct": 55.2,
  "sound_adc_pp": 240,
  "pressure_kpa": 4.3,
  "voltage_v": 12.1,
  "current_a": 0.82,
  "vibration_rms": 0.7,
  "airflow_lpm": 14.2
}
```

The values above are examples only. Future fields must not be populated with fabricated constants in live firmware.
