"""Gate-driver sheet (05_gate_driver.kicad_sch): DRV8320H and its required parts.

Component values follow TI SLVSDJ3D Table 8-1 (external components) and
docs/DECISIONS.md D2/D3 (MODE, VDS, IDRIVE straps). Run:
  python3 hardware/gen/sheet_gate_driver.py > /tmp/gd.json && python3 hardware/gen/apply.py /tmp/gd.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "05_gate_driver.kicad_sch"

PARTS = {  # key -> (LCSC, manufacturer, MPN), checked against the JLCPCB catalogue by finish()
    "DRV8320H": ("C701782", "Texas Instruments", "DRV8320HRTVR"),
    "100nF_100V": ("C28233", "Samsung Electro-Mechanics", "CL21B104KCFNNNE"),   # 0805 X7R
    "10uF_100V": ("C576517", "Murata", "GRM32EC72A106KE05L"),                   # 1210 X7S
    "47nF_100V": ("C576852", "YAGEO", "CC0603KRX7R0BB473"),                     # 0603 X7R
    "1uF_50V": ("C15849", "Samsung Electro-Mechanics", "CL10A105KB8NNNC"),      # 0603 X5R
    "1uF_25V": ("C52923", "Samsung Electro-Mechanics", "CL05A105KA5NQNC"),      # 0402 X5R
    "10k": ("C25744", "UNI-ROYAL", "0402WGF1002TCE"),
    "18k": ("C25762", "UNI-ROYAL", "0402WGF1802TCE"),
    "75k": ("C25798", "UNI-ROYAL", "0402WGF7502TCE"),
}

U = "U501"
drv_nets = {
    "3": "VBUS", "4": "VBUS",                       # VM and VDRAIN: motor supply at the high-side drains
    "1": "DRV_CPH", "32": "DRV_CPL", "2": "DRV_VCP", "24": "DRV_DVDD",
    "25": "INHA", "26": "INLA", "27": "INHB", "28": "INLB", "29": "INHC", "30": "INLC",
    "22": "DRV_ENABLE", "17": "DRV_NFAULT",
    "18": "GND",                                    # MODE tied to AGND: 6x PWM (D2)
    "19": "DRV_IDRIVE",                             # open = Hi-Z: 120 mA / 240 mA (D2)
    "20": "DRV_VDS",                                # 18 k to AGND: 0.13 V VDS trip (D2)
    "5": "GHA", "6": "SHA", "7": "GLA", "8": "SLA",
    "12": "GHB", "11": "SHB", "10": "GLB", "9": "SLB",
    "13": "GHC", "14": "SHC", "15": "GLC", "16": "SLC",
    "23": "GND", "31": "GND", "33": "GND",          # AGND, PGND, thermal pad
}

comps = [comp("bldc:DRV8320H", U, "DRV8320H",
              "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm_ThermalVias", 130, 140, drv_nets)]
part_of = {U: "DRV8320H"}

x0, y0, dx = 215, 70, 22
caps = [  # ref, key, value, footprint, pin1, pin2  (Table 8-1)
    ("C501", "100nF_100V", "100nF 100V", FP["C0805"], "VBUS", "GND"),        # CVM1
    ("C502", "10uF_100V", "10uF 100V", FP["C1210"], "VBUS", "GND"),          # CVM2 (>= 10 uF local)
    ("C503", "1uF_50V", "1uF 50V", FP["C0603"], "DRV_VCP", "VBUS"),          # CVCP, VCP to VM
    ("C504", "47nF_100V", "47nF 100V", FP["C0603"], "DRV_CPH", "DRV_CPL"),   # CSW flying capacitor
    ("C505", "1uF_25V", "1uF", FP["C0402"], "DRV_DVDD", "GND"),              # CDVDD
]
for i, (ref, key, val, fp, a, b) in enumerate(caps):
    comps.append(comp("Device:C", ref, val, fp, x0 + i * dx, y0, {"1": a, "2": b}))
    part_of[ref] = key

res = [  # ref, key, value, pin1, pin2
    ("R501", "10k", "10k", "+3V3", "DRV_NFAULT"),        # nFAULT pull-up (open drain)
    ("R502", "18k", "18k", "DRV_VDS", "GND"),            # VDS = 0.13 V
    ("R503", "75k", "75k", "DRV_DVDD", "DRV_IDRIVE"),    # DNP: fit for 260/520 mA after ringing is measured (D2)
    ("R504", "75k", "75k", "DRV_IDRIVE", "GND"),         # DNP: fit for 60/120 mA with the CSD18540Q5B (D3)
]
for i, (ref, key, val, a, b) in enumerate(res):
    comps.append(comp("Device:R", ref, val, FP["R0402"], x0 + i * dx, y0 + 45, {"1": a, "2": b}))
    part_of[ref] = key

finish(SCH, comps, PARTS, part_of,
       no_connect=[(U, "21")],
       dnp=["R503", "R504"],
       field_positions={U: {"Reference": (150, 108), "Value": (150, 105)}})
