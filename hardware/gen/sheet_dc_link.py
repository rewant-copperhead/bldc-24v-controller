"""DC-link sheet (02_dc_link.kicad_sch): bulk capacitors, bus-voltage divider and brake chopper.

Bulk: 3 x Panasonic EEHZS1J101P (REQUIREMENTS; calc/dc_link.py). The bridge ceramics sit at each
leg on the inverter sheet.
Divider: 100 k / 5.62 k 1 % + 2.2 nF C0G (DECISIONS D7) to VBUS_SENSE (ADC and COMP3).
Brake chopper: logic-level Infineon BSC0702LS (60 V, 3.9 mOhm max at VGS 4.5 V, SuperSO8 pins S 1-3,
G 4, D 5-8) switches the external resistor from VBUS to ground, driven from +5V by a TI UCC27511A
(VDD 4.5-18 V; IN+ 2.2-2.4 V rising threshold, so the MCU's 3.3 V drives it; IN- to GND for
non-inverting use; 0.1 uF + 1 uF on VDD per its datasheet). A 100 V 5 A Schottky freewheels the
resistor's inductance. The external brake resistor must be at least 2 ohm so that 38 V gives no more
than 19 A, inside the 20 A switch target.
Run:
  python3 hardware/gen/sheet_dc_link.py > /tmp/dcl.json && python3 hardware/gen/apply.py /tmp/dcl.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "02_dc_link.kicad_sch"

PARTS = {
    "BULK": ("C571247", "Panasonic", "EEHZS1J101P"),
    "100k_0603": ("C25803", "UNI-ROYAL", "0603WAF1003T5E"),
    "5k62_0603": ("C23188", "UNI-ROYAL", "0603WAF5621T5E"),
    "2n2_C0G": ("C2987940", "Murata", "GRM1555C1H222GA01D"),
    "Q_BRAKE": ("C501503", "Infineon Technologies", "BSC0702LS"),
    "UCC27511A": ("C2676982", "Texas Instruments", "UCC27511ADBVR"),
    "SS510": ("C65010", "MDD Microdiode", "SS510"),
    "TERM2": ("C474952", "Cixi Kefa", "KF128-5.08-2P-AA"),
    "100nF": ("C1525", "Samsung Electro-Mechanics", "CL05B104KO5NNNC"),
    "1uF": ("C52923", "Samsung Electro-Mechanics", "CL05A105KA5NQNC"),
    "10R": ("C25077", "UNI-ROYAL", "0402WGF100JTCE"),
    "100k": ("C25741", "UNI-ROYAL", "0402WGF1003TCE"),
}

comps, part_of = [], {}
for i in range(3):
    ref = f"C20{i + 1}"
    comps.append(comp("Device:C_Polarized", ref, "100uF 63V", "Capacitor_SMD:CP_Elec_10x12.5",
                      40 + i * 22, 70, {"1": "VBUS", "2": "GND"}))
    part_of[ref] = "BULK"

comps += [
    comp("Device:R", "R201", "100k", "Resistor_SMD:R_0603_1608Metric", 140, 60, {"1": "VBUS", "2": "VBUS_SENSE"}),
    comp("Device:R", "R202", "5.62k", "Resistor_SMD:R_0603_1608Metric", 140, 100, {"1": "VBUS_SENSE", "2": "GND"}),
    comp("Device:C", "C204", "2.2nF C0G", FP["C0402"], 160, 100, {"1": "VBUS_SENSE", "2": "GND"}),
]
part_of.update({"R201": "100k_0603", "R202": "5k62_0603", "C204": "2n2_C0G"})

# Brake chopper
comps += [
    comp("Connector:Screw_Terminal_01x02", "J201", "Brake resistor",
         "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
         350, 120, {"1": "VBUS", "2": "BRAKE_SW"}),
    comp("Device:D_Schottky", "D201", "SS510", "Diode_SMD:D_SMA", 310, 100, {"1": "VBUS", "2": "BRAKE_SW"}, rot=90),
    comp("bldc:BSC0702LS", "Q201", "BSC0702LS", "Package_SON:Infineon_PG-TDSON-8_6.15x5.15mm", 290, 150,
         {"5": "BRAKE_SW", "4": "BRAKE_G", "1": "GND", "2": "GND", "3": "GND"}),
    comp("Driver_FET:UCC27511ADBV", "U201", "UCC27511A", "Package_TO_SOT_SMD:SOT-23-6", 200, 150,
         {"1": "+5V", "4": "GND", "6": "BRAKE_PWM", "5": "GND", "2": "BRAKE_OUTH", "3": "BRAKE_OUTL"}),
    comp("Device:R", "R203", "10R", FP["R0402"], 240, 140, {"1": "BRAKE_OUTH", "2": "BRAKE_G"}, rot=90),
    comp("Device:R", "R204", "10R", FP["R0402"], 240, 160, {"1": "BRAKE_OUTL", "2": "BRAKE_G"}, rot=90),
    comp("Device:R", "R205", "100k", FP["R0402"], 262, 175, {"1": "BRAKE_G", "2": "GND"}),
    comp("Device:C", "C205", "100nF", FP["C0402"], 180, 185, {"1": "+5V", "2": "GND"}),
    comp("Device:C", "C206", "1uF", FP["C0402"], 200, 185, {"1": "+5V", "2": "GND"}),
]
part_of.update({"J201": "TERM2", "D201": "SS510", "Q201": "Q_BRAKE", "U201": "UCC27511A",
                "R203": "10R", "R204": "10R", "R205": "100k", "C205": "100nF", "C206": "1uF"})

finish(SCH, comps, PARTS, part_of,
       field_positions={"U201": {"Reference": (200, 168), "Value": (200, 171)},
                        "J201": {"Reference": (357, 108), "Value": (357, 105)},
                        "D201": {"Reference": (319, 99), "Value": (319, 102)},
                        "Q201": {"Reference": (298, 145), "Value": (298, 155)}})
