# 24V BLDC Motor Controller — Requirements

## Purpose

A complete, manufacturable and testable 24V, 10A three-phase BLDC/PMSM motor
controller using STM32G431, DRV8320H, external MOSFETs and field-oriented
control (FOC), suitable for engineering review, prototype fabrication,
assembly and controlled laboratory testing.

The design is created from engineering requirements and component datasheets:
no conceptual circuits, placeholder components or unverified specifications.
Current and thermal ratings are targets, not validated capabilities.

## Parts

Required by the person:

- **Microcontroller:** STM32G431, in a package with sufficient pins and
  peripherals.
- **Gate driver:** Texas Instruments DRV8320H, with its complete required
  supporting circuitry.
- **Power stage:** six external N-channel MOSFETs, preferably 60V rated,
  suitable for the target current and switching frequency. Compare candidates
  on RDS(on), gate charge, switching energy, thermal resistance, safe
  operating area, package and availability. Chosen: Infineon BSC016N06NS
  (LCSC C454269), with TI CSD18540Q5B as the approved alternate on a shared
  5 × 6mm footprint; see `research/parts/inverter-mosfets.md`.
- **Current sensing:** INA240 amplifiers with precision Kelvin-connected
  shunts, or electrically justified alternatives.
- **CAN:** an external transceiver for the STM32's FDCAN.
- **Brake chopper:** an on-board MOSFET that switches an external braking
  resistor across the DC bus (chosen 2026-11-10).

All components must use real manufacturer part numbers, verified symbols,
footprints and datasheets, with approved alternatives in the BOM. Check real
component availability and manufacturing compatibility.

## Schematic structure

Independent hierarchical sheets for:

1. DC input protection and filtering.
2. DC-link capacitors and voltage measurement.
3. Auxiliary power supplies.
4. STM32G431 control system.
5. DRV8320H gate driver.
6. Three-phase MOSFET inverter.
7. Three-phase current sensing.
8. Hall sensor and encoder interfaces.
9. USB, CAN, UART and SWD.
10. Protection, monitoring and test points.

## Power

- **Input:** 24V DC nominal, 18–30V operating range, through an XT60 PCB-mount
  connector (chosen 2026-11-10).
- **Phase current:** 10A RMS continuous target; 20A peak for 2 seconds,
  subject to thermal and electrical validation.
- **PWM frequency:** 20kHz nominal.
- **Input stage:** an appropriately rated connector, fuse or external fuse
  requirement, reverse-polarity protection, TVS diode, bulk capacitors and
  ceramic decoupling. All input components tolerate the actual operating
  range, tolerances and anticipated transient voltages.
- **DC link:** calculate DC-link capacitance, ripple-current requirements,
  capacitor ESR losses and switching transient margins. Measure the DC-bus
  voltage through an ADC-compatible resistor divider. Bulk capacitors chosen:
  3 × Panasonic EEHZS1J101P, 100µF 63V hybrid, 10 × 12.5mm (LCSC C571247);
  see `research/parts/dc-link-bulk-capacitors.md` (2026-11-11).
- **Regeneration:** account for motor regeneration and switching transients
  when setting component voltage margins. A TVS alone is insufficient for
  sustained regeneration. Strategy: an on-board brake chopper driving an
  external braking resistor, plus bus-overvoltage shutdown (chosen
  2026-11-10).
- **Auxiliary rails:** an efficient 24V-to-5V buck regulator and a
  5V-to-3.3V regulator, with input/output capacitors, filtering, local
  decoupling and appropriate startup behavior. Calculate current
  requirements, efficiency, worst-case power dissipation and temperature rise.
  Verify regulator stability from datasheets and available simulation models.
- **USB power:** USB-C VBUS can power the 5V logic rail when 24V is absent,
  for bench programming and debugging. VBUS and the buck output are OR-ed
  into 5V so that neither back-powers the other (chosen 2026-11-10).

## Control and protection

- Three complementary PWM pairs with timer-generated dead time.
- Hardware break inputs; deterministic hardware shutdown for critical faults.
- PWM-synchronized ADC conversion for phase currents.
- DC-bus voltage and temperature monitoring.
- FOC with sensored startup and six-step commutation support.
- Crystal or clock configuration, reset circuitry, BOOT configuration,
  decoupling and a programming header.
- A complete, verified MCU pin-assignment table with all peripheral conflicts
  resolved.
- Protections: overcurrent, short circuit, undervoltage, overvoltage,
  overheating and gate-driver faults.
- Gate driver: gate resistors, pull-downs, charge-pump capacitors, bootstrap
  circuitry where required, enable control, fault signals and supply
  decoupling. Validate gate-source voltage, dead time and the driver-to-MCU
  PWM interface.
- Power-stage calculations: high-side and low-side conduction losses,
  switching losses at 20kHz, gate-drive losses, dead-time and body-diode
  losses, MOSFET junction temperatures, expected VDS overshoot and gate-drive
  current requirements.
