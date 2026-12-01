"""DC-input sheet (01_dc_input.kicad_sch): XT60 input, TVS, ideal-diode reverse-polarity protection.

Fuse: external inline fuse, none on the board (REQUIREMENTS, Assumptions).
LM74700-Q1 per TI SNOSD17G Sec. 10.1.1.2.3: C(VCAP) >= 0.1 uF and >= 10 x Ciss (BSC030N08NS5 Ciss
5.6 nF -> 0.22 uF used), CIN >= 22 nF, COUT >= 100 nF; EN tied to ANODE (always on). The MOSFET is
80 V because a reversed supply (-30 V) against a still-charged bus (up to 38 V) puts 68 V across it;
TI recommends 75 V parts for 24 V systems. The TVS is bidirectional so a reversed supply does not
forward-bias it; it does not conduct below 40 V (above the 38.8 V worst-case overvoltage trip) and
clamps at 58.1 V (10/1000 us rated current).
XT60PW-M footprint polarity: pad 1 is marked "-" and pad 2 "+" in KiCad's AMASS footprint.
Run:
  python3 hardware/gen/sheet_dc_input.py > /tmp/in.json && python3 hardware/gen/apply.py /tmp/in.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "01_dc_input.kicad_sch"

PARTS = {
    "XT60": ("C98732", "Changzhou Amass", "XT60PW-M"),
    "TVS": ("C78431", "Brightking", "SMCJ36CA/TR13"),
    "LM74700": ("C2941042", "Texas Instruments", "LM74700QDBVRQ1"),
    "Q": ("C501507", "Infineon Technologies", "BSC030N08NS5"),
    "100nF_100V": ("C28233", "Samsung Electro-Mechanics", "CL21B104KCFNNNE"),
    "220nF_25V": ("C21120", "Samsung Electro-Mechanics", "CL10B224KA8NNNC"),
}

comps = [
    comp("Connector:Conn_01x02_Pin", "J101", "XT60PW-M 24V in",
         "Connector_AMASS:AMASS_XT60PW-M_1x02_P7.20mm_Horizontal", 40, 120, {"1": "GND", "2": "VIN_RAW"}),
    comp("Device:D_TVS", "D101", "SMCJ36CA", "Diode_SMD:D_SMC", 80, 135, {"1": "VIN_RAW", "2": "GND"}, rot=90),
    comp("Device:C", "C101", "100nF 100V", FP["C0805"], 100, 135, {"1": "VIN_RAW", "2": "GND"}),   # CIN
    comp("bldc:BSC030N08NS5", "Q101", "BSC030N08NS5", "Package_SON:Infineon_PG-TDSON-8_6.15x5.15mm", 160, 100,
         {"1": "VIN_RAW", "2": "VIN_RAW", "3": "VIN_RAW", "4": "IDEAL_GATE", "5": "VBUS"}, rot=270),
    comp("Power_Management:LM74700", "U101", "LM74700-Q1", "Package_TO_SOT_SMD:SOT-23-6", 160, 150,
         {"6": "VIN_RAW", "4": "VBUS", "5": "IDEAL_GATE", "1": "IDEAL_VCAP", "3": "VIN_RAW", "2": "GND"}),
    comp("Device:C", "C102", "220nF", FP["C0603"], 200, 150, {"1": "IDEAL_VCAP", "2": "VIN_RAW"}),  # VCAP to ANODE
    comp("Device:C", "C103", "100nF 100V", FP["C0805"], 230, 135, {"1": "VBUS", "2": "GND"}),      # COUT
]
part_of = {"J101": "XT60", "D101": "TVS", "C101": "100nF_100V", "Q101": "Q", "U101": "LM74700",
           "C102": "220nF_25V", "C103": "100nF_100V"}

finish(SCH, comps, PARTS, part_of,
       field_positions={"Q101": {"Reference": (168, 88), "Value": (168, 85)},
                        "J101": {"Reference": (22, 112), "Value": (22, 115)},
                        "U101": {"Reference": (150, 165), "Value": (150, 168)},
                        "D101": {"Reference": (86, 128), "Value": (86, 131)}})
