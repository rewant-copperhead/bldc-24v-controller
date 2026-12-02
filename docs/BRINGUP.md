# Hardware bring-up and test plan

This is a procedure for the first five prototype boards. **Nothing in it has been
carried out yet**: the board hasn't been built. Every "expected" value is a
calculated or datasheet value, not a measurement. Record what you actually
measure next to each step, and stop at the first failure.

Stages build on each other. **Don't test 10 A continuous or 20 A peak until
stages 1–5 pass.**

## Equipment

| Item | Use |
|---|---|
| Bench supply, 0–36 V, 0–5 A, adjustable current limit | Powering the board from stage 2 onwards |
| Second supply, or a 24 V supply rated ≥ 25 A, with an inline fuse | Stages 6 and 7 |
| Inline fuse holder and fuses, 2 A fast and 25 A slow-blow | Required: the board has no fuse (REQUIREMENTS, Assumptions) |
| DMM with diode test and 4-wire resistance, or a milliohm meter | Stage 1 |
| Oscilloscope, ≥ 200 MHz, 4 channels, with a differential probe (≥ 100 V) or isolated channels | Gate, switch-node and timing measurements |
| Current probe, DC to ≥ 1 MHz, ≥ 30 A | Phase current |
| SWD probe (ST-LINK V3 or J-Link) with a Cortex 2 × 5 1.27 mm cable | Programming |
| USB-UART adapter, 3.3 V | Debug console |
| Thermocouple or thermal camera | Stages 6 and 7 |
| Brake resistor, ≥ 2 Ω, rated for the expected braking energy | From stage 4, and essential before any deceleration test |
| Test motor: 24 V BLDC/PMSM with Hall sensors, mechanically clamped; a dynamometer or brake load for stage 6 | Stages 4–7 |
| Power resistors (for example 10 Ω 50 W) | Dummy loads |

**Safety:**
- Clamp the motor and guard rotating parts.
- Keep a hand on the supply output switch.
- Never connect the board to a supply that can sink current (a battery charger, another motor drive) without the brake resistor fitted. The ideal diode blocks regeneration from returning to the supply, so all braking energy goes to the bus and the brake resistor.

## Stage 1: Unpowered inspection

| # | Step | Expected | Pass/fail |
|---|---|---|---|
| 1.1 | Visual check under magnification: solder bridges on U401 (LQFP-64), U501 (QFN-32 with thermal pad), U302 (SOT-583), J901 (USB-C) | No bridges, no tombstoned 0402 parts | Any defect: rework before continuing |
| 1.2 | Orientation: U401 pin 1, U501 pin 1, D101 (bidirectional, either way), D201 cathode toward VBUS, C201–C203 polarity (+ to VBUS), LEDs | As the assembly drawing shows | Any mismatch: fail |
| 1.3 | Resistance VIN_RAW–GND (XT60 + to −) | > 10 kΩ after the capacitors charge from the meter (TVS leakage 1 µA, divider 106 kΩ is on VBUS) | < 1 kΩ: fail |
| 1.4 | VBUS–GND (TP1002–TP1006) | Rises toward about 106 kΩ (bus divider) as C201–C203 charge | < 1 kΩ: fail |
| 1.5 | +5V, +3V3, +3.3VA to GND | > 1 kΩ (after charging) | < 100 Ω: fail |
| 1.6 | Diode test across each MOSFET: source to drain (SHx to VBUS for the high side, GND to SHx for the low side) | Body diode about 0.4–0.7 V one way, open the other way | Short or open both ways: fail |
| 1.7 | Shunts RS701–RS703, 4-wire across the shunt pads | 2.0 mΩ ± 1 % plus pad and trace resistance | > 3 mΩ: check solder |
| 1.8 | Connector pinout against the schematic: XT60 (pin 1 −, pin 2 +), J601 U/V/W, J201, J801 (+5 V, A, B, C, GND), J802 (+3.3 V, GND, CS, SCK, MISO, MOSI), J903 (CANH, CANL, GND), J904 (GND, TX, RX), J905 | Matches the schematic | Mismatch: fail |
| 1.9 | J902 termination jumper removed; measure CANH–CANL | Open (no termination) | — |

## Stage 2: Power-up with a current-limited supply

Supply: 24 V, current limit 100 mA, with the 2 A fuse in line. No motor, no
brake resistor.

