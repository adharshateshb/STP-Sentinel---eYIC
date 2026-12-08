# Initial Validation Plan

## A. Current ESP32 sensor bench test

1. Verify DHT11 wiring and obtain valid temperature/humidity readings.
2. Collect sound sensor baseline readings in a quiet, stable environment.
3. Test controlled sound changes and record ADC peak-to-peak values.
4. Verify green/yellow/red LED transitions.
5. Confirm USB serial JSON records are parsed by the dashboard.

## B. Pneumatic test rig (after component verification)

1. Verify pump datasheet: supply type/voltage, rated current, startup current, flow and maximum pressure.
2. Confirm sensor pressure range and pressure port compatibility.
3. Use a pressure-rated tee/tap and an open tank.
4. Establish a baseline with normal unrestricted flow.
5. Introduce controlled, safe restriction and leakage scenarios only within pump and sensor limits.
6. Record pressure and actual delivered airflow if a suitable flow measurement is available.
7. Repeat trials and preserve raw measurements.

## C. Electrical and vibration channels

1. Select voltage sensing based on whether the pump is AC or DC.
2. Select ACS712 range from rated and startup current.
3. Verify every analogue signal is within ESP32-S3 input limits before connection.
4. Add an accelerometer for mechanical vibration; do not treat microphone readings as vibration.
5. Calibrate offsets, scale factors and sampling rates against references.

## D. Reporting discipline

Separate:
- measured hardware results
- simulated examples
- estimated calculations
- planned work

Do not describe the simulator's output as validated pump performance or confirmed fault-detection accuracy.
