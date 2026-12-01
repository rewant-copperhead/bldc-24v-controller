"""Current-sense sheet (07_current_sense.kicad_sch): three inline shunts and INA240A1 amplifiers.

Design per calc/bus_and_sense.py and DECISIONS D5: 2 mOhm Kelvin shunt in each phase between
the switch node (SHx) and the motor terminal (MOTOR_x); INA240A1 (20 V/V) from +3.3VA with
REF1 = VS and REF2 = GND, so 0 A reads VS/2; output 100 R + 1 nF C0G to the ADC/comparator pin.
Input filter: 0 R series links fitted and a differential capacitor footprint not fitted (INA240
datasheet Sec. 9.1.1: input filters are not required). Pin use per SBOS662C Table 6-1 (TSSOP):
IN+ to the supply (bridge) side of the shunt, IN- to the load side, NC (pin 1) to ground.
Run:
  python3 hardware/gen/sheet_current_sense.py > /tmp/cs.json && python3 hardware/gen/apply.py /tmp/cs.json
"""
from common import FP, KICAD, comp, finish

SCH = KICAD / "07_current_sense.kicad_sch"

PARTS = {
    "SHUNT": ("C2093761", "Bourns", "CSS2H-2512K-2L00F"),       # 2 mOhm 1 % 5 W, 75 ppm/K
    "INA240A1": ("C93965", "Texas Instruments", "INA240A1PWR"),
    "100nF": ("C1525", "Samsung Electro-Mechanics", "CL05B104KO5NNNC"),
    "100R": ("C25076", "UNI-ROYAL", "0402WGF1000TCE"),
    "1nF_C0G": ("C76947", "Murata", "GRM1555C1H102JA01D"),
    "0R": ("C17168", "UNI-ROYAL", "0402WGF0000TCE"),
}

comps, part_of, dnp, field_pos = [], {}, [], {}
for i, (ph, m) in enumerate((("A", "U"), ("B", "V"), ("C", "W"))):
    x = 25 + i * 128
    k = i + 1
    sp, sn = f"KS_{m}_P", f"KS_{m}_N"          # Kelvin taps at the shunt
    ip, inn = f"INA_{m}_P", f"INA_{m}_N"       # amplifier inputs after the 0 R links
    out = f"INA_{m}_OUT"

    rs = f"RS70{k}"
    comps.append(comp("Device:R_Shunt", rs, "2m 1% 5W", "bldc:R_Shunt_Bourns_CSS2H-2512_Kelvin", x, 80,
                      {"1": f"SH{ph}", "4": f"MOTOR_{m}", "2": sp, "3": sn}))
    part_of[rs] = "SHUNT"

    r1, r2 = f"R7{k}1", f"R7{k}2"
    comps.append(comp("Device:R", r1, "0R", FP["R0402"], x + 15, 105, {"1": sp, "2": ip}, rot=90))
    comps.append(comp("Device:R", r2, "0R", FP["R0402"], x + 15, 135, {"1": sn, "2": inn}, rot=90))
    part_of[r1] = part_of[r2] = "0R"
    cf = f"C7{k}1"
    comps.append(comp("Device:C", cf, "DNP", FP["C0402"], x + 40, 170, {"1": ip, "2": inn}))
    dnp.append(cf)

    u = f"U70{k}"
    comps.append(comp("Amplifier_Current:INA240A1PW", u, "INA240A1", "Package_SO:TSSOP-8_4.4x3mm_P0.65mm",
                      x + 65, 120, {"2": ip, "3": inn, "5": "+3.3VA", "4": "GND", "1": "GND",
                                    "7": "+3.3VA", "6": "GND", "8": out}))
    part_of[u] = "INA240A1"
    field_pos[u] = {"Reference": (x + 72, 106), "Value": (x + 72, 109)}
    field_pos[rs] = {"Reference": (x + 18, 74), "Value": (x + 18, 71)}

    cd = f"C7{k}2"
    comps.append(comp("Device:C", cd, "100nF", FP["C0402"], x + 65, 160, {"1": "+3.3VA", "2": "GND"}))
    part_of[cd] = "100nF"
    ro = f"R7{k}3"
    comps.append(comp("Device:R", ro, "100R", FP["R0402"], x + 100, 105, {"1": out, "2": f"ISENSE_{m}"}, rot=90))
    part_of[ro] = "100R"
    co = f"C7{k}3"
    comps.append(comp("Device:C", co, "1nF C0G", FP["C0402"], x + 100, 140, {"1": f"ISENSE_{m}", "2": "GND"}))
    part_of[co] = "1nF_C0G"

finish(SCH, comps, PARTS, part_of, dnp=dnp, field_positions=field_pos)
