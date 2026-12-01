"""Generate the MCU sheet (04_mcu.kicad_sch) from the verified pin table.

Emits the argument JSON for the KiCad MCP server's batch_add_and_connect tool,
so the schematic's MCU connections come from hardware/pinout/stm32g431rbt.csv
and nowhere else. Run:  python3 hardware/gen/sheet_mcu.py > /tmp/mcu.json
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCH = str(ROOT / "hardware/kicad/04_mcu.kicad_sch")
PINS = ROOT / "hardware/pinout/stm32g431rbt.csv"

FP_0402 = {"R": "Resistor_SMD:R_0402_1005Metric", "C": "Capacitor_SMD:C_0402_1005Metric"}

# JLCPCB/LCSC parts chosen for this sheet (all checked in the 2026-12-01 catalogue)
# value -> (LCSC, manufacturer, MPN); all checked in the JLCPCB catalogue of 2026-12-01
PARTS = {
    "STM32G431RBT6": ("C431633", "STMicroelectronics", "STM32G431RBT6"),  # grade 3 not stocked: DECISIONS D1
    "100nF": ("C1525", "Samsung Electro-Mechanics", "CL05B104KO5NNNC"),     # 16 V X7R 0402
    "4.7uF": ("C23733", "Samsung Electro-Mechanics", "CL05A475MP5NRNC"),    # 10 V X5R 0402
    "1uF": ("C52923", "Samsung Electro-Mechanics", "CL05A105KA5NQNC"),      # 25 V X5R 0402
    "27pF": ("C1557", "FH (Guangdong Fenghua)", "0402CG270J500NT"),         # 50 V C0G 0402
    "1k": ("C11702", "UNI-ROYAL", "0402WGF1001TCE"),                         # 1 % 0402
    "100k": ("C25741", "UNI-ROYAL", "0402WGF1003TCE"),                       # 1 % 0402
    "8MHz": ("C115962", "YXC", "X50328MSB2GI"),                              # 20 pF, +/-10 ppm, 5032-2P
    "BLM18PG121SN1D": ("C14709", "Murata", "BLM18PG121SN1D"),                # 120 R @ 100 MHz, 2 A, 0603
    "Yellow": ("C89811", "Foshan NationStar", "NCD0603Y2"),                                # 0603
    "Red": ("C2286", "Hubei KENTO", "KT-0603R"),                             # 0603
}

POWER_NETS = {"+3V3": "power:+3V3", "VDDA": "power:+3.3VA", "GND": "power:GND", "AGND": "power:GND"}
NET_RENAME = {"VDDA": "+3.3VA", "AGND": "GND"}


def comp(symbol, ref, value, fp, x, y, nets, rot=0):
    c = {"symbol": symbol, "reference": ref, "value": value, "position": {"x": x, "y": y}, "nets": nets}
    if fp:
        c["footprint"] = fp
    if rot:
        c["rotation"] = rot
    return c


def main():
    rows = list(csv.DictReader(open(PINS)))
    mcu_nets, no_connect = {}, []
    for r in rows:
        net = NET_RENAME.get(r["net"], r["net"])
        if net == "NC":
            no_connect.append(r["pin"])
            continue
        mcu_nets[r["pin"]] = net

    comps = [comp("MCU_ST_STM32G4:STM32G431RBTx", "U401", "STM32G431RBT6",
                  "Package_QFP:LQFP-64_10x10mm_P0.5mm", 120, 150, mcu_nets)]

    x0, y0, dx = 220, 50, 17.78
    caps = [
        ("C401", "100nF", "+3V3", "GND"), ("C402", "100nF", "+3V3", "GND"),
        ("C403", "100nF", "+3V3", "GND"), ("C404", "100nF", "+3V3", "GND"),
        ("C405", "4.7uF", "+3V3", "GND"), ("C406", "100nF", "+3V3", "GND"),   # C406: VBAT
        ("C407", "1uF", "+3.3VA", "GND"), ("C408", "100nF", "+3.3VA", "GND"),  # VDDA
        ("C409", "100nF", "+3.3VA", "GND"),                                   # VREF+
        ("C410", "100nF", "NRST", "GND"),
    ]
    for i, (ref, val, a, b) in enumerate(caps):
        comps.append(comp("Device:C", ref, val, FP_0402["C"], x0 + i * dx, y0, {"1": a, "2": b}))

    # VDDA filter: ferrite from +3V3 to +3.3VA
    comps.append(comp("Device:FerriteBead_Small", "FB401", "BLM18PG121SN1D",
                      "Inductor_SMD:L_0603_1608Metric", x0, y0 + 30, {"1": "+3V3", "2": "+3.3VA"}))
    # HSE crystal and load capacitors
    comps.append(comp("Device:Crystal", "Y401", "8MHz",
                      "Crystal:Crystal_SMD_5032-2Pin_5.0x3.2mm", x0 + 40, y0 + 30,
                      {"1": "HSE_IN", "2": "HSE_OUT"}))
    comps.append(comp("Device:C", "C411", "27pF", FP_0402["C"], x0 + 75, y0 + 30, {"1": "HSE_IN", "2": "GND"}))
    comps.append(comp("Device:C", "C412", "27pF", FP_0402["C"], x0 + 95, y0 + 30, {"1": "HSE_OUT", "2": "GND"}))
    # LEDs: sunk by the MCU pin through 1 k from +3V3
    comps.append(comp("Device:R", "R401", "1k", FP_0402["R"], x0, y0 + 65, {"1": "+3V3", "2": "LED_STATUS_A"}))
    comps.append(comp("Device:LED", "D401", "Yellow", "LED_SMD:LED_0603_1608Metric", x0 + 30, y0 + 75,
                      {"2": "LED_STATUS_A", "1": "LED_STATUS"}))
    comps.append(comp("Device:R", "R402", "1k", FP_0402["R"], x0 + 65, y0 + 65, {"1": "+3V3", "2": "LED_FAULT_A"}))
    comps.append(comp("Device:LED", "D402", "Red", "LED_SMD:LED_0603_1608Metric", x0 + 95, y0 + 75,
                      {"2": "LED_FAULT_A", "1": "LED_FAULT"}))
    # Safe-state pull-downs (see docs/PIN_ASSIGNMENT.md)
    comps.append(comp("Device:R", "R403", "100k", FP_0402["R"], x0 + 130, y0 + 65, {"1": "DRV_ENABLE", "2": "GND"}))
    comps.append(comp("Device:R", "R404", "100k", FP_0402["R"], x0 + 150, y0 + 65, {"1": "BRAKE_PWM", "2": "GND"}))
    # Spare analog test pads
    for i, net in enumerate(["TP_SPARE_AN1", "TP_SPARE_AN2", "TP_SPARE_AN3", "TP_SPARE_AN4"]):
        comps.append(comp("Connector:TestPoint", f"TP40{i+1}", net, "TestPoint:TestPoint_Pad_D1.0mm",
                          x0 + i * 22, y0 + 110, {"1": net}))
    # Rails are carried by global labels named +3V3, +3.3VA and GND on every sheet (no power symbols),
    # so one naming scheme joins them across the hierarchy; checked in the exported netlist.

    props = {}
    for c in comps:
        part = PARTS.get(c.get("value"))
        if part and c.get("reference"):
            props[c["reference"]] = dict(zip(("LCSC", "Manufacturer", "MPN"), part))
    for i in range(4):
        props[f"TP40{i+1}"] = {"LCSC": "", "MPN": "Test pad (bare copper, no part)", "Manufacturer": ""}

    args = {"schematicPath": SCH, "components": comps, "labelType": "global_label", "stubLength": 2.54}
    json.dump({"batch": args, "no_connect_pins": no_connect, "properties": props,
               "field_positions": {"U401": {"Reference": (142, 92), "Value": (142, 89)},
                                   **{f"TP40{i+1}": {"Reference": (222 + i * 22, 153)} for i in range(4)}}}, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