| # | Step | Expected | Pass/fail |
|---|---|---|---|
| 2.1 | Reverse-polarity check first: apply **−24 V** for 2 s with a 50 mA limit | Supply current < 1 mA (the LM74700-Q1 and BSC030N08NS5 block, the bidirectional TVS doesn't conduct below 40 V); VBUS stays at 0 V | Current > 5 mA: stop |
| 2.2 | Apply +24 V | Input current settles below about 60 mA; no current-limit | Current limit hit: stop |
| 2.3 | VBUS at TP1002 | 24 V minus the ideal-diode drop (millivolts) | < 23.5 V: check Q101 gate drive |
| 2.4 | +5V (TP1003) and +5V_BUCK | 4.84–5.14 V (calc/aux_power.py) | Outside: fail |
| 2.5 | +3V3 (TP1004), +3.3VA (TP1005) | 3.3 V ± 3 % | Outside: fail |
| 2.6 | Buck UVLO: lower the supply slowly from 24 V | 5 V output drops out near 11.2 V; returns near 12.0 V on the way up | ±1 V of the expected value |
| 2.7 | USB only: remove 24 V, plug USB-C into a PC | +5V and +3V3 present; VBUS (motor bus) stays near 0 V (no back-feed through the TPS2116 or buck) | VBUS > 0.5 V: fail |
| 2.8 | Both: 24 V on, then USB in | No change on +5V; the PC sees no current into VBUS | — |
| 2.9 | Program over SWD at 24 V. Write the option bytes **nSWBOOT0 = 0, nBOOT0 = 1** (docs/PIN_ASSIGNMENT.md, conflict 2), then flash a test image | Probe connects; option bytes read back | — |
| 2.10 | Debug UART at 115200 baud on J904 | Firmware banner | — |
| 2.11 | Firmware reads VREFINT, VBUS, the NTC and the three current channels | VBUS within ± 2 % of the DMM (D7); NTC equals ambient temperature ± 3 °C; current channels at 1.65 V ± 2.2 mV (0 A, before calibration) | Outside: investigate |
| 2.12 | DRV_ENABLE stays low until firmware sets it (scope on R403) | Low from power-up; nFAULT high (pulled up) once enabled, after the 1 ms wake time | Enable high before firmware: fail |

## Stage 3: Gate drive with no motor

Supply: 24 V, limit 200 mA. Motor terminal open. IDRIVE strap open (Hi-Z, D2).

| # | Step | Expected | Pass/fail |
|---|---|---|---|
| 3.1 | PWM at 20 kHz, 50 % duty, one phase at a time | GLx–SLx and GHx–SHx at about 11 V (VGSL/VGSH, DRV8320H datasheet: 9–12 V) | < 8 V: fail |
| 3.2 | Dead time: GHx falling to GLx rising, at the MOSFET gates | ≥ 250 ns TIM1 dead time plus the driver handshake; never both gates above 2 V at once | Overlap: stop |
| 3.3 | Switch node SHx with the differential probe, no load | Clean 0–24 V square wave; record overshoot and ringing frequency | Overshoot > 10 V: review the layout loop before stage 4 |
| 3.4 | Bootstrap: the DRV8320H uses a charge pump (100 % duty supported). Hold the high side on for 1 s | GHx–SHx stays at about 11 V; VCP − VM about 11 V | Droop below 8 V: fail |
| 3.5 | Short-circuit protection: with a 10 Ω 50 W load from SHA to VBUS, command the low side on and verify nothing happens at 24 V (2.4 A, below the trip). Then trip the VDS monitor with a 10 mΩ shorting link through a 25 A slow-blow fuse at a 20 A supply limit | nFAULT low within the 4 µs deglitch plus propagation; TIM1 break latches the PWM off; the driver retries after 4 ms but PWM stays off | No trip, or PWM restarts: stop |
| 3.6 | Comparator overcurrent (COMP1/2/4, DAC3 at 32 A): inject a voltage on ISENSE_U through the test point (1.65 V + 1.28 V = 2.93 V) | PWM off by TIM1 BKIN2 | — |
| 3.7 | Bus overvoltage: raise the supply slowly to 39 V, with no motor and the brake resistor fitted | At 38 V ± 0.8 V: inverter off (TIM1), brake on (TIM17 break, OIS1 = 1, D9). Measure the threshold | Outside 37.2–38.8 V: fail |
| 3.8 | Brake chopper: firmware PWM on BRAKE_PWM with the resistor fitted | BRAKE_SW switches; gate (BRAKE_G) at about 5 V | — |

## Stage 4: Low-current motor operation

Supply: 24 V, limit 2 A. Motor clamped with no load; Hall sensors connected;
brake resistor fitted.

| # | Step | Expected | Pass/fail |
|---|---|---|---|
| 4.1 | Rotate the shaft by hand and read the Hall states | Six valid states in sequence; never 000 or 111 | Invalid state: check wiring and pull-ups |
| 4.2 | Hall filter delay (1 k / 1 nF): scope at the MCU pin | Edges delayed by about 1 µs | — |
| 4.3 | Six-step commutation at 10 % duty | Motor turns smoothly; supply current < 1 A | — |
| 4.4 | Phase sequence: reverse direction | Both directions work; Hall sequence reverses | — |
| 4.5 | If an encoder is fitted: read the angle over SPI | Monotonic over a revolution; no CRC or parity errors | — |

## Stage 5: Field-oriented control

| # | Step | Expected | Pass/fail |
|---|---|---|---|
| 5.1 | Current offset calibration with the bridge disabled: average 1024 samples per phase | Offsets within ± 54 mA equivalent (calc/bus-and-sense.md) | Outside: check INA240 reference |
| 5.2 | Gain check: 5.00 A DC from the bench supply through phase U to V (rotor locked, PWM off; current from an external supply through the motor terminals) | ADC reading within ± 1.2 % of the clamp meter | Outside: apply gain calibration |
| 5.3 | Rotor alignment (d-axis current 2 A) | Rotor settles at a repeatable angle | — |
| 5.4 | Check Clarke/Park on logged data: sum of phase currents | ia + ib + ic within ± 50 mA | — |
| 5.5 | Tune the current loops (needs motor R and L, still an open question): step Iq 0 → 2 A | Rise time and overshoot recorded; no oscillation | Oscillation: retune |
| 5.6 | Closed-loop speed control at no load | Stable speed; record the step response | — |

## Stage 6: Load testing

Supply: 24 V, ≥ 25 A, 25 A fuse. Increase load in steps (2, 4, 6, 8, 10 A RMS),
holding each for 5 minutes or until temperatures settle.

| # | Measure at each step | Limit (stop if exceeded) |
|---|---|---|
| 6.1 | Hottest MOSFET case temperature (thermocouple on Q605/Q606, near the NTC) | 100 °C case at 10 A (calc/power-stage.md predicts Tj 96–120 °C) |
| 6.2 | Board temperature near U401 | 85 °C if the STM32G431**RBT6** is fitted (D1) |
| 6.3 | DRV8320H case temperature | 120 °C (thermal warning starts at 130 °C junction) |
| 6.4 | Bulk-capacitor case temperature | 85 °C |
| 6.5 | Switch-node overshoot at the highest current | Peak VDS < 48 V (80 % of 60 V) |
| 6.6 | Bus voltage ripple | Compare with 0.50 V p-p predicted at 10 A |
| 6.7 | Deceleration with the brake resistor | Bus stays below 38 V; brake engages near 32 V |
| 6.8 | 20 A RMS for 2 s, only after 10 A passes | Tj estimate from case temperature < 150 °C; then stall test with the firmware I²t limit active (calc/README.md, risk 2) |

## Stage 7: Performance characterisation

| # | Measurement | Method |
|---|---|---|
| 7.1 | Efficiency | Input power (supply V × I) against mechanical power (dynamometer), at 25 / 50 / 75 / 100 % of 10 A |
| 7.2 | Phase-current accuracy | Current probe against the ADC reading, at 1, 5 and 10 A |
| 7.3 | Thermal rise | Steady-state temperatures at 10 A RMS, 25 °C ambient; scale to 50 °C |
| 7.4 | Switching transients | VDS overshoot and ringing at 10 A, with IDRIVE Hi-Z and then 75 k to DVDD (D2) |
| 7.5 | Control-loop response | Current and speed step responses |
| 7.6 | Fault reaction time | Overcurrent (comparator) and short circuit (VDS monitor): command to PWM off, measured on the scope |

Record results in `docs/TEST_RESULTS.md` (to be created when testing starts),
with date, board serial number, firmware version and instruments used.
