"""Shared helpers for the sheet generators.

Each sheet_*.py builds a dict:
  batch       -> arguments for the KiCad MCP server's batch_add_and_connect
  no_connect  -> [(reference, pin), ...]
  properties  -> {reference: {field: value}}  (LCSC, Manufacturer, MPN)
  dnp         -> [reference, ...]  footprints kept, part not fitted
  field_positions -> {reference: {"Reference"|"Value": (x, y)}}
and apply.py sends it to the server.
"""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KICAD = ROOT / "hardware" / "kicad"
JLC_DB = Path.home() / ".local/share/kicad-mcp/jlcpcb_parts.db"

FP = {
    "R0402": "Resistor_SMD:R_0402_1005Metric",
    "C0402": "Capacitor_SMD:C_0402_1005Metric",
    "C0603": "Capacitor_SMD:C_0603_1608Metric",
    "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "C1206": "Capacitor_SMD:C_1206_3216Metric",
    "C1210": "Capacitor_SMD:C_1210_3225Metric",
}


def comp(symbol, ref, value, fp, x, y, nets, rot=0):
    c = {"symbol": symbol, "reference": ref, "value": value, "position": {"x": x, "y": y}, "nets": nets}
    if fp:
        c["footprint"] = fp
    if rot:
        c["rotation"] = rot
    return c


def check_parts(parts):
    """Every (LCSC, manufacturer, MPN) must exist in the local JLCPCB catalogue with that MPN."""
    if not JLC_DB.exists():
        print("warning: JLCPCB catalogue not downloaded; part numbers not checked", file=sys.stderr)
        return {}
    db = sqlite3.connect(JLC_DB)
    stock = {}
    for key, (lcsc, _mfr, mpn) in parts.items():
        row = db.execute("select mfr_part, stock from components where lcsc=?", (lcsc,)).fetchone()
        if row is None:
            sys.exit(f"{key}: {lcsc} not in the JLCPCB catalogue")
        if row[0].split(" ")[0] != mpn:
            sys.exit(f"{key}: {lcsc} is {row[0]}, not {mpn}")
        stock[lcsc] = row[1]
    return stock


def finish(sch, comps, parts, part_of, no_connect=(), dnp=(), field_positions=None, extra_props=None):
    """part_of: {reference: key in parts}. Writes the JSON for apply.py to stdout."""
    stock = check_parts(parts)
    props = {}
    for ref, key in part_of.items():
        lcsc, mfr, mpn = parts[key]
        props[ref] = {"LCSC": lcsc, "Manufacturer": mfr, "MPN": mpn}
    props.update(extra_props or {})
    out = {
        "batch": {"schematicPath": str(sch), "components": comps, "labelType": "global_label", "stubLength": 2.54},
        "no_connect": list(no_connect),
        "properties": props,
        "dnp": list(dnp),
        "field_positions": field_positions or {},
        "stock": stock,
    }
    json.dump(out, sys.stdout, indent=1)
