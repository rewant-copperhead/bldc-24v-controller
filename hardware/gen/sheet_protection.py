"""Protection, monitoring and test-point sheet (10_protection.kicad_sch).

Bridge temperature: Murata NCP18XH103F03RB NTC (10 k at 25 degC, B25/50 = 3380 K, 1 %) to GND with a
10 k 1 % pull-up from +3.3VA (ratiometric with the ADC) and 100 nF: 1.65 V at 25 degC, about 0.31 V at
100 degC. The NTC is placed next to the bridge; its value is read by the ADC on PC0 (firmware
overtemperature). The hardware protections themselves (VDS monitor, comparators, overvoltage, UVLO)
are on the gate-driver, current-sense, DC-link and MCU sheets; see docs/PIN_ASSIGNMENT.md.
Labelled test points for bring-up; four M3 mounting holes; PWR_FLAGs on rails fed through passive
parts or connectors (VIN_RAW, VBUS, +5V_BUCK, USB_VBUS, +3.3VA, GND).
Run:
  python3 hardware/gen/sheet_protection.py > /tmp/prot.json && python3 hardware/gen/apply.py /tmp/prot.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "10_protection.kicad_sch"

PARTS = {
    "NTC": ("C13564", "Murata", "NCP18XH103F03RB"),
    "10k": ("C25744", "UNI-ROYAL", "0402WGF1002TCE"),
    "100nF": ("C1525", "Samsung Electro-Mechanics", "CL05B104KO5NNNC"),
}

comps, part_of = [], {}
comps += [
    comp("Device:Thermistor_NTC", "TH1001", "10k B3380", "Resistor_SMD:R_0603_1608Metric", 60, 90,
         {"1": "NTC_TEMP", "2": "GND"}),
    comp("Device:R", "R1001", "10k", FP["R0402"], 60, 45, {"1": "+3.3VA", "2": "NTC_TEMP"}),
    comp("Device:C", "C1001", "100nF", FP["C0402"], 85, 90, {"1": "NTC_TEMP", "2": "GND"}),
]
part_of.update({"TH1001": "NTC", "R1001": "10k", "C1001": "100nF"})

TPS = ["VIN_RAW", "VBUS", "+5V", "+3V3", "+3.3VA", "GND", "GND", "SHA", "SHB", "SHC", "ISENSE_U", "ISENSE_V",
       "ISENSE_W", "VBUS_SENSE", "DRV_NFAULT", "BRAKE_SW", "INHA", "INLA", "GHA", "GLA"]
props = {}
for i, net in enumerate(TPS):
    ref = f"TP10{i + 1:02d}"
    comps.append(comp("Connector:TestPoint", ref, net, "TestPoint:TestPoint_Pad_D1.5mm",
                      150 + (i % 5) * 45, 50 + (i // 5) * 40, {"1": net}))
    props[ref] = {"LCSC": "", "Manufacturer": "", "MPN": "Test pad (bare copper, no part)"}

for i in range(4):
    comps.append(comp("Mechanical:MountingHole", f"H10{i + 1}", "M3", "MountingHole:MountingHole_3.2mm_M3",
                      60 + i * 20, 200, {}))

for i, net in enumerate(["VIN_RAW", "VBUS", "+5V_BUCK", "USB_VBUS", "+3.3VA", "GND"]):
    comps.append({"symbol": "power:PWR_FLAG", "value": "PWR_FLAG", "position": {"x": 160 + i * 40, "y": 240},
                  "nets": {"1": net}})

fpos = {"TH1001": {"Reference": (72, 86), "Value": (72, 96)}}
for i in range(len(TPS)):
    x, y = 150 + (i % 5) * 45, 50 + (i // 5) * 40
    fpos[f"TP10{i + 1:02d}"] = {"Reference": (x + 10, y - 4), "Value": (x + 10, y - 1)}
for i in range(6):
    fpos[f"#FLG0{i + 1}"] = {"Value": (160 + i * 40 + 3, 233)}
finish(SCH, comps, PARTS, part_of, extra_props=props, field_positions=fpos)
