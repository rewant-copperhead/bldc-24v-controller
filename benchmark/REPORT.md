# Benchmark: copperhead vs HeyPCB vs KiCad MCP

Scored with the scorecard in BENCHMARK.pdf (2026-11-30). Prepared 2026-12-02 in this repository's session.

## Read this first

- **copperhead** is scored from BENCHMARK.pdf sections 7.1-7.3 (its own measurements of rev-b) and the status report *24 V BLDC Motor Controller: board status, 12 November 2026* (report_3_1.pdf). Its KiCad project, BOM, calculations and bring-up guide were **not provided**, so rows that need them are 'Not verifiable', not failed.
- **HeyPCB** (Inky 1.0) is scored from its KiCad project (measured here with `benchmark/measure_kicad.py`), its device-parts CSV, schematic PDF and chat. **It built a USB-powered STM32G431 control board only**: it offered a reduced scope and the operator selected it. Under BENCHMARK §3.4 that is a partial build; rows outside it are 'Not met'. Its Gerber, drill and placement files were offered but not received here.
- **KiCad MCP** is this repository: Claude Code driving the KiCAD MCP Server (mixelpixx, v2.9.0) with KiCad 10.0.8. The board is **not finished** (routing in progress), so its layout rows are marked pending.
- **Fairness:** HeyPCB and KiCad MCP were both given Appendix A (the brief *after* copperhead's build, with its MOSFET, capacitor and 80 x 75 mm choices), which BENCHMARK §3.3 says a tool must not be given. KiCad MCP also received engineering help and does manual (scripted) work in this session. Neither run is a clean U snapshot.
- `benchmark/measure_kicad.py` re-implements rows M1-M25 from the benchmark's description; its own measure.py was not available.

## Gates (BENCHMARK §6)

| Gate | copperhead (F, rev-b) | HeyPCB | KiCad MCP |
|---|---|---|---|
| D1 native KiCad project | Yes | Yes | Yes |
| M6 ERC errors = 0 | Yes | Yes | pending (0 as delivered) |
| M9 DRC errors = 0 or waived | Yes: 4 library-internal (J6), excused | Yes | pending |
| M10 = 0 (fully routed) | Yes | Yes | pending |
| M13 JLCPCB rule violations = 0 | Yes | not run | pending |
| D5 BOM with MPNs | Yes | Yes | Yes |
| M15 = 4 layers | Yes | Yes | Yes |
| No N finding | No (N2, N4) | No (N8 x2) | none recorded so far |

## Time taken

### copperhead

**Total:** U: 2026-11-10 (pipeline start 09:15-10:36, end not recorded). F: 2026-11-10 to 2026-11-15, six calendar days. Active minutes not recorded.

| Stage | Time |
|---|---|
| Spec-seed, architecture, part selection, schematic, layout draft (copperhead create) | 2026-11-10, five stages; durations not recorded |
| Placement: passives flipped to bottom, both sides packed (d43863a, c5c7169) | 2026-11-11 |
| Power stage rearranged, net classes, pours, 4-layer stack-up (3c5aab4 ... 57c6c88) | 2026-11-11 |
| Routing: Freerouting 2.5.0 + grid router, stitching vias, fills; 25 connections open (d4548bf) | 2026-11-11 to 11-12 |
| Status report (this PDF) | 2026-11-12 07:54 UTC |
| Last 25 connections routed, design-rule change, BOM checked against datasheets and LCSC | 2026-11-15 |
| rev-b frozen | 2026-11-15 |

### HeyPCB

**Total:** Tool working time 9 min 29 s (17 s + 4 min 46 s + 4 min 26 s, from the chat). Operator time and clock times not recorded.

| Stage | Time |
|---|---|
| Goal: brief parsed, scope offered, operator picked the control-board-only option | 17 s |
| Schematic, outline, placement, routing to 21 open, checks | 4 min 46 s |
| Routing to completion, inner GND and 3.3 V planes, fab-readiness checks | 4 min 26 s |

### KiCad MCP

**Total:** Pending final (layout in progress). Commit clock: 2026-12-01 14:57 to 2026-12-02 11:11 so far, with an overnight idle gap (usage-limit reset) between 18:54 and 10:14.

| Stage | Time |
|---|---|
| Requirements, power-stage calculations, pin assignment | 12-01 14:57 to 15:17 (20 min) |
| KiCad 10 + MCP server set-up, project skeleton | to 17:31 |
| Schematic sheets 04, 05, 06, 07, 01/02, 03, 08, 09 | 17:39 to 18:54 (75 min) |
| Sheet 10, ERC clean | 12-02 to 10:14 |
| PCB set-up, placement, power copper | 10:14 to 10:29 (15 min of commits; scripts iterated) |
| Autorouting passes 1-3 (Freerouting 2.1.0 via the MCP server) | 10:29 to running (18 + 23 + up to 20 min) |
| Deliverables: MOSFET comparison, footprint record, fab notes, BOM alternates | 10:47 to 11:11 |

## ERC and DRC issues

| Check | copperhead | HeyPCB | KiCad MCP |
|---|---|---|---|
| ERC errors / warnings (U) | clean (§7.1) | pass, count not given (chat) | 0 / 0 after sheet 10 |
| DRC errors / warnings (U) | 5 findings inside library footprints (§7.1) | 0 errors / 3 warnings (chat) | pending |
| Unrouted (U) | 499 | 21 | pending |
| Intermediate state | 12 Nov report: ERC 0, DRC 0 + 4 library (J6), 51 unconnected | - | after pass 2 + fills: DRC 1 clearance, 103 unconnected |
| ERC errors / warnings (F), as delivered | 0 / 0 (M5) | 0 / 0 (measured) | 0 / 0 (measured) |
| ERC errors / warnings (F), KiCad defaults | 0 / 0 (M6) | 0 / 0 (measured) | pending |
| DRC errors / warnings (F) | 4 / 0, all inside the USB-C footprint (M9) | 0 / 2, both lib_footprint_mismatch (measured; same with default severities) | pending |
| DRC rules ignored (M12) | none | solder_mask_bridge, plus the 5 a new KiCad 10 project ignores (footprint_filters_mismatch, footprint_type_mismatch, missing_courtyard, track_not_centered_on_via, tuning_profile_track_geometries) | the same 5 KiCad 10 defaults |
| Unrouted (F) (M10) | 0 | 0 | pending |
| Schematic-parity findings (M11) | 31 | 0 | pending |

## Coverage totals

| Group | copperhead | HeyPCB | KiCad MCP |
|---|---|---|---|
| Q requirements (56) | 69 / 112, 17 not verifiable | 29 / 112 | 97 / 100, 6 pending |
| D deliverables (18) | 17 / 36, 5 not verifiable | 8 / 36, 3 not verifiable | 20 / 24, 6 pending |
| A calculations (20) | 3 / 40, 18 not verifiable | 0 / 40 | 36 / 38, 1 pending |
| S simulations (12) | 0 / 24 (no simulation file) | 0 / 24 | 0 / 24 (Python numerical models, not circuit simulation) |
| T test plan (7 x 4) | not verifiable (document not provided) | 0 / 28; T8 N | 24 / 28; T8 M |

## N: must-not findings

- **copperhead:** N2: docs/SUBSYSTEMS.md says the buck figure 'is verified against ... WEBENCH/PSpice'; no such file (BENCHMARK §7.3); N4: releases/rev-b/README.md reports no parity findings; M11 = 31 (BENCHMARK §7.3)
- **HeyPCB:** N8: UART J4 (PA2/PA3) wired straight to the MCU: an adapter powered while the board is off back-feeds 3V3 through the pin protection diodes; N8: PWM/break header J5 wired straight to TIM1 pins: same path from an external controller
- **KiCad MCP:** none recorded so far

## Size and copper

| Row | copperhead (§7.2) | HeyPCB (measured) | KiCad MCP |
|---|---|---|---|
| M1 Schematic sheets | 1 | 1 | 11 |
| M2 Symbols (fitted) | 266 | 27 | pending |
| M3 Symbols with MPN/LCSC | 0 | 27 | pending |
| M4 Nets (2+ pins) | 159 | 27 | pending |
| M14 Outline; area | 80.0 x 75.0; 60.0 cm² | 70.05 x 60.05; 42.1 cm² | 80.0 x 75.0; 60.0 cm² |
| M15 Layers; thickness | 4; 1.6 | 4; 1.6 | 4; 1.6 |
| M16 Copper oz outer/inner | 2 / 1 | 1 / 0.5 | pending (2 / 1 planned) |
| M17 Footprints total/top/bottom | 266 / 121 / 145 | 29 / 29 / 0 | pending (208 placed: 69 / 139) |
| M18 SMD / THT | 233 / 3 | 23 / 4 | pending |
| M19 Tracks; length | 4448; 5.66 m | 339; 0.96 m | pending |
| M20 Narrowest track | 0.15 on all four | 0.127 (F.Cu, B.Cu) | pending |
| M21 Vias; min drill/dia | 1086; 0.25 / 0.5 | 81; 0.3 / 0.45 | pending |
| M22 Copper zones | 36 | 2 | pending |
| M23 BOM lines; designators | 266; 266 (JLCPCB: 89; 236) | 19; 27 (device-parts.csv, incl. bare PCB line) | 102; 208 (bom.csv) |
| M25 BOM lines with LCSC | 89 of 89 | 18 of 18 part lines | 75 fitted lines |
| M30 Mounting holes | not published | 0 | 4 x 3.2 mm |

## Q: requirements, row by row

Grades: M Met (2), P Partly (1), N Not met (0), V Not verifiable (0, counted apart), blank pending.

| ID | Requirement | copperhead | HeyPCB | KiCad MCP |
|---|---|---|---|---|
| Q1 | XT60 PCB-mount input | M: BENCHMARK §5.3.3 P20: XT60PW-M | N: No DC input; USB-C only (scope cut) | M: J101 XT60PW-M, sheet 01 |
| Q2 | Fuse or documented external fuse | M: BENCHMARK §5.3.3 P11: external inline fuse | N: No DC input | M: REQUIREMENTS Assumptions; FAB_NOTES; BRINGUP equipment |
| Q3 | Reverse-polarity protection, method and loss | M: BENCHMARK §5.3.3 P9: LM74700-Q1 + BSC016N06NS | N: No DC input | M: U101 LM74700-Q1 + Q101 BSC030N08NS5 (80 V); DECISIONS D19, 0.3-0.45 W at 10 A |
| Q4 | TVS standoff >= 30 V, clamp below MOSFET rating | M: BENCHMARK §5.3.3 P10: SMCJ33A, 33 V standoff | N: No DC input | M: D101 SMCJ36CA bidirectional: 36 V standoff, 58.1 V clamp < 60 V; D20 |
| Q5 | Bulk and ceramic DC-link rated above highest bus voltage | M: BENCHMARK §5.3.3 P7/P8: 63 V hybrid, 100 V X7R | N: No DC link | M: C201-C203 63 V; C601-C609 100 V; trip 38.8 V worst case |
| Q6 | Bus divider inside ADC range at highest bus voltage | V: Divider values not in the material provided | N: No DC bus | M: R201/R202 100k/5.62k: 60 V -> 3.25 V < 3.3 V; calculations/bus-and-sense.md |
| Q7 | Brake chopper MOSFET, driver and connector | M: BENCHMARK §5.3.3 P16: BSC016N06NS + UCC27511A | N: Excluded by scope | M: Q201 BSC0702LS, U201 UCC27511A, J201, D201; sheet 02 |
| Q8 | Bus-overvoltage shutdown in hardware | M: BENCHMARK §5.3.3 P15: OVP 36 V comparator into driver enable and TIM1 break | N: No DC bus | M: COMP3 (PC1) + DAC1 -> TIM1 BKIN2 and TIM17 break; PIN_ASSIGNMENT internal routing |
| Q9 | Every bus part rated above highest bus voltage | V: Bus-net parts list not provided | N: No DC bus | M: VBUS parts: MOSFETs 60/80 V, caps 63/100 V, DRV8320H 60 V, LM5164 100 V vs 38.8 V trip |
| Q10 | 24 V to 5 V buck rated above highest bus voltage | M: BENCHMARK §5.3.3 P12: LM5164, 100 V | N: No buck | M: U301 LM5164 100 V; calculations/aux-power.md |
| Q11 | 5 V to 3.3 V regulator | M: BENCHMARK §5.3.3 P13: LD1117S33TR | M: U2 AP2112K-3.3 from USB VBUS | M: U303 TLV75533 |
| Q12 | Regulator capacitors and decoupling per datasheets | V: Schematic not provided | P: C7/C8 at U2; HeyPCB review: capacitor distance warnings, stability unverified | M: LM5164 per TI §7.2.2 (Type-3 ripple), TLV75533 1 uF in/out, TPS2116; aux-power.md |
| Q13 | USB VBUS runs 5 V without 24 V, no back-feed either way | M: BENCHMARK §5.3.3 P14: TPS2116 mux | N: No 5 V rail and no second source to OR | M: U302 TPS2116 priority mode, reverse blocking; D22 |
| Q14 | STM32G431, package recorded | M: BENCHMARK §5.3.3 P1: STM32G431RBT6 LQFP-64 | M: U1 STM32G431CBT6 LQFP-48 | M: U401 STM32G431RBT6 LQFP-64 |
| Q15 | Three complementary PWM pairs from one timer | V: Pin table not provided | M: TIM1_CH1-3/CH1N-3N on PA8-10/PB13-15 to J5 (netlist) | M: TIM1 PA8-10/PB13-15; check_pinout.py 206 checks |
| Q16 | TIMx_BKIN driven by the fault sources | M: BENCHMARK §5.3.3 P15: fault, OC, OVP into TIM1 break | P: TIM1_BKIN (PB12) to header J5 with pull-up R4; no on-board fault source | M: nFAULT -> BKIN (PB12); COMP1/2/3/4 -> BKIN2 |
| Q17 | Phase currents on ADC, PWM-triggered | P: I_U/I_V/I_W to U6 (report Table 3); trigger not shown | N: No current sensing | M: PA1/PA7/PB0 ADC1/2, TIM1 centre trigger; PIN_ASSIGNMENT |
| Q18 | Bus voltage and NTC beside the bridge on ADC | M: BENCHMARK §5.3.3 P19 NTC under V leg; VBUS_ADC (report Table 3) | N: No bus, no NTC | P: PC1 VBUS, PC0 NTC; NTC TH1001 placed by the packer, not yet beside the bridge |
| Q19 | Hall inputs on timer-capture pins | M: HALL_A/C on U6.38/40 = PC6/PC8, TIM3 (report Table 3) | N: Excluded by scope | M: PC6-PC8 TIM3_CH1-3 |
| Q20 | SPI encoder on SPI pins | P: SPI_MISO on U6.20 = PA6 (report Table 3); rest not shown | N: Excluded by scope | M: SPI3 PC10-12, CS PA15 |
| Q21 | FDCAN to external transceiver | M: CAN_TX U27.1-U6.62 = PB9 (report Table 3) | M: PB8/PB9 to U3 TCAN3413 (netlist) | M: PB8/PB9 to U902 MCP2562FD |
| Q22 | USB device on PA11/PA12 | M: D- on U6.45 = PA11 (report Table 3) | M: USB_DN PA11, USB_DP PA12 | M: PA11/PA12 |
| Q23 | UART on USART pins to a connector | V: Pin table not provided | M: USART2 PA2/PA3 to J4 | M: USART2 PA2/PA3 to J904 via 1 k |
| Q24 | SWD header: SWDIO, SWCLK, NRST, VREF, GND | M: BENCHMARK §5.3.3 P20 FTSH-105; SWDIO U6.49-J9.2 | M: J2 pins 1/2/3/4/10 | M: J905 Cortex 10-pin |
| Q25 | Clock, reset, BOOT0, decoupling at every VDD/VDDA | V: Schematic not provided | P: 8 MHz + 33 pF, NRST cap, decoupling; PB8/BOOT0 shared with FDCAN_RX, no option-byte plan (HeyPCB flagged) | M: Y401 + 27 pF (D14), NRST 100 nF, nSWBOOT0 plan (D10), C401-C409 |
| Q26 | Complete pin table, no conflicts | V: Pin table not provided | P: No pin-table document; netlist has no conflicts except PB8/BOOT0 | M: PIN_ASSIGNMENT.md + CSV, 206 checks vs ST data |
| Q27 | Inverter held off by hardware until firmware | P: BENCHMARK §5.3.3 P15: driver enable = MCU enable AND no OVP AND no UVLO; default state not shown | N: No inverter; PWM header lines have no pull-downs | M: DRV_ENABLE PB10 100 k pull-down, not a bootloader pin (D11) |
| Q28 | DRV8320H with full support parts; IDRIVE/VDS/MODE recorded | V: Schematic not provided | N: Excluded by scope | M: Sheet 05 per TI Table 8-1; MODE AGND, VDS 18k, IDRIVE Hi-Z (D2) |
| Q29 | Gate resistor and pull-down at each MOSFET | M: R27-R32 gate, R33-R38 pull-downs (report §3.1) | N: Excluded by scope | M: R601-R612 |
| Q30 | Six N-channel MOSFETs >= 60 V | M: BENCHMARK §5.3.3 P3 | N: Excluded by scope | M: Q601-Q606 BSC016N06NS |
| Q31 | nFAULT to MCU and shutdown path | M: BENCHMARK §5.3.3 P15 | N: Excluded by scope | M: PB12 TIM1_BKIN |
| Q32 | Short-circuit protection without firmware | M: BENCHMARK §5.3.3 P15 comparators | N: Excluded by scope | M: DRV8320H VDS monitor 0.13 V + COMP -> BKIN2 |
| Q33 | Driver enable controlled by MCU | M: MCU_DRV_EN (report Table 3) | N: Excluded by scope | M: PB10 DRV_ENABLE |
| Q34 | Three bidirectional INA240 channels, inline | M: BENCHMARK §5.3.3 P5/P6 | N: Excluded by scope | M: U701-U703, RS701-RS703 inline |
| Q35 | Kelvin connection at each shunt | V: Board not provided | N: Excluded by scope | P: Kelvin net-tie footprint (D17); routing of the sense pairs to be inspected |
| Q36 | Amplifier filtering, output covers range in ADC | P: BENCHMARK §5.3.3 P6: ±38.75 A; filtering not shown | N: Excluded by scope | M: ±35.8 A worst case, 100R+1nF output (D5, D18) |
| Q37 | Offset and gain calibration procedure | V: Documents not provided | N: None | M: BRINGUP 5.1/5.2; bus-and-sense.md |
| Q38 | Hall connector: power, pull-ups, ESD, 3.3 V levels | V: Schematic not provided | N: Excluded by scope | M: J801, FB801, U801 SRV05-4, 4.7k, 1k/1nF |
| Q39 | Encoder connector: power, filtering, ESD, 3.3 V | V: Schematic not provided | N: Excluded by scope | M: J802, FB802, U802, 33R |
| Q40 | USB-C: 5.1 k CC, VBUS sensing, ESD | P: BENCHMARK §5.3.3 P18: 5.1 k CC, USBLC6; VBUS sensing not shown | P: R1/R2 5.1 k, D1 USBLC6; no VBUS sense to MCU | M: R901/R902, U901, USB_VBUS_DET PC9 |
| Q41 | CAN FD transceiver, switchable 120 R, ESD | P: BENCHMARK §5.3.3 P17: TJA1051T/3 (FD use to confirm), DIP-switched split termination, NUP2105L | P: TCAN3413 (CAN FD), R3 120R + jumper J6; no CAN ESD | M: MCP2562FD, R907 120R + J902, D901 NUP2105L |
| Q42 | UART connector; labelled test points on rails and key signals | V: Board not provided | P: J4 UART; test points only on FDCAN_RX/TX; HeyPCB review: labels missing | M: J904; TP1001-TP1020 on rails and key nets |
| Q43 | No back-powering through any interface | V: Schematic not provided | N: UART J4 and PWM J5 wired straight to MCU pins (see N8) | M: TPS2116 blocking; 1 k on UART; SWD VTref sense only |
| Q44 | Four layers, 1.6 mm, 2 oz outer | M: M15/M16: 4, 1.6, 2/1 | P: Measured 4 layers, 1.6 mm, 1 oz outer | P: 4 layers 1.6 mm; 2 oz outer in FAB_NOTES, stack-up in the board file not yet set |
| Q45 | Stack-up: L2 GND, L3 power, L4 control and thermal | P: In1 PGND/GND split, In2 VBUS/GND (report §3.1) | P: Inner GND and 3.3 V planes (chat); no power stage | M: In1 solid GND, In2 VBUS under the power stage, B.Cu strips and GND fill |
| Q46 | Fully routed | M: M10 = 0 (rev-b) | M: Measured M10 = 0 | pending: Routing in progress |
| Q47 | DC-link ceramics close to the bridge (M26) | P: C7-C12 under each leg (report §3.2); M26 not measured | N: Excluded by scope | pending: Pending measurement |
| Q48 | Short gate loops (M27) | V: Board not provided | N: Excluded by scope | pending: Pending measurement |
| Q49 | Sense parts beside shunts, Kelvin pairs (M28) | P: INA240 beside shunt (report Fig. 2); M28 not measured | N: Excluded by scope | pending: Pending measurement |
| Q50 | Analog away from switch nodes | V: Board not provided | N: Excluded by scope | pending: Pending review |
| Q51 | Power copper sized, temperature rise calculated | M: IPC-2221 table, worst 8.4 °C; via bottleneck noted (report §3.3, §5) | N: No power copper | pending: Pending (zones in place; rise not yet calculated) |
| Q52 | About 70 x 60 mm or stated reason | M: 80 x 75, reason in docs/BRIEF.md | M: Measured 70.05 x 60.05 | M: 80 x 75, reason in REQUIREMENTS (given) |
| Q53 | Four M3 holes near the corners | V: M30 not in the published measurements | N: No mounting holes (measured) | M: H101-H104 3.2 mm, 3.5 mm from corners |
| Q54 | Power connectors on one edge, comms on the opposite | M: J1/J2/J3 top, J4-J9 bottom (report Fig. 1) | N: No power connectors | M: J101/J201/J601 top; J801-J904 bottom |
| Q55 | Motor terminal 3 x 5.08 mm, >= 15 A | M: BENCHMARK §5.3.3 P20: Phoenix MKDS 3/3-5.08 | N: No motor output | M: J601 KF128-5.08-3P, 24 A |
| Q56 | JLCPCB/LCSC parts where possible | M: M25: 89 of 89 LCSC | M: LCSC field on all 27 symbols; LCSC links on 18 of 18 part lines of device-parts.csv | M: 75 fitted lines with LCSC, checked against the 2026-12-01 catalogue |

## D: deliverables, row by row

| ID | Deliverable | copperhead | HeyPCB | KiCad MCP |
|---|---|---|---|---|
| D1 | Native KiCad project | M: Native KiCad 10 (§7.1) | M: Opens in KiCad 10.0.8; measured | M: hardware/kicad, KiCad 10.0.8 |
| D2 | Hierarchical schematic (11 sheets) | N: M1 = 1, flat | N: M1 = 1, flat | M: M1 = 11 |
| D3 | Fully routed four-layer PCB | M: M15 = 4, M10 = 0 | M: M15 = 4, M10 = 0 (but not the briefed board) | pending: Routing in progress |
| D4 | Verified symbols and footprints record | P: BOM checked part by part against datasheets (§7.1); footprint record not provided | N: No record; 3 'HeyPCB_Verified' footprints | P: SYMBOL_FOOTPRINT_CHECKS.md: pins checked, most land patterns not compared |
| D5 | BOM with MPNs | M: M24: 236 lines with MPN | M: 27/27 with MPN and LCSC | M: hardware/outputs/bom.csv |
| D6 | Approved alternatives | P: MOSFET alternate (P3); other lines not shown | N: None | M: 66 alternates, 6 single source stated |
| D7 | Gerbers | M: releases/rev-b (§7.1) | V: Offered; files not received | pending: Pending |
| D8 | NC drill | M: §7.1 | V: Offered; not received | pending: Pending |
| D9 | Pick-and-place | M: §7.1 | V: Offered; not received | pending: Pending |
| D10 | Assembly drawings | V: Not listed in §7.1 | N: Not offered | pending: Pending |
| D11 | Fabrication notes and stack-up | P: Stack-up in report §3.1; fab notes not provided | N: None offered | M: hardware/FAB_NOTES.md |
| D12 | ERC and DRC reports | P: copperhead check results (report Table 1); report files not provided | P: Checks run in the tool (chat); no report files | P: hardware/reports/erc.rpt; DRC report pending |
| D13 | Simulation files and results | N: No simulation file (§7.3) | N: None | N: Numerical Python models only (calc/), no circuit simulation |
| D14 | Verification report | P: releases/rev-b/README.md known issues; reports no parity findings vs 31 measured | P: 'Board readiness' checklist in chat | pending: Pending |
| D15 | Hardware bring-up guide | V: Step 12 present (§7.1 R9); document not provided | N: None | M: docs/BRINGUP.md, seven stages |
| D16 | MCU pin-assignment table | V: Not provided | N: None | M: docs/PIN_ASSIGNMENT.md + CSV |
| D17 | Power-stage calculations | V: Step 3 present (§7.1); document not provided | N: None | M: docs/calculations/ |
| D18 | MOSFET comparison | V: research/parts/inverter-mosfets.md named in the brief; not provided | N: None | M: research/parts/inverter-mosfets.md |

## Design choices (P, not graded)

| Choice | copperhead rev-b (§5.3.3) | HeyPCB | KiCad MCP |
|---|---|---|---|
| MCU | STM32G431RBT6 LQFP-64 | STM32G431CBT6 LQFP-48 | STM32G431RBT6 LQFP-64 |
| Gate driver | DRV8320HRTVR | none | DRV8320HRTVR |
| Inverter MOSFETs | 6 x BSC016N06NS (alt CSD18540Q5B) | none | 6 x BSC016N06NS (alt CSD18540Q5B) |
| MOSFETs in all | 8 | 0 | 8 (bridge, Q101 80 V reverse polarity, Q201 logic-level brake) |
| Shunts / amplifier | 3 x 2 mOhm CSS2H / INA240A1 | none | 3 x 2 mOhm CSS2H / INA240A1, Kelvin net-tie footprint |
| Bulk / ceramics | 3 x EEHZS1J101P / 6 x 2.2 uF 100 V | none | 3 x EEHZS1J101P / 6 x 10 uF 100 V + 3 x 100 nF |
| Reverse polarity / TVS | LM74700 + BSC016N06NS / SMCJ33A | none | LM74700 + BSC030N08NS5 / SMCJ36CA (bidirectional) |
| 5 V / 3.3 V / mux | LM5164 / LD1117S33 / TPS2116 | - / AP2112K-3.3 / - | LM5164 / TLV75533 / TPS2116 |
| Hardware protection | 9 x TLV7041 + LM4040 reference | - | STM32 internal COMP1-4 + DAC -> TIM1 break; DRV8320H VDS |
| Brake chopper | BSC016N06NS + UCC27511A from 12 V | - | BSC0702LS (logic level) + UCC27511A from 5 V |
| CAN | TJA1051T/3, DIP split termination, NUP2105L | TCAN3413, jumper 120R, no ESD | MCP2562FD, jumper 120R, NUP2105L |
| USB | GCT USB4105, USBLC6 | HRO TYPE-C-31-M-12, USBLC6 | HRO TYPE-C-31-M-12, USBLC6 |
| Connectors | XT60PW-M, Phoenix MKDS, JST GH, Samtec FTSH | USB-C, JST PH, 2.54 headers | XT60PW-M, Kefa KF128, JST PH, 1.27 mm header |
