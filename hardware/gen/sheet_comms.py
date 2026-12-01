"""USB, CAN, UART and SWD sheet (09_comms.kicad_sch).

USB-C (USB 2.0 device): HRO TYPE-C-31-M-12, 5.1 k Rd on CC1 and CC2 (sink), USBLC6-2SC6 ESD on D+/D-
with its VBUS reference, shield to ground through 1 M || 4.7 nF. VBUS goes to the TPS2116 mux (VIN2)
on the aux-power sheet, which blocks reverse current, so the board never drives VBUS and USB never
back-feeds the motor bus. VBUS detect: 100 k / 150 k to PC9 (5.25 V -> 3.15 V).
CAN FD: Microchip MCP2562FD (VDD 5 V, VIO 3.3 V; SOIC pins per its datasheet match KiCad's MCP2562
symbol), STBY pulled up to VIO so the transceiver stays in standby until firmware drives CAN_STB low;
NUP2105L ESD; 120 R 1206 termination switched by a 2-pin jumper.
UART: 3-way JST PH, GND/TX/RX, 1 k in each line so an adapter powered while the board is off cannot
back-feed the MCU through its I/O protection diodes (limits it to well under 1 mA).
SWD: 2 x 5 1.27 mm Cortex header; VTref senses +3V3 (the probe does not power the board).
Run:
  python3 hardware/gen/sheet_comms.py > /tmp/com.json && python3 hardware/gen/apply.py /tmp/com.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "09_comms.kicad_sch"

PARTS = {
    "USBC": ("C165948", "Korean Hroparts", "TYPE-C-31-M-12"),
    "USBLC6": ("C7519", "STMicroelectronics", "USBLC6-2SC6"),
    "5k1": ("C25905", "UNI-ROYAL", "0402WGF5101TCE"),
    "1M": ("C26083", "UNI-ROYAL", "0402WGF1004TCE"),
    "4n7": ("C1538", "FH (Guangdong Fenghua)", "0402B472K500NT"),
    "100k": ("C25741", "UNI-ROYAL", "0402WGF1003TCE"),
    "150k": ("C25755", "UNI-ROYAL", "0402WGF1503TCE"),
    "MCP2562FD": ("C511335", "Microchip", "MCP2562FDT-E/SN"),
    "NUP2105L": ("C14486", "onsemi", "NUP2105LT1G"),
    "120R": ("C17909", "UNI-ROYAL", "1206W4F1200T5E"),
    "HDR2": ("C492401", "XFCN", "PZ254V-11-02P"),
    "10k": ("C25744", "UNI-ROYAL", "0402WGF1002TCE"),
    "100nF": ("C1525", "Samsung Electro-Mechanics", "CL05B104KO5NNNC"),
    "1k": ("C11702", "UNI-ROYAL", "0402WGF1001TCE"),
    "PH3": ("C157929", "JST", "S3B-PH-K-S(LF)(SN)"),
    "SWD": ("C2935458", "XFCN", "PZ127VS-12-10-H10-A38"),
}

comps, part_of = [], {}


def add(symbol, ref, value, fp, x, y, nets, key, rot=0):
    comps.append(comp(symbol, ref, value, fp, x, y, nets, rot))
    part_of[ref] = key


# ---------------- USB-C
add("Connector:USB_C_Receptacle_USB2.0_16P", "J901", "USB-C", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
    40, 90, {"A4": "USB_VBUS", "A9": "USB_VBUS", "B4": "USB_VBUS", "B9": "USB_VBUS",
             "A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
             "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM",
             "A5": "USB_CC1", "B5": "USB_CC2", "SH": "USB_SHIELD"}, "USBC")
add("Device:R", "R901", "5.1k", FP["R0402"], 95, 60, {"1": "USB_CC1", "2": "GND"}, "5k1")
add("Device:R", "R902", "5.1k", FP["R0402"], 110, 60, {"1": "USB_CC2", "2": "GND"}, "5k1")
add("Device:R", "R903", "1M", FP["R0402"], 40, 150, {"1": "USB_SHIELD", "2": "GND"}, "1M")
add("Device:C", "C901", "4.7nF", FP["C0402"], 55, 150, {"1": "USB_SHIELD", "2": "GND"}, "4n7")
add("Power_Protection:USBLC6-2SC6", "U901", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", 140, 100,
    {"1": "USB_DP", "6": "USB_DP", "3": "USB_DM", "4": "USB_DM", "5": "USB_VBUS", "2": "GND"}, "USBLC6")
add("Device:R", "R904", "100k", FP["R0402"], 180, 60, {"1": "USB_VBUS", "2": "USB_VBUS_DET"}, "100k")
add("Device:R", "R905", "150k", FP["R0402"], 180, 118, {"1": "USB_VBUS_DET", "2": "GND"}, "150k")

# ---------------- CAN FD
add("Interface_CAN_LIN:MCP2562-E-SN", "U902", "MCP2562FD", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", 90, 210,
    {"1": "CAN_TX", "4": "CAN_RX", "8": "CAN_STB", "3": "+5V", "5": "+3V3", "2": "GND",
     "7": "CAN_H", "6": "CAN_L"}, "MCP2562FD")
add("Device:R", "R906", "10k", FP["R0402"], 40, 190, {"1": "+3V3", "2": "CAN_STB"}, "10k")
add("Device:C", "C902", "100nF", FP["C0402"], 60, 250, {"1": "+5V", "2": "GND"}, "100nF")
add("Device:C", "C903", "100nF", FP["C0402"], 75, 250, {"1": "+3V3", "2": "GND"}, "100nF")
add("Power_Protection:NUP2105L", "D901", "NUP2105L", "Package_TO_SOT_SMD:SOT-23", 150, 230,
    {"1": "CAN_H", "2": "CAN_L", "3": "GND"}, "NUP2105L")
add("Device:R", "R907", "120R", FP["C1206"].replace("Capacitor_SMD:C_1206_3216Metric", "Resistor_SMD:R_1206_3216Metric"),
    180, 195, {"1": "CAN_H", "2": "CAN_TERM"}, "120R")
add("Connector:Conn_01x02_Pin", "J902", "CAN TERM jumper", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    205, 215, {"1": "CAN_TERM", "2": "CAN_L"}, "HDR2")
add("Connector:Conn_01x03_Pin", "J903", "CAN S3B-PH-K-S", "Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal",
    250, 210, {"1": "CAN_H", "2": "CAN_L", "3": "GND"}, "PH3")

# ---------------- UART
add("Connector:Conn_01x03_Pin", "J904", "UART S3B-PH-K-S", "Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal",
    330, 80, {"1": "GND", "2": "UART_TX_EXT", "3": "UART_RX_EXT"}, "PH3")
add("Device:R", "R908", "1k", FP["R0402"], 290, 70, {"1": "UART_TX", "2": "UART_TX_EXT"}, "1k", rot=90)
add("Device:R", "R909", "1k", FP["R0402"], 290, 95, {"1": "UART_RX", "2": "UART_RX_EXT"}, "1k", rot=90)

# ---------------- SWD
add("Connector:Conn_ARM_JTAG_SWD_10", "J905", "SWD 2x5 1.27", "Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD",
    320, 190, {"1": "+3V3", "2": "SWDIO", "4": "SWCLK", "6": "SWO", "10": "NRST", "3": "GND", "5": "GND", "9": "GND"},
    "SWD")

finish(SCH, comps, PARTS, part_of,
       no_connect=[("J901", "A8"), ("J901", "B8"), ("J905", "7"), ("J905", "8")],
       field_positions={"U902": {"Reference": (100, 194), "Value": (100, 191)},
                        "J905": {"Reference": (348, 175), "Value": (348, 172)},
                        "U901": {"Reference": (128, 120), "Value": (128, 123)},
                        "D901": {"Reference": (138, 246), "Value": (138, 249)},
                        "J902": {"Reference": (200, 228), "Value": (200, 231)}})
