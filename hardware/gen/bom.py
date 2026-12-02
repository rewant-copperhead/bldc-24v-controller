"""BOM with approved alternatives, plus the JLCPCB assembly BOM.

Exports the schematic BOM with kicad-cli, then adds an alternate for every line:
- passives: another manufacturer's part with the same value, voltage, dielectric/tolerance and package,
  in stock at JLCPCB (catalogue of 2026-12-01), found by matching the catalogue description;
- ICs, MOSFETs, connectors: a drop-in named here, or "single source" when none exists.
Writes hardware/outputs/bom.csv and hardware/outputs/jlcpcb/bom-jlcpcb.csv.
Run:  python3 hardware/gen/bom.py
"""
import csv
import re
import sqlite3
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCH = ROOT / "hardware/kicad/bldc-24v-controller.kicad_sch"
OUT = ROOT / "hardware/outputs"
DB = Path.home() / ".local/share/kicad-mcp/jlcpcb_parts.db"

MANUAL_ALT = {  # MPN -> alternate (manufacturer MPN, note)
    "BSC016N06NS": "TI CSD18540Q5B (same SON 5x6 pinout; needs IDRIVE 75k to AGND, DECISIONS D3)",
    "BSC030N08NS5": "Infineon BSC040N08NS5 (80 V 4 mOhm, same PG-TDSON-8)",
    "BSC0702LS": "Infineon BSZ040N06LS5 is a different package; no SuperSO8 drop-in checked: single source",
    "STM32G431RBT6": "STM32G431RBT3 (same die and pinout, -40..125 degC; not stocked at JLCPCB)",
    "DRV8320HRTVR": "DRV8320HRTVT (same part, small reel)",
    "INA240A1PWR": "INA240A1QPWRQ1 (automotive grade, same TSSOP-8 pinout)",
    "LM74700QDBVRQ1": "single source (pin-compatible LM74701-Q1 adds a feature; not checked)",
    "LM5164DDAR": "single source",
    "TPS2116DRLR": "single source",
    "TLV75533PDBVR": "TLV75533PDBVT (same part, small reel)",
    "UCC27511ADBVR": "UCC27511DBVR (same pinout; check input thresholds)",
    "MCP2562FDT-E/SN": "MCP2562FD-E/SN (tube packaging)",
    "SRV05-4.TCT": "Littelfuse SRV05-4HTG (same SOT-23-6 pinout)",
    "USBLC6-2SC6": "Tech Public USBLC6-2SC6 (same pinout)",
    "NUP2105LT1G": "Nexperia PESD2CAN (same SOT-23 pinout)",
    "SMCJ36CA/TR13": "Littelfuse SMCJ36CA",
    "SS510": "hongjiacheng SS510B (SMB) needs a footprint change: single source in SMA",
    "EEHZS1J101P": "Panasonic EEHZS1J101V (vibration-proof version, same size)",
    "CSS2H-2512K-2L00F": "single source (footprint is Bourns-specific)",
    "XT60PW-M": "single source (Amass)",
    "KF128-5.08-3P-AA": "Ningbo Kangnex WJ500V-5.08-03P (18 A); footprint hole size to check",
    "KF128-5.08-2P-AA": "Ningbo Kangnex WJ500V-5.08-02P; footprint hole size to check",
    "TYPE-C-31-M-12": "single source (footprint is HRO-specific)",
    "LM5164": "single source",
    "FXL0630-330-M": "ZE ZEMS0630-330M (same 7 x 6.6 mm size, 2 A)",
    "X50328MSB2GI": "YXC X50328MSB2GI is the only Basic 8 MHz 5032 part; alternate: any 8 MHz 20 pF 5032-2P crystal",
    "NCP18XH103F03RB": "KUU KNTC0603/10KF3950 (B differs: 3950 K; firmware table must change)",
    "GRM32EC72A106KE05L": None,
    "BLM18PG121SN1D": None,
}


def catalogue_alt(db, lcsc):
    row = db.execute("select description, package, manufacturer from components where lcsc=?", (lcsc,)).fetchone()
    if not row:
        return ""
    desc, pkg, mfr = row
    keys = re.findall(r"(\d+(?:\.\d+)?(?:uF|nF|pF|kΩ|MΩ|mΩ|Ω|uH|V)|X7R|X5R|C0G|NP0|X7S|±\d+%)", desc)
    if not keys:
        return ""
    q = "select mfr_part, manufacturer, lcsc, stock from components where package=? and manufacturer!=? and stock>10000"
    for k in keys:
        q += f" and description like '%{k}%'"
    alt = db.execute(q + " order by stock desc limit 1", (pkg, mfr)).fetchone()
    return f"{alt[1]} {alt[0]} ({alt[2]})" if alt else ""


def main():
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "bom.csv"
        subprocess.run(["kicad-cli", "sch", "export", "bom", "--fields",
                        "Reference,Value,Footprint,LCSC,Manufacturer,MPN,${DNP},${QUANTITY}",
                        "--labels", "Designator,Value,Footprint,LCSC,Manufacturer,MPN,DNP,Qty",
                        "--group-by", "Value,Footprint,LCSC,${DNP}", "--ref-range-delimiter", "",
                        "-o", str(raw), str(SCH)], check=True, capture_output=True)
        rows = list(csv.DictReader(open(raw)))
    db = sqlite3.connect(DB) if DB.exists() else None
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "jlcpcb").mkdir(exist_ok=True)
    fitted = []
    with open(OUT / "bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Qty", "Value", "Footprint", "Manufacturer", "MPN", "LCSC", "DNP", "Approved alternate"])
        for r in rows:
            mpn = r["MPN"]
            alt = MANUAL_ALT.get(mpn)
            if alt is None and db is not None and r["LCSC"]:
                alt = catalogue_alt(db, r["LCSC"]) or "no in-stock same-spec alternate found"
            if "Test pad" in mpn or not r["LCSC"]:
                alt = alt or ""
            w.writerow([r["Designator"], r["Qty"], r["Value"], r["Footprint"].split(":")[-1], r["Manufacturer"], mpn,
                        r["LCSC"], r["DNP"], alt or ""])
            if r["LCSC"] and not r["DNP"]:
                fitted.append(r)
    with open(OUT / "jlcpcb" / "bom-jlcpcb.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for r in fitted:
            w.writerow([f"{r['Value']} {r['MPN']}", r["Designator"], r["Footprint"].split(":")[-1], r["LCSC"]])
    print(f"{len(rows)} BOM lines, {len(fitted)} JLCPCB assembly lines")


if __name__ == "__main__":
    main()