- Current sensing: three-phase bidirectional. Calculate shunt resistance,
  dissipation, amplifier gain, ADC scaling, common-mode limits and measurement
  bandwidth. Kelvin-connected shunts, appropriate input filtering, ADC
  acquisition synchronized with PWM, calibration procedures for offset and
  gain errors. Amplifier output swing accommodates the complete intended
  current range.

## Interfaces

| Interface      | Connects to                    | Requirements                                                        |
| -------------- | ------------------------------ | ------------------------------------------------------------------- |
| DC input       | 24V supply (18–30V)            | XT60 PCB-mount                                                      |
| Motor U, V, W  | three-phase BLDC/PMSM motor    | 3-position 5.08mm-pitch screw terminal, rated 15A or more           |
| Brake resistor | external braking resistor      | connector for the brake chopper output                              |
| Hall sensors   | the motor's three Hall sensors | sensor power, filtering, voltage-level compatibility, ESD protection |
| SPI encoder    | SPI magnetic encoder           | sensor power, filtering, voltage-level compatibility, ESD protection |
| USB-C          | host PC, USB 2.0 device        | correct CC termination, VBUS sensing, USB data protection            |
| CAN            | CAN bus                        | external transceiver, switchable termination                         |
| UART           | debug adapter                  | UART debug                                                           |
| SWD            | debug probe                    | programming header                                                   |
| Test points    | bench instruments              | labeled test points                                                  |

Unintended back-powering through communication interfaces must be prevented.

## Physical

- **PCB:** four layers, 1.6mm thick, preferably 2oz external copper.
- **Size:** approximately 80 × 75mm, with the small passives on the bottom
  side (chosen 2026-11-11). The original target was 70 × 60mm, but the
  parts that must stay on top (connectors, MOSFETs, inductors, bulk
  capacitors, ICs) cover 87 % of a 70 × 60mm side before routing room, so
  the larger size was accepted rather than replacing those parts. Larger
  dimensions are allowed when electrically necessary.
- **Component sides:** both. Small passives may be placed on the bottom side
  to reach the size target; bottom-side JLCPCB assembly and its extra cost
  are accepted (chosen 2026-11-10).
- **Preliminary stack-up:**
  - L1: components, critical power routing and switching circuitry.
  - L2: continuous ground reference where practical.
  - L3: power distribution and secondary routing.
  - L4: control signals, supporting routes and thermal copper.
- **Layout:** fully routed. Minimize high-di/dt loop area. Keep the DC-link
  ceramic capacitors close to the MOSFET bridge. Minimize gate-loop
  inductance and unnecessary switch-node copper. Place current-sensing parts
  near their shunts and route the Kelvin connections separately. Keep
  sensitive analog circuitry away from switching nodes. Use adequately sized
  copper pours, appropriate vias and thermal management. Calculate the
  expected copper temperature rise and inspect current bottlenecks at
  connectors, pads and vias. Maintain suitable ground-return paths and
  fabrication clearances.
- **Cooling:** passive initially, with an optional heatsink.
- **Environment:** 0–50°C ambient target.
- **Quantity and assembly:** five prototype boards, with staged assembly
  recommended. Assembled by JLCPCB PCBA, with parts chosen from JLCPCB/LCSC
  stock where possible; connectors may be hand-soldered (chosen 2026-11-10).

## Must not

- Use conceptual circuits, placeholder components or unverified
  specifications.
- Enable the inverter before firmware initialization and safety checks
  complete.
- Rely entirely on firmware for short-circuit protection.
- Back-power the board, or a connected device, through a communication
  interface.
- Rely on a TVS alone for sustained regeneration.
- Present analytical estimates as simulated measurements.
- Fabricate test results, assume unverified component properties or claim
  that physical validation has occurred.
- Mark unsupported checks as passed.

## Deliverables and verification

**Simulation**, where circuit-level simulation is available: three-phase
inverter switching, gate-source voltage, MOSFET drain-source overshoot,
dead-time operation, phase-current ripple, DC-bus voltage ripple, gate-driver
and MOSFET losses, current-sense amplifier response, voltage-regulator
behavior and fault shutdown. Estimate PCB parasitic inductance and assess
power integrity. Calculate thermal performance for continuous and peak
operation. Where motor parameters are available, simulate FOC current loops,
speed response and startup. Use datasheet-derived models and document the
assumptions.

**Electrical verification:** ERC, pinout and component compatibility, supply
voltage limits, MOSFET derating, driver protection configuration,
current-sense operating range, regulator loading, connector current ratings,
MCU pin assignments and protection behavior.

**PCB verification:** DRC, complete connectivity, no unrouted nets,
appropriate clearances, power-path width and thermal assessment, return-path
integrity, gate-drive loop review, current-sense routing, and assembly and
fabrication constraints. Reject incorrect modifications with clear reasons.
Record every executed check, its result and any unresolved issues.

