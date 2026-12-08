# STP Sentinel — e-Yantra Innovation Challenge

**Team:** Kainotomos  
**Team ID:** eYIC#1369  
**Sprint:** Impulse Sprint 01  
**Project:** STP Sentinel

STP Sentinel is a student-developed, low-cost diagnostic and monitoring concept for aeration equipment used in small decentralised sewage treatment plants (STPs).

The project aims to investigate whether sensor measurements can provide better visibility into selected aeration-system abnormalities than simple blower ON/OFF status monitoring.

> **Current development status:** This repository contains an early ESP32-S3 sensor test firmware and a Streamlit-based dashboard with an illustrative simulation mode. It is not a completed or field-validated STP diagnostic product.

## Repository layout

```text
firmware/
  esp32s3/stp_sentinel_esp32s3_test_v2.ino
  diagnostics/dht11_diagnostic.ino
dashboard/command-centre-v3/
  stp_sentinel_dashboard.py
  requirements.txt
  README.md
docs/
  architecture.md
  hardware-status.md
  pin-map.md
  validation-plan.md
```

## Current hardware test circuit

The ESP32-S3 test circuit currently includes a DHT11 temperature/humidity module, an analogue sound sensor module, and three status LEDs. Current pin assignments are documented in `docs/pin-map.md`.

The sound sensor measures acoustic signal variation. It is **not** a substitute for an accelerometer and does not directly measure mechanical vibration.

## ESP32-S3 firmware

Open `firmware/esp32s3/stp_sentinel_esp32s3_test_v2.ino` in Arduino IDE.

Requirements:
- ESP32 board support package installed in Arduino IDE
- Adafruit DHT sensor library
- Correct ESP32-S3 board and COM port selected
- Serial Monitor at 115200 baud

The firmware emits one JSON object per sample with `temperature_c`, `humidity_pct`, `sound_adc_pp`, `dht_ok`, and `led_state`. Pressure, supply voltage, pump current, airflow and accelerometer vibration are not yet acquired by this firmware.

For DHT11-only troubleshooting, use `firmware/diagnostics/dht11_diagnostic.ino`.

## Dashboard

Open a terminal in `dashboard/command-centre-v3/`.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run:

```bash
python -m streamlit run stp_sentinel_dashboard.py
```

Open `http://localhost:8501` if the browser does not open automatically.

### Dashboard modes

- **Demo Simulation:** generates synthetic illustrative data for selected operating/fault scenarios. These values are not hardware measurements and are not a validated pump model.
- **USB Live:** reads serial data from the ESP32-S3. Close Arduino IDE Serial Monitor before connecting the dashboard to the same COM port.

The dashboard parser is prepared for future JSON fields `pressure_kpa`, `voltage_v`, `current_a`, `vibration_rms`, and `airflow_lpm`. These fields will only appear when actual sensor hardware and matching firmware are integrated.

## Safety and engineering limitations

- The current simulator uses simplified assumptions. Its output is for software demonstration and hypothesis exploration only.
- Do not present simulated results as experimental findings or measured pump performance.
- Verify every pressure sensor's exact part marking, output type, range and datasheet before wiring or purchase.
- ZMPT101B is an AC voltage sensing module; it is not suitable for a DC pump supply. A DC pump needs an appropriate DC voltage measurement circuit.
- ACS712 breakout boards may operate at 5 V. Verify and condition their analogue output before connecting it to an ESP32-S3 input.
- Never connect mains wiring to a breadboard or MCU. AC mains measurement must use appropriately rated, enclosed, fused equipment and qualified supervision.
- Keep the test tank open and unpressurised. Do not dead-head or block a pump unless the manufacturer permits the condition and suitable pressure relief is installed.

This is an early project repository. Hardware integration, calibration, fault validation and field testing remain future work. See the `docs/` directory.
