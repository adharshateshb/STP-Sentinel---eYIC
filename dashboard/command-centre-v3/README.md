STP SENTINEL COMMAND CENTRE V3
================================

FILES
- stp_sentinel_dashboard.py
- requirements.txt
- README.txt

INSTALL (Windows)
1. Extract this ZIP to a normal folder.
2. Open Command Prompt inside the extracted folder.
3. Run:
   python -m pip install -r requirements.txt

RUN
   python -m streamlit run stp_sentinel_dashboard.py

Open http://localhost:8501 if it does not open automatically.

MODES
1. Demo Simulation:
   Generate illustrative time-series for normal operation, partial/severe blockage,
   air-line leak, diffuser fouling, low supply voltage, high motor load,
   mechanical imbalance, and combined fault.
   All generated values are SYNTHETIC, not ESP32 measurements.

2. USB Live:
   Reads USB serial output from the ESP32-S3.
   The current text firmware supports temperature, humidity, and sound only.
   To send future channels, the firmware can emit one JSON object per line, e.g.:

   {"temperature_c":28.1,"humidity_pct":55.2,"sound_adc_pp":240,
    "pressure_kpa":4.3,"voltage_v":12.1,"current_a":0.82,
    "vibration_rms":0.7,"airflow_lpm":14.2}

   The dashboard parses both the current text format and the future JSON format.
   Do not send simulated values as if they were real sensor readings.

SENSOR / ELECTRICAL CAUTIONS
- The team's pressure-sensor label was given as HY710B. Confirm exact PCB
  marking and datasheet before wiring or purchase.
- HX710B + MPS20N0040D is shown only as a possible candidate combination;
  commonly sold versions are specified 0–40 kPa. Verify actual module.
- ZMPT101B is an AC voltage sensor; it is not suitable for DC pump voltage.
- For a DC pump, use a suitable DC voltage divider or dedicated DC sensing module.
- ACS712 variants commonly have ±5 A, ±20 A, and ±30 A ranges, with different
  sensitivities. The correct variant depends on the real pump and startup current.
- ACS712 and many ZMPT101B breakout boards operate from 5 V. Do not connect
  their analog outputs directly to ESP32-S3 ADC pins without verifying and
  conditioning the signal to the MCU's permitted input range.
- The circuit tab is a conceptual block-level system diagram, not a wiring guide.
  Never wire mains voltage using this diagram. Mains work must be performed
  using correctly rated, enclosed, fused equipment by a qualified person.
- The simulation uses simplified assumed tendencies, not measured pump curves
  or validated fault signatures. Use measured data to calibrate the real system.

EXISTING PINS FROM THE USER'S CIRCUIT
- DHT11 DATA: GPIO 4
- Sound AO: GPIO 5
- Green LED: GPIO 6
- Yellow LED: GPIO 7
- Red LED: GPIO 15

New pressure / voltage / current signal pins are intentionally marked TBD until
the exact sensors, breakout boards, ESP32-S3 board pinout and ADC conditioning
are confirmed.