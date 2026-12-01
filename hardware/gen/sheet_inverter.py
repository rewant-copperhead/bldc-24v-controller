"""Inverter sheet (06_inverter.kicad_sch): six MOSFETs, gate resistors and pull-downs,
DC-link ceramics at each leg, low-side sense net ties and the motor terminal.

Phase A/B/C of the DRV8320H drive motor terminals U/V/W. Each switch node (SHA/SHB/SHC)
leaves this sheet for its inline shunt on the current-sense sheet and comes back as
MOTOR_U/V/W. Run:
  python3 hardware/gen/sheet_inverter.py > /tmp/inv.json && python3 hardware/gen/apply.py /tmp/inv.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "06_inverter.kicad_sch"
FP_Q = "Package_SON:Infineon_PG-TDSON-8_6.15x5.15mm"

PARTS = {
    "Q": ("C454269", "Infineon Technologies", "BSC016N06NS"),
    "0R": ("C21189", "UNI-ROYAL", "0603WAF0000T5E"),            # gate resistor position, 0 R fitted
    "100k": ("C25741", "UNI-ROYAL", "0402WGF1003TCE"),          # gate-source pull-down
    "10uF_100V": ("C576517", "Murata", "GRM32EC72A106KE05L"),   # DC-link ceramic, 1210 X7S
    "100nF_100V": ("C28233", "Samsung Electro-Mechanics", "CL21B104KCFNNNE"),
    "TERM": ("C474953", "Cixi Kefa", "KF128-5.08-3P-AA"),       # 3P 5.08 mm, 24 A
}

comps, part_of, field_pos = [], {}, {}
counters = {}


def ref(prefix):
    counters[prefix] = counters.get(prefix, 0) + 1
    return f"{prefix}6{counters[prefix]:02d}"


for i, (ph, motor) in enumerate((("A", "U"), ("B", "V"), ("C", "W"))):
    x = 60 + i * 95
    sh, gh, gl, sl = f"SH{ph}", f"GH{ph}", f"GL{ph}", f"SL{ph}"
    gq_h, gq_l = f"G_H{ph}", f"G_L{ph}"

    q = ref("Q")
    field_pos[q] = {"Reference": (x + 37, 93), "Value": (x + 37, 97)}
    comps.append(comp("bldc:BSC016N06NS", q, "BSC016N06NS", FP_Q, x + 30, 95,
                      {"4": gq_h, "5": "VBUS", "1": sh, "2": sh, "3": sh}))
    part_of[q] = "Q"
    q = ref("Q")
    field_pos[q] = {"Reference": (x + 37, 158), "Value": (x + 37, 162)}
    comps.append(comp("bldc:BSC016N06NS", q, "BSC016N06NS", FP_Q, x + 30, 160,
                      {"4": gq_l, "5": sh, "1": "GND", "2": "GND", "3": "GND"}))
    part_of[q] = "Q"

    for (a, b, y) in ((gh, gq_h, 95), (gl, gq_l, 160)):
        r = ref("R")
        comps.append(comp("Device:R", r, "0R", "Resistor_SMD:R_0603_1608Metric", x, y, {"1": a, "2": b}, rot=90))
        part_of[r] = "0R"
    for (a, b, y) in ((gq_h, sh, 110), (gq_l, "GND", 175)):
        r = ref("R")
        comps.append(comp("Device:R", r, "100k", FP["R0402"], x + 12, y, {"1": a, "2": b}))
        part_of[r] = "100k"

    # Kelvin sense from the low-side source to the DRV8320H SLx pin (separate trace in layout)
    nt = f"NT6{i + 1}"
    comps.append(comp("Device:NetTie_2", nt, "NetTie", "NetTie:NetTie-2_SMD_Pad0.5mm", x + 55, 185, {"1": sl, "2": "GND"}))

    # DC-link ceramics at the leg: 2 x 10 uF 100 V + 100 nF 100 V
    for j, key in enumerate(("10uF_100V", "10uF_100V", "100nF_100V")):
        c = ref("C")
        fp = FP["C1210"] if key == "10uF_100V" else FP["C0805"]
        val = "10uF 100V" if key == "10uF_100V" else "100nF 100V"
        comps.append(comp("Device:C", c, val, fp, x + 10 + j * 25, 55, {"1": "VBUS", "2": "GND"}))
        part_of[c] = key

comps.append(comp("Connector:Screw_Terminal_01x03", "J601", "Motor U V W",
                  "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
                  360, 130, {"1": "MOTOR_U", "2": "MOTOR_V", "3": "MOTOR_W"}))
part_of["J601"] = "TERM"

finish(SCH, comps, PARTS, part_of, field_positions=field_pos)
