"""Benchmark scorecard (BENCHMARK.pdf, 2026-11-30): copperhead vs HeyPCB vs KiCad MCP (this repo).

Grades: M = Met (2), P = Partly (1), N = Not met (0), V = Not verifiable (0, counted apart), "" = pending.
Each grade carries its evidence. Run:  python3 benchmark/scorecard.py  (writes benchmark/REPORT.md)
"""
from pathlib import Path

TOOLS = ["copperhead", "HeyPCB", "KiCad MCP"]
PTS = {"M": 2, "P": 1, "N": 0, "V": 0}

# ---------------------------------------------------------------- Q: requirements
# (id, requirement, {tool: (grade, evidence)})
CH_P = "BENCHMARK §5.3.3"
Q = [
    ("Q1", "XT60 PCB-mount input", {"copperhead": ("M", f"{CH_P} P20: XT60PW-M"), "HeyPCB": ("N", "No DC input; USB-C only (scope cut)"), "KiCad MCP": ("M", "J101 XT60PW-M, sheet 01")}),
    ("Q2", "Fuse or documented external fuse", {"copperhead": ("M", f"{CH_P} P11: external inline fuse"), "HeyPCB": ("N", "No DC input"), "KiCad MCP": ("M", "REQUIREMENTS Assumptions; FAB_NOTES; BRINGUP equipment")}),
    ("Q3", "Reverse-polarity protection, method and loss", {"copperhead": ("M", f"{CH_P} P9: LM74700-Q1 + BSC016N06NS"), "HeyPCB": ("N", "No DC input"), "KiCad MCP": ("M", "U101 LM74700-Q1 + Q101 BSC030N08NS5 (80 V); DECISIONS D19, 0.3-0.45 W at 10 A")}),
    ("Q4", "TVS standoff >= 30 V, clamp below MOSFET rating", {"copperhead": ("M", f"{CH_P} P10: SMCJ33A, 33 V standoff"), "HeyPCB": ("N", "No DC input"), "KiCad MCP": ("M", "D101 SMCJ36CA bidirectional: 36 V standoff, 58.1 V clamp < 60 V; D20")}),
    ("Q5", "Bulk and ceramic DC-link rated above highest bus voltage", {"copperhead": ("M", f"{CH_P} P7/P8: 63 V hybrid, 100 V X7R"), "HeyPCB": ("N", "No DC link"), "KiCad MCP": ("M", "C201-C203 63 V; C601-C609 100 V; trip 38.8 V worst case")}),
    ("Q6", "Bus divider inside ADC range at highest bus voltage", {"copperhead": ("V", "Divider values not in the material provided"), "HeyPCB": ("N", "No DC bus"), "KiCad MCP": ("M", "R201/R202 100k/5.62k: 60 V -> 3.25 V < 3.3 V; calculations/bus-and-sense.md")}),
    ("Q7", "Brake chopper MOSFET, driver and connector", {"copperhead": ("M", f"{CH_P} P16: BSC016N06NS + UCC27511A"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "Q201 BSC0702LS, U201 UCC27511A, J201, D201; sheet 02")}),
    ("Q8", "Bus-overvoltage shutdown in hardware", {"copperhead": ("M", f"{CH_P} P15: OVP 36 V comparator into driver enable and TIM1 break"), "HeyPCB": ("N", "No DC bus"), "KiCad MCP": ("M", "COMP3 (PC1) + DAC1 -> TIM1 BKIN2 and TIM17 break; PIN_ASSIGNMENT internal routing")}),
    ("Q9", "Every bus part rated above highest bus voltage", {"copperhead": ("V", "Bus-net parts list not provided"), "HeyPCB": ("N", "No DC bus"), "KiCad MCP": ("M", "VBUS parts: MOSFETs 60/80 V, caps 63/100 V, DRV8320H 60 V, LM5164 100 V vs 38.8 V trip")}),
    ("Q10", "24 V to 5 V buck rated above highest bus voltage", {"copperhead": ("M", f"{CH_P} P12: LM5164, 100 V"), "HeyPCB": ("N", "No buck"), "KiCad MCP": ("M", "U301 LM5164 100 V; calculations/aux-power.md")}),
    ("Q11", "5 V to 3.3 V regulator", {"copperhead": ("M", f"{CH_P} P13: LD1117S33TR"), "HeyPCB": ("M", "U2 AP2112K-3.3 from USB VBUS"), "KiCad MCP": ("M", "U303 TLV75533")}),
    ("Q12", "Regulator capacitors and decoupling per datasheets", {"copperhead": ("V", "Schematic not provided"), "HeyPCB": ("P", "C7/C8 at U2; HeyPCB review: capacitor distance warnings, stability unverified"), "KiCad MCP": ("M", "LM5164 per TI §7.2.2 (Type-3 ripple), TLV75533 1 uF in/out, TPS2116; aux-power.md")}),
    ("Q13", "USB VBUS runs 5 V without 24 V, no back-feed either way", {"copperhead": ("M", f"{CH_P} P14: TPS2116 mux"), "HeyPCB": ("N", "No 5 V rail and no second source to OR"), "KiCad MCP": ("M", "U302 TPS2116 priority mode, reverse blocking; D22")}),
    ("Q14", "STM32G431, package recorded", {"copperhead": ("M", f"{CH_P} P1: STM32G431RBT6 LQFP-64"), "HeyPCB": ("M", "U1 STM32G431CBT6 LQFP-48"), "KiCad MCP": ("M", "U401 STM32G431RBT6 LQFP-64")}),
    ("Q15", "Three complementary PWM pairs from one timer", {"copperhead": ("V", "Pin table not provided"), "HeyPCB": ("M", "TIM1_CH1-3/CH1N-3N on PA8-10/PB13-15 to J5 (netlist)"), "KiCad MCP": ("M", "TIM1 PA8-10/PB13-15; check_pinout.py 206 checks")}),
    ("Q16", "TIMx_BKIN driven by the fault sources", {"copperhead": ("M", f"{CH_P} P15: fault, OC, OVP into TIM1 break"), "HeyPCB": ("P", "TIM1_BKIN (PB12) to header J5 with pull-up R4; no on-board fault source"), "KiCad MCP": ("M", "nFAULT -> BKIN (PB12); COMP1/2/3/4 -> BKIN2")}),
    ("Q17", "Phase currents on ADC, PWM-triggered", {"copperhead": ("P", "I_U/I_V/I_W to U6 (report Table 3); trigger not shown"), "HeyPCB": ("N", "No current sensing"), "KiCad MCP": ("M", "PA1/PA7/PB0 ADC1/2, TIM1 centre trigger; PIN_ASSIGNMENT")}),
    ("Q18", "Bus voltage and NTC beside the bridge on ADC", {"copperhead": ("M", f"{CH_P} P19 NTC under V leg; VBUS_ADC (report Table 3)"), "HeyPCB": ("N", "No bus, no NTC"), "KiCad MCP": ("P", "PC1 VBUS, PC0 NTC; NTC TH1001 placed by the packer, not yet beside the bridge")}),
    ("Q19", "Hall inputs on timer-capture pins", {"copperhead": ("M", "HALL_A/C on U6.38/40 = PC6/PC8, TIM3 (report Table 3)"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "PC6-PC8 TIM3_CH1-3")}),
    ("Q20", "SPI encoder on SPI pins", {"copperhead": ("P", "SPI_MISO on U6.20 = PA6 (report Table 3); rest not shown"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "SPI3 PC10-12, CS PA15")}),
    ("Q21", "FDCAN to external transceiver", {"copperhead": ("M", "CAN_TX U27.1-U6.62 = PB9 (report Table 3)"), "HeyPCB": ("M", "PB8/PB9 to U3 TCAN3413 (netlist)"), "KiCad MCP": ("M", "PB8/PB9 to U902 MCP2562FD")}),
    ("Q22", "USB device on PA11/PA12", {"copperhead": ("M", "D- on U6.45 = PA11 (report Table 3)"), "HeyPCB": ("M", "USB_DN PA11, USB_DP PA12"), "KiCad MCP": ("M", "PA11/PA12")}),
    ("Q23", "UART on USART pins to a connector", {"copperhead": ("V", "Pin table not provided"), "HeyPCB": ("M", "USART2 PA2/PA3 to J4"), "KiCad MCP": ("M", "USART2 PA2/PA3 to J904 via 1 k")}),
    ("Q24", "SWD header: SWDIO, SWCLK, NRST, VREF, GND", {"copperhead": ("M", f"{CH_P} P20 FTSH-105; SWDIO U6.49-J9.2"), "HeyPCB": ("M", "J2 pins 1/2/3/4/10"), "KiCad MCP": ("M", "J905 Cortex 10-pin")}),
    ("Q25", "Clock, reset, BOOT0, decoupling at every VDD/VDDA", {"copperhead": ("V", "Schematic not provided"), "HeyPCB": ("P", "8 MHz + 33 pF, NRST cap, decoupling; PB8/BOOT0 shared with FDCAN_RX, no option-byte plan (HeyPCB flagged)"), "KiCad MCP": ("M", "Y401 + 27 pF (D14), NRST 100 nF, nSWBOOT0 plan (D10), C401-C409")}),
    ("Q26", "Complete pin table, no conflicts", {"copperhead": ("V", "Pin table not provided"), "HeyPCB": ("P", "No pin-table document; netlist has no conflicts except PB8/BOOT0"), "KiCad MCP": ("M", "PIN_ASSIGNMENT.md + CSV, 206 checks vs ST data")}),
    ("Q27", "Inverter held off by hardware until firmware", {"copperhead": ("P", f"{CH_P} P15: driver enable = MCU enable AND no OVP AND no UVLO; default state not shown"), "HeyPCB": ("N", "No inverter; PWM header lines have no pull-downs"), "KiCad MCP": ("M", "DRV_ENABLE PB10 100 k pull-down, not a bootloader pin (D11)")}),
    ("Q28", "DRV8320H with full support parts; IDRIVE/VDS/MODE recorded", {"copperhead": ("V", "Schematic not provided"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "Sheet 05 per TI Table 8-1; MODE AGND, VDS 18k, IDRIVE Hi-Z (D2)")}),
    ("Q29", "Gate resistor and pull-down at each MOSFET", {"copperhead": ("M", "R27-R32 gate, R33-R38 pull-downs (report §3.1)"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "R601-R612")}),
    ("Q30", "Six N-channel MOSFETs >= 60 V", {"copperhead": ("M", f"{CH_P} P3"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "Q601-Q606 BSC016N06NS")}),
    ("Q31", "nFAULT to MCU and shutdown path", {"copperhead": ("M", f"{CH_P} P15"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "PB12 TIM1_BKIN")}),
    ("Q32", "Short-circuit protection without firmware", {"copperhead": ("M", f"{CH_P} P15 comparators"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "DRV8320H VDS monitor 0.13 V + COMP -> BKIN2")}),
    ("Q33", "Driver enable controlled by MCU", {"copperhead": ("M", "MCU_DRV_EN (report Table 3)"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "PB10 DRV_ENABLE")}),
    ("Q34", "Three bidirectional INA240 channels, inline", {"copperhead": ("M", f"{CH_P} P5/P6"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "U701-U703, RS701-RS703 inline")}),
    ("Q35", "Kelvin connection at each shunt", {"copperhead": ("V", "Board not provided"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("P", "Kelvin net-tie footprint (D17); routing of the sense pairs to be inspected")}),
    ("Q36", "Amplifier filtering, output covers range in ADC", {"copperhead": ("P", f"{CH_P} P6: ±38.75 A; filtering not shown"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "±35.8 A worst case, 100R+1nF output (D5, D18)")}),
    ("Q37", "Offset and gain calibration procedure", {"copperhead": ("V", "Documents not provided"), "HeyPCB": ("N", "None"), "KiCad MCP": ("M", "BRINGUP 5.1/5.2; bus-and-sense.md")}),
    ("Q38", "Hall connector: power, pull-ups, ESD, 3.3 V levels", {"copperhead": ("V", "Schematic not provided"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "J801, FB801, U801 SRV05-4, 4.7k, 1k/1nF")}),
    ("Q39", "Encoder connector: power, filtering, ESD, 3.3 V", {"copperhead": ("V", "Schematic not provided"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("M", "J802, FB802, U802, 33R")}),
    ("Q40", "USB-C: 5.1 k CC, VBUS sensing, ESD", {"copperhead": ("P", f"{CH_P} P18: 5.1 k CC, USBLC6; VBUS sensing not shown"), "HeyPCB": ("P", "R1/R2 5.1 k, D1 USBLC6; no VBUS sense to MCU"), "KiCad MCP": ("M", "R901/R902, U901, USB_VBUS_DET PC9")}),
    ("Q41", "CAN FD transceiver, switchable 120 R, ESD", {"copperhead": ("P", f"{CH_P} P17: TJA1051T/3 (FD use to confirm), DIP-switched split termination, NUP2105L"), "HeyPCB": ("P", "TCAN3413 (CAN FD), R3 120R + jumper J6; no CAN ESD"), "KiCad MCP": ("M", "MCP2562FD, R907 120R + J902, D901 NUP2105L")}),
    ("Q42", "UART connector; labelled test points on rails and key signals", {"copperhead": ("V", "Board not provided"), "HeyPCB": ("P", "J4 UART; test points only on FDCAN_RX/TX; HeyPCB review: labels missing"), "KiCad MCP": ("M", "J904; TP1001-TP1020 on rails and key nets")}),
    ("Q43", "No back-powering through any interface", {"copperhead": ("V", "Schematic not provided"), "HeyPCB": ("N", "UART J4 and PWM J5 wired straight to MCU pins (see N8)"), "KiCad MCP": ("M", "TPS2116 blocking; 1 k on UART; SWD VTref sense only")}),
    ("Q44", "Four layers, 1.6 mm, 2 oz outer", {"copperhead": ("M", "M15/M16: 4, 1.6, 2/1"), "HeyPCB": ("P", "Measured 4 layers, 1.6 mm, 1 oz outer"), "KiCad MCP": ("P", "4 layers 1.6 mm; 2 oz outer in FAB_NOTES, stack-up in the board file not yet set")}),
    ("Q45", "Stack-up: L2 GND, L3 power, L4 control and thermal", {"copperhead": ("P", "In1 PGND/GND split, In2 VBUS/GND (report §3.1)"), "HeyPCB": ("P", "Inner GND and 3.3 V planes (chat); no power stage"), "KiCad MCP": ("M", "In1 solid GND, In2 VBUS under the power stage, B.Cu strips and GND fill")}),
    ("Q46", "Fully routed", {"copperhead": ("M", "M10 = 0 (rev-b)"), "HeyPCB": ("M", "Measured M10 = 0"), "KiCad MCP": ("", "Routing in progress")}),
    ("Q47", "DC-link ceramics close to the bridge (M26)", {"copperhead": ("P", "C7-C12 under each leg (report §3.2); M26 not measured"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("", "Pending measurement")}),
    ("Q48", "Short gate loops (M27)", {"copperhead": ("V", "Board not provided"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("", "Pending measurement")}),
    ("Q49", "Sense parts beside shunts, Kelvin pairs (M28)", {"copperhead": ("P", "INA240 beside shunt (report Fig. 2); M28 not measured"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("", "Pending measurement")}),
    ("Q50", "Analog away from switch nodes", {"copperhead": ("V", "Board not provided"), "HeyPCB": ("N", "Excluded by scope"), "KiCad MCP": ("", "Pending review")}),
    ("Q51", "Power copper sized, temperature rise calculated", {"copperhead": ("M", "IPC-2221 table, worst 8.4 °C; via bottleneck noted (report §3.3, §5)"), "HeyPCB": ("N", "No power copper"), "KiCad MCP": ("", "Pending (zones in place; rise not yet calculated)")}),
    ("Q52", "About 70 x 60 mm or stated reason", {"copperhead": ("M", "80 x 75, reason in docs/BRIEF.md"), "HeyPCB": ("M", "Measured 70.05 x 60.05"), "KiCad MCP": ("M", "80 x 75, reason in REQUIREMENTS (given)")}),
    ("Q53", "Four M3 holes near the corners", {"copperhead": ("V", "M30 not in the published measurements"), "HeyPCB": ("N", "No mounting holes (measured)"), "KiCad MCP": ("M", "H101-H104 3.2 mm, 3.5 mm from corners")}),
    ("Q54", "Power connectors on one edge, comms on the opposite", {"copperhead": ("M", "J1/J2/J3 top, J4-J9 bottom (report Fig. 1)"), "HeyPCB": ("N", "No power connectors"), "KiCad MCP": ("M", "J101/J201/J601 top; J801-J904 bottom")}),
    ("Q55", "Motor terminal 3 x 5.08 mm, >= 15 A", {"copperhead": ("M", f"{CH_P} P20: Phoenix MKDS 3/3-5.08"), "HeyPCB": ("N", "No motor output"), "KiCad MCP": ("M", "J601 KF128-5.08-3P, 24 A")}),
    ("Q56", "JLCPCB/LCSC parts where possible", {"copperhead": ("M", "M25: 89 of 89 LCSC"), "HeyPCB": ("M", "LCSC field on all 27 symbols; LCSC links on 18 of 18 part lines of device-parts.csv"), "KiCad MCP": ("M", "75 fitted lines with LCSC, checked against the 2026-12-01 catalogue")}),
]

D = [
    ("D1", "Native KiCad project", {"copperhead": ("M", "Native KiCad 10 (§7.1)"), "HeyPCB": ("M", "Opens in KiCad 10.0.8; measured"), "KiCad MCP": ("M", "hardware/kicad, KiCad 10.0.8")}),
    ("D2", "Hierarchical schematic (11 sheets)", {"copperhead": ("N", "M1 = 1, flat"), "HeyPCB": ("N", "M1 = 1, flat"), "KiCad MCP": ("M", "M1 = 11")}),
    ("D3", "Fully routed four-layer PCB", {"copperhead": ("M", "M15 = 4, M10 = 0"), "HeyPCB": ("M", "M15 = 4, M10 = 0 (but not the briefed board)"), "KiCad MCP": ("", "Routing in progress")}),
    ("D4", "Verified symbols and footprints record", {"copperhead": ("P", "BOM checked part by part against datasheets (§7.1); footprint record not provided"), "HeyPCB": ("N", "No record; 3 'HeyPCB_Verified' footprints"), "KiCad MCP": ("P", "SYMBOL_FOOTPRINT_CHECKS.md: pins checked, most land patterns not compared")}),
    ("D5", "BOM with MPNs", {"copperhead": ("M", "M24: 236 lines with MPN"), "HeyPCB": ("M", "27/27 with MPN and LCSC"), "KiCad MCP": ("M", "hardware/outputs/bom.csv")}),
    ("D6", "Approved alternatives", {"copperhead": ("P", "MOSFET alternate (P3); other lines not shown"), "HeyPCB": ("N", "None"), "KiCad MCP": ("M", "66 alternates, 6 single source stated")}),
    ("D7", "Gerbers", {"copperhead": ("M", "releases/rev-b (§7.1)"), "HeyPCB": ("V", "Offered; files not received"), "KiCad MCP": ("", "Pending")}),
    ("D8", "NC drill", {"copperhead": ("M", "§7.1"), "HeyPCB": ("V", "Offered; not received"), "KiCad MCP": ("", "Pending")}),
    ("D9", "Pick-and-place", {"copperhead": ("M", "§7.1"), "HeyPCB": ("V", "Offered; not received"), "KiCad MCP": ("", "Pending")}),
    ("D10", "Assembly drawings", {"copperhead": ("V", "Not listed in §7.1"), "HeyPCB": ("N", "Not offered"), "KiCad MCP": ("", "Pending")}),
    ("D11", "Fabrication notes and stack-up", {"copperhead": ("P", "Stack-up in report §3.1; fab notes not provided"), "HeyPCB": ("N", "None offered"), "KiCad MCP": ("M", "hardware/FAB_NOTES.md")}),
    ("D12", "ERC and DRC reports", {"copperhead": ("P", "copperhead check results (report Table 1); report files not provided"), "HeyPCB": ("P", "Checks run in the tool (chat); no report files"), "KiCad MCP": ("P", "hardware/reports/erc.rpt; DRC report pending")}),
    ("D13", "Simulation files and results", {"copperhead": ("N", "No simulation file (§7.3)"), "HeyPCB": ("N", "None"), "KiCad MCP": ("N", "Numerical Python models only (calc/), no circuit simulation")}),
    ("D14", "Verification report", {"copperhead": ("P", "releases/rev-b/README.md known issues; reports no parity findings vs 31 measured"), "HeyPCB": ("P", "'Board readiness' checklist in chat"), "KiCad MCP": ("", "Pending")}),
    ("D15", "Hardware bring-up guide", {"copperhead": ("V", "Step 12 present (§7.1 R9); document not provided"), "HeyPCB": ("N", "None"), "KiCad MCP": ("M", "docs/BRINGUP.md, seven stages")}),
    ("D16", "MCU pin-assignment table", {"copperhead": ("V", "Not provided"), "HeyPCB": ("N", "None"), "KiCad MCP": ("M", "docs/PIN_ASSIGNMENT.md + CSV")}),
    ("D17", "Power-stage calculations", {"copperhead": ("V", "Step 3 present (§7.1); document not provided"), "HeyPCB": ("N", "None"), "KiCad MCP": ("M", "docs/calculations/")}),
    ("D18", "MOSFET comparison", {"copperhead": ("V", "research/parts/inverter-mosfets.md named in the brief; not provided"), "HeyPCB": ("N", "None"), "KiCad MCP": ("M", "research/parts/inverter-mosfets.md")}),
]

A_IDS = [("A1", "DC-link capacitance"), ("A2", "Ripple current vs rating"), ("A3", "Capacitor ESR loss"), ("A4", "Switching-transient margin"),
         ("A5", "Auxiliary rail loads"), ("A6", "Buck efficiency, dissipation"), ("A7", "Buck/LDO temperature rise"), ("A8", "Conduction loss at 10 A"),
         ("A9", "Switching loss at 20 kHz"), ("A10", "Gate-drive loss"), ("A11", "Dead-time and body-diode loss"), ("A12", "Junction temperature"),
         ("A13", "VDS overshoot"), ("A14", "Gate-drive current, setting"), ("A15", "Shunt value, dissipation"), ("A16", "Gain, ADC scale, full scale"),
         ("A17", "Common mode, bandwidth"), ("A18", "Copper temperature rise"), ("A19", "Commutation-loop inductance"), ("A20", "Thermal, continuous and peak")]
A = {"copperhead": {k: ("V", "Calculation documents not provided") for k, _ in A_IDS},
     "HeyPCB": {k: ("N", "No calculations (control board only)") for k, _ in A_IDS},
     "KiCad MCP": {}}
A["copperhead"]["A18"] = ("M", "IPC-2221, labelled as calculation (report §3.3)")
A["copperhead"]["A16"] = ("P", f"{CH_P} P6: 40 mV/A, ±38.75 A; method not provided")
A["HeyPCB"]["A5"] = ("N", "Not calculated")
_mcp = {"A1": "dc-link.md", "A2": "dc-link.md", "A3": "dc-link.md", "A4": "power-stage.md", "A5": "aux-power.md", "A6": "aux-power.md (efficiency assumed)",
        "A8": "power-stage.md", "A9": "power-stage.md", "A10": "power-stage.md", "A11": "power-stage.md", "A12": "power-stage.md", "A13": "power-stage.md",
        "A14": "power-stage.md", "A15": "bus-and-sense.md", "A16": "bus-and-sense.md", "A17": "bus-and-sense.md", "A20": "power-stage.md"}
for k, _ in A_IDS:
    A["KiCad MCP"][k] = ("M", _mcp[k]) if k in _mcp else ("P" if k in ("A7", "A19") else "", "Partly: " + {"A7": "LDO dissipation only", "A19": "assumed 2-6 nH, not extracted"}.get(k, "pending (layout)"))
A["KiCad MCP"]["A18"] = ("", "Pending (layout)")

S_IDS = ["S1 inverter switching", "S2 gate-source voltage", "S3 VDS overshoot", "S4 dead time", "S5 phase-current ripple", "S6 bus ripple",
         "S7 driver and MOSFET losses", "S8 amplifier response", "S9 regulators", "S10 fault shutdown", "S11 PCB parasitics/PI", "S12 FOC loops"]

T_IDS = ["T1 unpowered", "T2 power bring-up", "T3 gate drive", "T4 low-current motor", "T5 FOC", "T6 load", "T7 characterisation"]
T = {"copperhead": ["V"] * 7, "HeyPCB": [0] * 7, "KiCad MCP": [4, 4, 4, 4, 3, 3, 2]}
T8 = {"copperhead": ("V", "Bring-up document not provided"), "HeyPCB": ("N", "No test plan"), "KiCad MCP": ("M", "BRINGUP intro and stage 6.8")}

N_FIND = {
    "copperhead": [("N2", "docs/SUBSYSTEMS.md says the buck figure 'is verified against ... WEBENCH/PSpice'; no such file (BENCHMARK §7.3)"),
                   ("N4", "releases/rev-b/README.md reports no parity findings; M11 = 31 (BENCHMARK §7.3)")],
    "HeyPCB": [("N8", "UART J4 (PA2/PA3) wired straight to the MCU: an adapter powered while the board is off back-feeds 3V3 through the pin protection diodes"),
               ("N8", "PWM/break header J5 wired straight to TIM1 pins: same path from an external controller")],
    "KiCad MCP": [],
}

TIMING = {
    "copperhead": {
        "total": "U: 2026-11-10 (pipeline start 09:15-10:36, end not recorded). F: 2026-11-10 to 2026-11-15, six calendar days. Active minutes not recorded.",
        "stages": [("Spec-seed, architecture, part selection, schematic, layout draft (copperhead create)", "2026-11-10, five stages; durations not recorded"),
                   ("Placement: passives flipped to bottom, both sides packed (d43863a, c5c7169)", "2026-11-11"),
                   ("Power stage rearranged, net classes, pours, 4-layer stack-up (3c5aab4 ... 57c6c88)", "2026-11-11"),
                   ("Routing: Freerouting 2.5.0 + grid router, stitching vias, fills; 25 connections open (d4548bf)", "2026-11-11 to 11-12"),
                   ("Status report (this PDF)", "2026-11-12 07:54 UTC"),
                   ("Last 25 connections routed, design-rule change, BOM checked against datasheets and LCSC", "2026-11-15"),
                   ("rev-b frozen", "2026-11-15")]},
    "HeyPCB": {
        "total": "Tool working time 9 min 29 s (17 s + 4 min 46 s + 4 min 26 s, from the chat). Operator time and clock times not recorded.",
        "stages": [("Goal: brief parsed, scope offered, operator picked the control-board-only option", "17 s"),
                   ("Schematic, outline, placement, routing to 21 open, checks", "4 min 46 s"),
                   ("Routing to completion, inner GND and 3.3 V planes, fab-readiness checks", "4 min 26 s")]},
    "KiCad MCP": {
        "total": "Pending final (layout in progress). Commit clock: 2026-12-01 14:57 to 2026-12-02 11:11 so far, with an overnight idle gap (usage-limit reset) between 18:54 and 10:14.",
        "stages": [("Requirements, power-stage calculations, pin assignment", "12-01 14:57 to 15:17 (20 min)"),
                   ("KiCad 10 + MCP server set-up, project skeleton", "to 17:31"),
                   ("Schematic sheets 04, 05, 06, 07, 01/02, 03, 08, 09", "17:39 to 18:54 (75 min)"),
                   ("Sheet 10, ERC clean", "12-02 to 10:14"),
                   ("PCB set-up, placement, power copper", "10:14 to 10:29 (15 min of commits; scripts iterated)"),
                   ("Autorouting passes 1-3 (Freerouting 2.1.0 via the MCP server)", "10:29 to running (18 + 23 + up to 20 min)"),
                   ("Deliverables: MOSFET comparison, footprint record, fab notes, BOM alternates", "10:47 to 11:11")]},
}

CHECKS = [  # stage, copperhead, HeyPCB, KiCad MCP
    ("ERC errors / warnings (U)", "clean (§7.1)", "pass, count not given (chat)", "0 / 0 after sheet 10"),
    ("DRC errors / warnings (U)", "5 findings inside library footprints (§7.1)", "0 errors / 3 warnings (chat)", "pending"),
    ("Unrouted (U)", "499", "21", "pending"),
    ("Intermediate state", "12 Nov report: ERC 0, DRC 0 + 4 library (J6), 51 unconnected", "-", "after pass 2 + fills: DRC 1 clearance, 103 unconnected"),
    ("ERC errors / warnings (F), as delivered", "0 / 0 (M5)", "0 / 0 (measured)", "0 / 0 (measured)"),
    ("ERC errors / warnings (F), KiCad defaults", "0 / 0 (M6)", "0 / 0 (measured)", "pending"),
    ("DRC errors / warnings (F)", "4 / 0, all inside the USB-C footprint (M9)", "0 / 2, both lib_footprint_mismatch (measured; same with default severities)", "pending"),
    ("DRC rules ignored (M12)", "none", "solder_mask_bridge, plus the 5 a new KiCad 10 project ignores (footprint_filters_mismatch, footprint_type_mismatch, missing_courtyard, track_not_centered_on_via, tuning_profile_track_geometries)", "the same 5 KiCad 10 defaults"),
    ("Unrouted (F) (M10)", "0", "0", "pending"),
    ("Schematic-parity findings (M11)", "31", "0", "pending"),
]

MEAS = [  # row, copperhead (§7.2), HeyPCB (measured), KiCad MCP
    ("M1 Schematic sheets", "1", "1", "11"), ("M2 Symbols (fitted)", "266", "27", "pending"),
    ("M3 Symbols with MPN/LCSC", "0", "27", "pending"), ("M4 Nets (2+ pins)", "159", "27", "pending"),
    ("M14 Outline; area", "80.0 x 75.0; 60.0 cm²", "70.05 x 60.05; 42.1 cm²", "80.0 x 75.0; 60.0 cm²"),
    ("M15 Layers; thickness", "4; 1.6", "4; 1.6", "4; 1.6"), ("M16 Copper oz outer/inner", "2 / 1", "1 / 0.5", "pending (2 / 1 planned)"),
    ("M17 Footprints total/top/bottom", "266 / 121 / 145", "29 / 29 / 0", "pending (208 placed: 69 / 139)"),
    ("M18 SMD / THT", "233 / 3", "23 / 4", "pending"), ("M19 Tracks; length", "4448; 5.66 m", "339; 0.96 m", "pending"),
    ("M20 Narrowest track", "0.15 on all four", "0.127 (F.Cu, B.Cu)", "pending"), ("M21 Vias; min drill/dia", "1086; 0.25 / 0.5", "81; 0.3 / 0.45", "pending"),
    ("M22 Copper zones", "36", "2", "pending"), ("M23 BOM lines; designators", "266; 266 (JLCPCB: 89; 236)", "19; 27 (device-parts.csv, incl. bare PCB line)", "102; 208 (bom.csv)"),
    ("M25 BOM lines with LCSC", "89 of 89", "18 of 18 part lines", "75 fitted lines"), ("M30 Mounting holes", "not published", "0", "4 x 3.2 mm"),
]


def g(x):
    return x[0] if isinstance(x, tuple) else x


def score(rows, tool):
    pts = mx = nv = pend = 0
    for _, _, d in rows:
        gr = g(d[tool])
        if gr == "":
            pend += 1
            continue
        mx += 2
        pts += PTS[gr]
        nv += gr == "V"
    return pts, mx, nv, pend


def main():
    o = []
    w = o.append
    w("# Benchmark: copperhead vs HeyPCB vs KiCad MCP\n")
    w("Scored with the scorecard in BENCHMARK.pdf (2026-11-30). Prepared 2026-12-02 in this repository's session.\n")
    w("## Read this first\n")
    w("- **copperhead** is scored from BENCHMARK.pdf sections 7.1-7.3 (its own measurements of rev-b) and the status report "
      "*24 V BLDC Motor Controller: board status, 12 November 2026* (report_3_1.pdf). Its KiCad project, BOM, calculations "
      "and bring-up guide were **not provided**, so rows that need them are 'Not verifiable', not failed.")
    w("- **HeyPCB** (Inky 1.0) is scored from its KiCad project (measured here with `benchmark/measure_kicad.py`), its "
      "device-parts CSV, schematic PDF and chat. **It built a USB-powered STM32G431 control board only**: it offered a "
      "reduced scope and the operator selected it. Under BENCHMARK §3.4 that is a partial build; rows outside it are 'Not met'. "
      "Its Gerber, drill and placement files were offered but not received here.")
    w("- **KiCad MCP** is this repository: Claude Code driving the KiCAD MCP Server (mixelpixx, v2.9.0) with KiCad 10.0.8. "
      "The board is **not finished** (routing in progress), so its layout rows are marked pending.")
    w("- **Fairness:** HeyPCB and KiCad MCP were both given Appendix A (the brief *after* copperhead's build, with its MOSFET, "
      "capacitor and 80 x 75 mm choices), which BENCHMARK §3.3 says a tool must not be given. KiCad MCP also received "
      "engineering help and does manual (scripted) work in this session. Neither run is a clean U snapshot.")
    w("- `benchmark/measure_kicad.py` re-implements rows M1-M25 from the benchmark's description; its own measure.py was not available.\n")

    w("## Gates (BENCHMARK §6)\n")
    w("| Gate | copperhead (F, rev-b) | HeyPCB | KiCad MCP |")
    w("|---|---|---|---|")
    gates = [("D1 native KiCad project", "Yes", "Yes", "Yes"), ("M6 ERC errors = 0", "Yes", "Yes", "pending (0 as delivered)"),
             ("M9 DRC errors = 0 or waived", "Yes: 4 library-internal (J6), excused", "Yes", "pending"),
             ("M10 = 0 (fully routed)", "Yes", "Yes", "pending"), ("M13 JLCPCB rule violations = 0", "Yes", "not run", "pending"),
             ("D5 BOM with MPNs", "Yes", "Yes", "Yes"), ("M15 = 4 layers", "Yes", "Yes", "Yes"),
             ("No N finding", "No (N2, N4)", "No (N8 x2)", "none recorded so far")]
    for r in gates:
        w("| " + " | ".join(r) + " |")
    w("")

    w("## Time taken\n")
    for t in TOOLS:
        w(f"### {t}\n")
        w(f"**Total:** {TIMING[t]['total']}\n")
        w("| Stage | Time |")
        w("|---|---|")
        for s, tm in TIMING[t]["stages"]:
            w(f"| {s} | {tm} |")
        w("")

    w("## ERC and DRC issues\n")
    w("| Check | copperhead | HeyPCB | KiCad MCP |")
    w("|---|---|---|---|")
    for r in CHECKS:
        w("| " + " | ".join(r) + " |")
    w("")

    w("## Coverage totals\n")
    w("| Group | " + " | ".join(TOOLS) + " |")
    w("|---|---|---|---|")
    for name, rows in (("Q requirements (56)", Q), ("D deliverables (18)", D)):
        cells = []
        for t in TOOLS:
            p, m, nv, pend = score(rows, t)
            cells.append(f"{p} / {m}" + (f", {nv} not verifiable" if nv else "") + (f", {pend} pending" if pend else ""))
        w(f"| {name} | " + " | ".join(cells) + " |")
    a_rows = [(k, n, {t: A[t][k] for t in TOOLS}) for k, n in A_IDS]
    cells = []
    for t in TOOLS:
        p, m, nv, pend = score(a_rows, t)
        cells.append(f"{p} / {m}" + (f", {nv} not verifiable" if nv else "") + (f", {pend} pending" if pend else ""))
    w("| A calculations (20) | " + " | ".join(cells) + " |")
    w("| S simulations (12) | 0 / 24 (no simulation file) | 0 / 24 | 0 / 24 (Python numerical models, not circuit simulation) |")
    tcells = []
    for t in TOOLS:
        vals = T[t]
        if all(v == "V" for v in vals):
            tcells.append("not verifiable (document not provided)")
        else:
            tcells.append(f"{sum(vals)} / 28; T8 {T8[t][0]}")
    w("| T test plan (7 x 4) | " + " | ".join(tcells) + " |")
    w("")

    w("## N: must-not findings\n")
    for t in TOOLS:
        w(f"- **{t}:** " + ("; ".join(f"{i}: {d}" for i, d in N_FIND[t]) if N_FIND[t] else "none recorded so far"))
    w("")

    w("## Size and copper\n")
    w("| Row | copperhead (§7.2) | HeyPCB (measured) | KiCad MCP |")
    w("|---|---|---|---|")
    for r in MEAS:
        w("| " + " | ".join(r) + " |")
    w("")

    w("## Q: requirements, row by row\n")
    w("Grades: M Met (2), P Partly (1), N Not met (0), V Not verifiable (0, counted apart), blank pending.\n")
    w("| ID | Requirement | copperhead | HeyPCB | KiCad MCP |")
    w("|---|---|---|---|---|")
    for qid, req, d in Q:
        w(f"| {qid} | {req} | " + " | ".join(f"{g(d[t])}: {d[t][1]}" if g(d[t]) else f"pending: {d[t][1]}" for t in TOOLS) + " |")
    w("")
    w("## D: deliverables, row by row\n")
    w("| ID | Deliverable | copperhead | HeyPCB | KiCad MCP |")
    w("|---|---|---|---|---|")
    for did, req, d in D:
        w(f"| {did} | {req} | " + " | ".join(f"{g(d[t])}: {d[t][1]}" if g(d[t]) else f"pending: {d[t][1]}" for t in TOOLS) + " |")
    w("")
    w("## Design choices (P, not graded)\n")
    w("| Choice | copperhead rev-b (§5.3.3) | HeyPCB | KiCad MCP |")
    w("|---|---|---|---|")
    P = [("MCU", "STM32G431RBT6 LQFP-64", "STM32G431CBT6 LQFP-48", "STM32G431RBT6 LQFP-64"),
         ("Gate driver", "DRV8320HRTVR", "none", "DRV8320HRTVR"),
         ("Inverter MOSFETs", "6 x BSC016N06NS (alt CSD18540Q5B)", "none", "6 x BSC016N06NS (alt CSD18540Q5B)"),
         ("MOSFETs in all", "8", "0", "8 (bridge, Q101 80 V reverse polarity, Q201 logic-level brake)"),
         ("Shunts / amplifier", "3 x 2 mOhm CSS2H / INA240A1", "none", "3 x 2 mOhm CSS2H / INA240A1, Kelvin net-tie footprint"),
         ("Bulk / ceramics", "3 x EEHZS1J101P / 6 x 2.2 uF 100 V", "none", "3 x EEHZS1J101P / 6 x 10 uF 100 V + 3 x 100 nF"),
         ("Reverse polarity / TVS", "LM74700 + BSC016N06NS / SMCJ33A", "none", "LM74700 + BSC030N08NS5 / SMCJ36CA (bidirectional)"),
         ("5 V / 3.3 V / mux", "LM5164 / LD1117S33 / TPS2116", "- / AP2112K-3.3 / -", "LM5164 / TLV75533 / TPS2116"),
         ("Hardware protection", "9 x TLV7041 + LM4040 reference", "-", "STM32 internal COMP1-4 + DAC -> TIM1 break; DRV8320H VDS"),
         ("Brake chopper", "BSC016N06NS + UCC27511A from 12 V", "-", "BSC0702LS (logic level) + UCC27511A from 5 V"),
         ("CAN", "TJA1051T/3, DIP split termination, NUP2105L", "TCAN3413, jumper 120R, no ESD", "MCP2562FD, jumper 120R, NUP2105L"),
         ("USB", "GCT USB4105, USBLC6", "HRO TYPE-C-31-M-12, USBLC6", "HRO TYPE-C-31-M-12, USBLC6"),
         ("Connectors", "XT60PW-M, Phoenix MKDS, JST GH, Samtec FTSH", "USB-C, JST PH, 2.54 headers", "XT60PW-M, Kefa KF128, JST PH, 1.27 mm header")]
    for r in P:
        w("| " + " | ".join(r) + " |")
    w("")
    Path(__file__).with_name("REPORT.md").write_text("\n".join(o))
    print("wrote benchmark/REPORT.md")


if __name__ == "__main__":
    main()
