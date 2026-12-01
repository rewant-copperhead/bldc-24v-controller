"""Hall and encoder sheet (08_sensors.kicad_sch).

Hall (REQUIREMENTS assumption: open-collector/open-drain sensors powered from 5 V, pull-ups to 3.3 V):
JST PH 5-way, +5V through a ferrite, each line: SRV05-4 ESD at the connector, 4.7 k pull-up to +3V3,
1 k series + 1 nF to ground at the MCU side (159 kHz corner; the Hall interface is at most a few kHz).
PC6/PC7/PC8 are 5 V tolerant (FT) pins, so a push-pull 5 V sensor is also survivable through the 1 k.
Encoder (3.3 V SPI magnetic encoder on a cable, AS5047P class): JST PH 6-way, +3V3 through a ferrite,
33 R series in every SPI line, SRV05-4 at the connector, 10 k pull-up on CS so the encoder is
deselected while the MCU pin floats.
SRV05-4 pins per the Semtech datasheet: I/O 1, 3, 4, 6; pin 2 ground reference; pin 5 supply reference.
Run:
  python3 hardware/gen/sheet_sensors.py > /tmp/sen.json && python3 hardware/gen/apply.py /tmp/sen.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "08_sensors.kicad_sch"

PARTS = {
    "PH5": ("C157923", "JST", "S5B-PH-K-S(LF)(SN)"),
    "PH6": ("C157920", "JST", "S6B-PH-K-S(LF)(SN)"),
    "SRV05": ("C13612", "Semtech", "SRV05-4.TCT"),
    "4k7": ("C25900", "UNI-ROYAL", "0402WGF4701TCE"),
    "1k": ("C11702", "UNI-ROYAL", "0402WGF1001TCE"),
    "10k": ("C25744", "UNI-ROYAL", "0402WGF1002TCE"),
    "33R": ("C25105", "UNI-ROYAL", "0402WGF330JTCE"),
    "1nF": ("C1523", "FH (Guangdong Fenghua)", "0402B102K500NT"),
    "100nF": ("C1525", "Samsung Electro-Mechanics", "CL05B104KO5NNNC"),
    "1uF": ("C52923", "Samsung Electro-Mechanics", "CL05A105KA5NQNC"),
    "FB": ("C14709", "Murata", "BLM18PG121SN1D"),
}

comps, part_of, field_pos = [], {}, {}


def add(symbol, ref, value, fp, x, y, nets, key, rot=0):
    comps.append(comp(symbol, ref, value, fp, x, y, nets, rot))
    if key:
        part_of[ref] = key


# ---------------- Hall
add("Connector:Conn_01x05_Pin", "J801", "Hall S5B-PH-K-S", "Connector_JST:JST_PH_S5B-PH-K_1x05_P2.00mm_Horizontal",
    30, 80, {"1": "HALL_5V", "2": "HALL_A_EXT", "3": "HALL_B_EXT", "4": "HALL_C_EXT", "5": "GND"}, "PH5")
add("Device:FerriteBead_Small", "FB801", "BLM18PG121SN1D", "Inductor_SMD:L_0603_1608Metric", 30, 40,
    {"1": "+5V", "2": "HALL_5V"}, "FB")
add("Device:C", "C801", "100nF", FP["C0402"], 65, 40, {"1": "HALL_5V", "2": "GND"}, "100nF")
add("Device:C", "C802", "1uF", FP["C0402"], 80, 40, {"1": "HALL_5V", "2": "GND"}, "1uF")
add("Power_Protection:SRV05-4", "U801", "SRV05-4", "Package_TO_SOT_SMD:SOT-23-6", 80, 120,
    {"1": "HALL_A_EXT", "3": "HALL_B_EXT", "4": "HALL_C_EXT", "2": "GND", "5": "HALL_5V"}, "SRV05")
for i, ph in enumerate("ABC"):
    x = 140 + i * 45
    add("Device:R", f"R80{i * 3 + 1}", "4.7k", FP["R0402"], x, 50, {"1": "+3V3", "2": f"HALL_{ph}_EXT"}, "4k7")
    add("Device:R", f"R80{i * 3 + 2}", "1k", FP["R0402"], x + 15, 80, {"1": f"HALL_{ph}_EXT", "2": f"HALL_{ph}"},
        "1k", rot=90)
    add("Device:C", f"C80{i + 3}", "1nF", FP["C0402"], x + 30, 100, {"1": f"HALL_{ph}", "2": "GND"}, "1nF")

# ---------------- Encoder
add("Connector:Conn_01x06_Pin", "J802", "Encoder S6B-PH-K-S", "Connector_JST:JST_PH_S6B-PH-K_1x06_P2.00mm_Horizontal",
    30, 200, {"1": "ENC_3V3", "2": "GND", "3": "ENC_CS_EXT", "4": "ENC_SCK_EXT", "5": "ENC_MISO_EXT",
              "6": "ENC_MOSI_EXT"}, "PH6")
add("Device:FerriteBead_Small", "FB802", "BLM18PG121SN1D", "Inductor_SMD:L_0603_1608Metric", 30, 160,
    {"1": "+3V3", "2": "ENC_3V3"}, "FB")
add("Device:C", "C806", "100nF", FP["C0402"], 65, 160, {"1": "ENC_3V3", "2": "GND"}, "100nF")
add("Device:C", "C807", "1uF", FP["C0402"], 80, 160, {"1": "ENC_3V3", "2": "GND"}, "1uF")
add("Power_Protection:SRV05-4", "U802", "SRV05-4", "Package_TO_SOT_SMD:SOT-23-6", 80, 245,
    {"1": "ENC_CS_EXT", "3": "ENC_SCK_EXT", "4": "ENC_MISO_EXT", "6": "ENC_MOSI_EXT", "2": "GND", "5": "ENC_3V3"},
    "SRV05")
for i, sig in enumerate(("CS", "SCK", "MISO", "MOSI")):
    add("Device:R", f"R81{i}", "33R", FP["R0402"], 150 + i * 45, 200,
        {"1": f"ENC_{sig}_EXT", "2": f"ENC_{sig}"}, "33R", rot=90)
add("Device:R", "R814", "10k", FP["R0402"], 150, 230, {"1": "+3V3", "2": "ENC_CS"}, "10k")

finish(SCH, comps, PARTS, part_of,
       no_connect=[("U801", "6")],
       field_positions={"J801": {"Reference": (30, 70), "Value": (30, 67)},
                        "J802": {"Reference": (30, 188), "Value": (30, 185)},
                        "U801": {"Reference": (95, 112), "Value": (95, 115)},
                        "U802": {"Reference": (95, 237), "Value": (95, 240)}})
