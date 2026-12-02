"""Measure a KiCad 10 project the way BENCHMARK.pdf section 5.3.1 describes (rows M1-M25).

This is a re-implementation from the benchmark's description; its own measure.py was not available.
It copies the project folder to a temporary directory and changes nothing in the original.

  /usr/bin/python3 -I benchmark/measure_kicad.py <project folder> [--bom file.csv] [--label name]

Prints the rows and writes <label>-measure.json in the current directory.
"""
import argparse
import collections
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run(args):
    return subprocess.run(args, capture_output=True, text=True)


def erc_counts(sch, out):
    run(["kicad-cli", "sch", "erc", "--severity-all", "--format", "json", "-o", str(out), str(sch)])
    d = json.loads(Path(out).read_text())
    errs = warns = 0
    lib = collections.Counter()
    kinds = collections.Counter()
    for sheet in d.get("sheets", []):
        for v in sheet.get("violations", []):
            if v["type"] in ("lib_symbol_issues", "lib_symbol_mismatch", "footprint_link_issues"):
                lib[v["severity"]] += 1
                continue
            kinds[v["type"]] += 1
            if v["severity"] == "error":
                errs += 1
            else:
                warns += 1
    return errs, warns, dict(lib), dict(kinds)


def drc(pcb, out, extra=()):
    run(["kicad-cli", "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", *extra, "-o", str(out), str(pcb)])
    d = json.loads(Path(out).read_text())
    errs = sum(1 for v in d["violations"] if v["severity"] == "error")
    warns = sum(1 for v in d["violations"] if v["severity"] == "warning")
    kinds = collections.Counter(v["type"] for v in d["violations"])
    return errs, warns, len(d.get("unconnected_items", [])), len(d.get("schematic_parity", [])), dict(kinds)


def netlist(sch, out):
    run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(out), str(sch)])
    t = Path(out).read_text()
    sheets = len(re.findall(r"\(sheet \(number", t)) or len(re.findall(r"\n\t\t\(sheet\n", t))
    comps = re.findall(r"\(comp \(ref \"([^\"]+)\"\)(.*?)\n\t\t\)", t, re.S) or re.findall(r"\(comp\s+\(ref \"([^\"]+)\"\)(.*?)\(tstamps", t, re.S)
    nets_part = t[t.index("(nets"):]
    nets = re.split(r"\n\t\t\(net\n", nets_part)[1:] or re.split(r"\(net \(code", nets_part)[1:]
    nets2 = sum(1 for n in nets if len(re.findall(r"\(node", n)) >= 2)
    return sheets, nets2


def board_stats(pcb):
    code = r'''
import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1]); T = pcbnew.ToMM
import re
txt = open(sys.argv[1]).read()
cu = [round(float(t) / 0.035, 2) for t in re.findall(r'\(layer "[^"]*\.Cu"\s*\(type "copper"\)\s*\(thickness ([0-9.]+)\)', txt)]
fps = list(b.GetFootprints())
board_only = [f for f in fps if f.IsBoardOnly()] if hasattr(fps[0], "IsBoardOnly") else []
real = [f for f in fps if f not in board_only]
smd = sum(1 for f in real if f.GetAttributes() & pcbnew.FP_SMD)
tht = sum(1 for f in real if f.GetAttributes() & pcbnew.FP_THROUGH_HOLE)
tracks = [t for t in b.GetTracks() if t.GetClass() in ("PCB_TRACK", "PCB_ARC")]
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
narrow = {}
for t in tracks:
    ln = b.GetLayerName(t.GetLayer()); w = T(t.GetWidth())
    narrow[ln] = min(narrow.get(ln, 99), w)
bb = b.GetBoardEdgesBoundingBox()
print(json.dumps({
  "layers": b.GetCopperLayerCount(), "thickness": T(b.GetDesignSettings().GetBoardThickness()),
  "copper_oz": cu, "outline": [round(T(bb.GetWidth()), 2), round(T(bb.GetHeight()), 2)],
  "fp_total": len(real), "fp_top": sum(1 for f in real if not f.IsFlipped()), "fp_bottom": sum(1 for f in real if f.IsFlipped()),
  "smd": smd, "tht": tht, "tracks": len(tracks), "track_len_m": round(sum(T(t.GetLength()) for t in tracks) / 1000, 2),
  "narrowest": {k: round(v, 3) for k, v in narrow.items()}, "vias": len(vias),
  "via_min_drill": round(min((T(v.GetDrill()) for v in vias), default=0), 3),
  "via_min_dia": round(min((T(v.GetWidth()) for v in vias), default=0), 3), "zones": len(list(b.Zones())),
  "holes": sorted({round(T(p.GetDrillSize().x), 2) for f in real for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH}),
}))
'''
    r = run(["/usr/bin/python3", "-c", code, str(pcb)])
    return json.loads(r.stdout.strip().splitlines()[-1])


