"""Auxiliary power sheet (03_aux_power.kicad_sch): LM5164 buck, TPS2116 5 V mux, TLV75533 LDO.

Values and reasons: calc/aux_power.py (docs/calculations/aux-power.md). Type-3 ripple network per
TI SNVSAU4D Fig. 7-1: RA from SW to the ripple node, CA from the ripple node to VOUT, CB from the
ripple node to FB. LM5164 exposed pad (pin 9) to GND. PGOOD and the TPS2116 ST output are unused.
Run:
  python3 hardware/gen/sheet_aux_power.py > /tmp/aux.json && python3 hardware/gen/apply.py /tmp/aux.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "03_aux_power.kicad_sch"

PARTS = {
    "LM5164": ("C477928", "Texas Instruments", "LM5164DDAR"),
    "L33u": ("C177245", "Changjiang Microelectronics", "FXL0630-330-M"),
    "2u2_100V": ("C577211", "YAGEO", "CC1206KKX7R0BB225"),
    "22u_25V": ("C45783", "Samsung Electro-Mechanics", "CL21A226MAQNNNE"),
    "2n2": ("C1531", "FH (Guangdong Fenghua)", "0402B222K500NT"),
    "3n3": ("C26404", "Samsung Electro-Mechanics", "CL05B332KB5NNNC"),
    "100p_C0G": ("C1546", "FH (Guangdong Fenghua)", "0402CG101J500NT"),
    "41k2": ("C2998053", "FOJAN", "FRC0402F4122TS"),
    "316k": ("C2998151", "FOJAN", "FRC0402F3163TS"),
    "196k": ("C3013157", "FOJAN", "FRC0402F1963TS"),
    "698k": ("C273714", "YAGEO", "RC0402FR-07698KL"),
    "324k": ("C113480", "UNI-ROYAL", "0402WGF3243TCE"),
    "100k": ("C25741", "UNI-ROYAL", "0402WGF1003TCE"),
    "TPS2116": ("C3235557", "Texas Instruments", "TPS2116DRLR"),
    "TLV75533": ("C404027", "Texas Instruments", "TLV75533PDBVR"),
    "1uF": ("C52923", "Samsung Electro-Mechanics", "CL05A105KA5NQNC"),
    "10uF": ("C19702", "Samsung Electro-Mechanics", "CL10A106KP8NNNC"),
}

comps, part_of = [], {}


def add(symbol, ref, value, fp, x, y, nets, key, rot=0):
    comps.append(comp(symbol, ref, value, fp, x, y, nets, rot))
    part_of[ref] = key


# --- LM5164 buck: VBUS -> +5V_BUCK
add("Regulator_Switching:LM5164DDA", "U301", "LM5164", "Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm_ThermalVias", 90, 110,
    {"2": "VBUS", "1": "GND", "9": "GND", "3": "BUCK_EN", "4": "BUCK_RON", "5": "BUCK_FB",
     "7": "BUCK_BST", "8": "BUCK_SW"}, "LM5164")
add("Device:C", "C301", "2.2uF 100V", FP["C1206"], 30, 80, {"1": "VBUS", "2": "GND"}, "2u2_100V")
add("Device:C", "C302", "2.2uF 100V", FP["C1206"], 55, 80, {"1": "VBUS", "2": "GND"}, "2u2_100V")
add("Device:R", "R301", "698k", FP["R0402"], 30, 125, {"1": "VBUS", "2": "BUCK_EN"}, "698k")
add("Device:R", "R302", "100k", FP["R0402"], 30, 162, {"1": "BUCK_EN", "2": "GND"}, "100k")
add("Device:R", "R303", "41.2k", FP["R0402"], 50, 162, {"1": "BUCK_RON", "2": "GND"}, "41k2")
add("Device:C", "C303", "2.2nF", FP["C0402"], 135, 80, {"1": "BUCK_BST", "2": "BUCK_SW"}, "2n2")
add("Device:L", "L301", "33uH", "Inductor_SMD:L_Changjiang_FXL0630", 160, 110, {"1": "BUCK_SW", "2": "+5V_BUCK"}, "L33u", rot=90)
add("Device:R", "R304", "316k", FP["R0402"], 190, 125, {"1": "+5V_BUCK", "2": "BUCK_FB"}, "316k")
add("Device:R", "R305", "100k", FP["R0402"], 190, 162, {"1": "BUCK_FB", "2": "GND"}, "100k")
add("Device:R", "R306", "196k", FP["R0402"], 140, 140, {"1": "BUCK_SW", "2": "BUCK_RIP"}, "196k")
add("Device:C", "C304", "3.3nF", FP["C0402"], 160, 155, {"1": "BUCK_RIP", "2": "+5V_BUCK"}, "3n3")
add("Device:C", "C305", "100pF C0G", FP["C0402"], 165, 185, {"1": "BUCK_RIP", "2": "BUCK_FB"}, "100p_C0G")
add("Device:C", "C306", "22uF 25V", FP["C0805"], 215, 80, {"1": "+5V_BUCK", "2": "GND"}, "22u_25V")
add("Device:C", "C307", "22uF 25V", FP["C0805"], 230, 80, {"1": "+5V_BUCK", "2": "GND"}, "22u_25V")

# --- TPS2116 power mux: VIN1 = buck (priority), VIN2 = USB VBUS -> +5V
add("Power_Management:TPS2116DRL", "U302", "TPS2116", "Package_TO_SOT_SMD:SOT-583-8", 290, 110,
    {"3": "+5V_BUCK", "6": "USB_VBUS", "2": "+5V", "7": "+5V", "5": "+5V_BUCK", "4": "MUX_PR1", "1": "GND"},
    "TPS2116")
add("Device:R", "R307", "324k", FP["R0402"], 255, 130, {"1": "+5V_BUCK", "2": "MUX_PR1"}, "324k")
add("Device:R", "R308", "100k", FP["R0402"], 255, 167, {"1": "MUX_PR1", "2": "GND"}, "100k")
add("Device:C", "C308", "1uF", FP["C0402"], 260, 80, {"1": "+5V_BUCK", "2": "GND"}, "1uF")
add("Device:C", "C309", "1uF", FP["C0402"], 275, 80, {"1": "USB_VBUS", "2": "GND"}, "1uF")
add("Device:C", "C310", "10uF", FP["C0603"], 320, 80, {"1": "+5V", "2": "GND"}, "10uF")

# --- TLV75533 LDO: +5V -> +3V3
add("Regulator_Linear:TLV75533PDBV", "U303", "TLV75533", "Package_TO_SOT_SMD:SOT-23-5", 330, 190,
    {"1": "+5V", "3": "+5V", "2": "GND", "5": "+3V3"}, "TLV75533")
add("Device:C", "C311", "1uF", FP["C0402"], 300, 215, {"1": "+5V", "2": "GND"}, "1uF")
add("Device:C", "C312", "1uF", FP["C0402"], 360, 215, {"1": "+3V3", "2": "GND"}, "1uF")
add("Device:C", "C313", "10uF", FP["C0603"], 375, 215, {"1": "+3V3", "2": "GND"}, "10uF")

finish(SCH, comps, PARTS, part_of,
       no_connect=[("U301", "6"), ("U302", "8"), ("U303", "4")],
       field_positions={"U301": {"Reference": (80, 92), "Value": (80, 89)},
                        "U302": {"Reference": (282, 95), "Value": (282, 92)},
                        "U303": {"Reference": (322, 178), "Value": (322, 175)}})