**Manufacturing files:** native KiCad project (hierarchical schematic, fully
routed PCB, verified symbols and footprints), BOM with manufacturer part
numbers and approved alternatives, Gerbers, NC drill, pick-and-place,
assembly drawings, fabrication notes and stack-up, ERC and DRC reports,
simulation files and results, verification report and hardware bring-up
guide.

**Hardware testing plan**, with step-by-step procedures, instruments, expected
measurements and pass/fail criteria:

1. Unpowered inspection: soldering, component orientation, rail isolation,
   connector pinouts, absence of unexpected shorts.
2. Power bring-up with a current-limited supply: 5V, 3.3V, MCU programming,
   gate-driver operation, safe startup.
3. Gate-drive validation with no motor connected: PWM outputs, gate
   waveforms, dead time, bootstrap operation, fault shutdown.
4. Low-current motor operation with a suitable 24V motor and restricted
   current: phase sequence, Hall or encoder feedback, six-step commutation.
5. FOC: calibrate phase-current measurements; rotor alignment, Clarke/Park
   transforms, current controllers, inverse transforms, PWM generation;
   closed-loop speed control.
6. Load testing: increase load gradually while monitoring current,
   temperature, bus voltage, MOSFET ringing and protection behavior.
7. Performance characterization: efficiency, phase-current accuracy, thermal
   rise, switching transients, control-loop response, fault reaction time.

Do not test 10A continuous or 20A peak until the earlier safety stages pass.
Use appropriate motor restraints, energy limiting and regenerative-power
handling.

**Acceptance:** the design is ready for prototype manufacturing only when
the schematic is electrically complete; critical components have verified
datasheets and footprints; power-stage calculations are documented;
protection circuitry has been reviewed; MCU interfaces and pin assignments
are verified; current-sense measurements are within calculated operating
limits; the four-layer PCB is fully routed; ERC and DRC pass or exceptions
have justified waivers; fabrication files are complete; the BOM contains valid
manufacturer part numbers; simulations and remaining risks are documented;
and a detailed hardware bring-up procedure exists.

## Open questions

- **Target motor parameters** (pole pairs, phase resistance and inductance,
  Kv or Ke, inertia, Hall placement). These block the FOC current-loop, speed
  and startup simulations and the brake-resistor sizing, but not the
  schematic.
- **Braking resistor value and power**, which depend on the motor, the load
  inertia and the deceleration profile. These block the brake-resistor
  specification in the documentation, not the chopper circuit.
- **Is the 20A peak RMS or amplitude?** The MOSFET choice assumed 20A RMS,
  the harsher case. This blocks nothing; with amplitude every thermal margin
  grows.
- **Target cost per board.** Not given. This blocks nothing; see Assumptions.

## Assumptions

- **Component height:** no limit is known on either side of the board
  (confirmed 2026-11-11), so parts up to 12.8mm tall (the DC-link
  capacitors) are placed on the top side. An enclosure with a lower ceiling
  would change the capacitor choice; the taller 16.5mm two-can option was
  not taken.
- **Fuse:** an external inline fuse is required and documented, with no fuse
  on the board, to keep the board near its 80 × 75mm size. If an on-board fuse is wanted,
  the input stage grows by a fuse holder and the layout changes.
- **Current-shunt position:** inline shunts in phases U, V and W, which is the
  INA240's intended use (PWM rejection). If low-side shunts are preferred,
  cheaper amplifiers become possible and the sensing sheet changes.
- **Hall sensors:** open-collector or open-drain sensors powered from 5V,
  with pull-ups to 3.3V at the MCU. Push-pull 5V Hall sensors would need
  level translation instead.
- **SPI encoder:** a 3.3V SPI magnetic encoder on a cable (for example the
  AS5047P class), powered from the board. A 5V-only encoder would need level
  shifting.
- **Small-signal connectors:** locking JST-type connectors for Hall, encoder,
  CAN and UART, and a 2×5 1.27mm Cortex debug header for SWD. Other
  connectors change the footprints and the board edge.
- **CAN:** a CAN FD-capable transceiver, with termination switched by a DIP
  switch or a jumper. Classic CAN only would widen the choice of
  transceivers.
- **Temperature sensing:** an NTC thermistor next to the MOSFET bridge for the
  overheating protection. A different sensor changes one ADC input.
- **Protection thresholds:** undervoltage lockout below the 18V minimum, brake
  chopper activation above the 30V maximum, and overvoltage shutdown above
  that, all below the MOSFET rating with margin. The exact values are set
  during design and recorded in DECISIONS. Different thresholds change the
  divider and comparator values.
- **Brake chopper switch:** sized for at least the 20A phase peak. A larger
  braking current needs a bigger MOSFET and more copper.
- **Mounting:** four M3 holes near the corners. Other mounting changes the
  outline.
- **Board edge:** power connectors (input, motor, brake) on one edge, and
  communication and sensor connectors on the opposite edge. A different
  arrangement changes placement.
- **Cost:** prototype cost is secondary to correctness and testability, with
  JLCPCB-stocked parts preferred.
