# Hardware Status and Verification Notes

## Borrowed from college

| Item | Status | Intended use |
|---|---|---|
| Raspberry Pi 4 Model B, 4 GB kit | Borrowed | Edge compute, logging and dashboard host |
| Galaxy Upcycling Kit ESP32 development board | Borrowed | Sensor acquisition |

The Raspberry Pi kit inventory also lists a breadboard, jumpers, MCP3008 ADC and other general components. The ESP32 kit includes the ESP32 development board, breadboard and jumper leads.

## Current bench circuit

| Component | Status |
|---|---|
| ESP32-S3 development board | In use |
| DHT11 3-pin module | Connected; DHT communication was returning errors during the latest reported test |
| Analogue sound module | Producing ADC peak-to-peak readings |
| Three status LEDs | Connected; LED logic responds to sound thresholds |

## Proposed / to be confirmed

| Component | Status / verification required |
|---|---|
| DC aquarium/diaphragm air pump | Pump type not yet selected; verify rated voltage, current, free-air flow and maximum pressure |
| Pressure sensor listed as “HY710B” | Exact PCB marking and datasheet must be confirmed before purchase/wiring |
| HX710B + MPS20N0040D | Possible candidate only; do not assume equivalence to the team's “HY710B” label without verification |
| ZMPT101B | Only relevant if measuring AC voltage; not suitable for a DC pump supply |
| ACS712 | Variant (5 A / 20 A / 30 A) must be selected from pump rated and startup current |
| Tank | Not yet selected; intended as an open, non-pressurised test vessel |
| Vibration accelerometer | Selection and integration pending |
| Airflow sensor / measurement | Selection pending |

## Electrical interface cautions

- Check each sensor board's supply range and output voltage.
- ESP32-S3 GPIO/ADC inputs are not 5 V tolerant.
- Many ACS712 breakout boards are powered from 5 V; condition the analogue output before connecting it to the ESP32-S3.
- ZMPT101B modules are for AC voltage waveform measurement. For a DC pump, use an appropriately rated DC measurement circuit.
- Any mains-voltage work requires qualified supervision, proper enclosure, fusing, isolation and rated components.