def schematic_symbols(sch_dir):
    fitted = mpn = 0
    for f in Path(sch_dir).glob("*.kicad_sch"):
        t = f.read_text()
        for blk in re.split(r"\n\t\(symbol\n", t)[1:]:
            ref = re.search(r'\(property "Reference" "([^"]+)"', blk)
            if not ref or ref.group(1).startswith("#"):
                continue
            if "(dnp yes)" in blk or "(in_bom no)" in blk:
                continue
            fitted += 1
            if re.search(r'\(property "(MPN|Manufacturer Part Number|Manufacturer_Part_Number|PN|LCSC|LCSC Part #|LCSC Part)" "[^"]+"', blk):
                mpn += 1
    return fitted, mpn


def bom_stats(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    if not rows:
        return {}
    cols = rows[0].keys()
    pn_col = next((c for c in cols if re.search(r"mpn|manufacturer part|part number", c, re.I)), None)
    lcsc_col = next((c for c in cols if re.search(r"lcsc|jlc", c, re.I)), None)
    des_col = next((c for c in cols if re.search(r"designator|reference", c, re.I)), None)
    desig = sum(len(re.split(r"[ ,]+", r[des_col].strip())) for r in rows if des_col and r[des_col].strip())
    with_pn = [r[pn_col] for r in rows if pn_col and r[pn_col].strip() and r[pn_col].strip().upper() not in ("TBD", "?", "(NO PART)")]
    with_lcsc = sum(1 for r in rows if lcsc_col and re.fullmatch(r"C\d+", r[lcsc_col].strip()))
    return {"lines": len(rows), "designators": desig, "lines_mpn": len(with_pn), "unique_mpn": len(set(with_pn)),
            "lines_lcsc": with_lcsc}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--bom")
    ap.add_argument("--label", default="design")
    a = ap.parse_args()
    src = Path(a.project).resolve()
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "p"
        shutil.copytree(src, dst)
        pro = next(dst.glob("*.kicad_pro"))
        sch, pcb = pro.with_suffix(".kicad_sch"), pro.with_suffix(".kicad_pcb")
        e_err, e_warn, e_lib, e_kinds = erc_counts(sch, Path(td) / "erc.json")
        # M6: KiCad defaults - drop the project's ERC rule severities, pin map and exclusions
        pj = json.loads(pro.read_text())
        ignored = sorted(k for k, v in pj.get("erc", {}).get("rule_severities", {}).items() if v == "ignore")
        excl = len(pj.get("erc", {}).get("erc_exclusions", []))
        pj.setdefault("erc", {})["rule_severities"] = {}
        pj["erc"].pop("pin_map", None)
        pj["erc"]["erc_exclusions"] = []
        pro.write_text(json.dumps(pj))
        d_err, d_warn, d_kinds = erc_counts(sch, Path(td) / "erc2.json")[0:2] + (None,)
        r_err, r_warn, unconnected, parity, r_kinds = drc(pcb, Path(td) / "drc.json")
        drc_ignored = sorted(k for k, v in pj.get("board", {}).get("design_settings", {}).get("rule_severities", {}).items() if v == "ignore")
        sheets, nets2 = netlist(sch, Path(td) / "n.net")
        bs = board_stats(pcb)
        fitted, mpn = schematic_symbols(dst)
    bom = bom_stats(a.bom) if a.bom else {}
    rows = {
        "M1 schematic sheets": sheets, "M2 symbols (fitted)": fitted, "M3 symbols with MPN/LCSC": mpn,
        "M4 nets with 2+ pins": nets2, "M5 ERC errors/warnings as delivered": f"{e_err} / {e_warn}",
        "M6 ERC errors/warnings KiCad defaults": f"{d_err} / {d_warn}", "M7 ERC library findings": e_lib,
        "M8 ERC rules ignored; exclusions": f"{ignored}; {excl}", "M9 DRC errors/warnings": f"{r_err} / {r_warn}",
        "M10 unrouted connections": unconnected, "M11 schematic-parity findings": parity,
        "M12 DRC rules ignored": drc_ignored, "M14 outline WxH mm; cm2": f"{bs['outline']}; {round(bs['outline'][0]*bs['outline'][1]/100, 1)}",
        "M15 copper layers; thickness": f"{bs['layers']}; {bs['thickness']}", "M16 copper oz per layer": bs["copper_oz"],
        "M17 footprints total/top/bottom": f"{bs['fp_total']} / {bs['fp_top']} / {bs['fp_bottom']}",
        "M18 SMD / THT": f"{bs['smd']} / {bs['tht']}", "M19 tracks; length m": f"{bs['tracks']}; {bs['track_len_m']}",
        "M20 narrowest track per layer mm": bs["narrowest"], "M21 vias; min drill/dia": f"{bs['vias']}; {bs['via_min_drill']} / {bs['via_min_dia']}",
        "M22 copper zones": bs["zones"], "M30 NPTH hole sizes": bs["holes"],
    }
    if bom:
        rows.update({"M23 BOM lines; designators": f"{bom['lines']}; {bom['designators']}",
                     "M24 BOM lines with MPN; unique": f"{bom['lines_mpn']}; {bom['unique_mpn']}",
                     "M25 BOM lines with LCSC": bom["lines_lcsc"]})
    for k, v in rows.items():
        print(f"{k:42s} {v}")
    json.dump({"rows": rows, "erc_kinds": e_kinds, "drc_kinds": r_kinds}, open(f"{a.label}-measure.json", "w"), indent=1)


if __name__ == "__main__":
    main()
