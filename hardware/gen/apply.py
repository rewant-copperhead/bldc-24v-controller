"""Apply a generated sheet (JSON from hardware/gen/sheet_*.py) through the KiCad MCP server.

usage: python3 hardware/gen/sheet_X.py > /tmp/x.json && python3 hardware/gen/apply.py /tmp/x.json
The target sheet should be empty (as created by create_hierarchical_subsheet).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

CLIENT = Path(__file__).resolve().parents[2] / "tools" / "mcp_call.mjs"


def call(calls):
    out = subprocess.run(["node", str(CLIENT), "call", *calls], capture_output=True, text=True, timeout=1800)
    if out.returncode:
        print(out.stderr[-2000:], file=sys.stderr)
        sys.exit(out.returncode)
    return out.stdout


def set_dnp(sch, refs):
    """KiCad 10 keeps DNP as (dnp yes|no) in each symbol instance; the MCP server has no tool for it."""
    text = Path(sch).read_text()
    blocks = re.split(r"(?m)^\t\(symbol\n", text)
    done = set()
    for i, b in enumerate(blocks[1:], 1):
        m = re.search(r'\(property "Reference" "([^"]+)"', b)
        if m and m.group(1) in refs:
            blocks[i] = b.replace("(dnp no)", "(dnp yes)", 1)
            done.add(m.group(1))
    Path(sch).write_text("\t(symbol\n".join(blocks))
    missing = set(refs) - done
    if missing:
        sys.exit(f"DNP not set for {sorted(missing)}")


def hide_virtual_refs(sch):
    """Power/flag symbols (#PWR, #FLG) keep their reference hidden, as in KiCad's power library."""
    text = Path(sch).read_text()
    new = re.sub(r'(\(property "Reference" "#[A-Z]+\d+"\n(?:\t+[^\n]*\n)*?\t+\(do_not_autoplace no\)\n)(?!\t+\(hide yes\))',
                 lambda m: m.group(1) + re.match(r"\t+", m.group(1).splitlines()[-1]).group(0) + "(hide yes)\n", text)
    Path(sch).write_text(new)


def main():
    d = json.load(open(sys.argv[1]))
    b = d["batch"]
    sch = b["schematicPath"]
    calls = ["set_schematic_paper", json.dumps({"schematicPath": sch, "paper": "A3"}),
             "batch_add_and_connect", json.dumps(b)]
    nc = [{"componentRef": r, "pinName": p} for r, p in d.get("no_connect", [])]
    if d.get("no_connect_pins"):  # older format: pins of the first component
        ref = b["components"][0]["reference"]
        nc += [{"componentRef": ref, "pinName": p} for p in d["no_connect_pins"]]
    if nc:
        calls += ["batch_add_no_connects", json.dumps({"schematicPath": sch, "pins": nc})]
    calls += ["autoplace_schematic_fields", json.dumps({"schematicPath": sch})]
    for ref, fields in d.get("field_positions", {}).items():
        for field, (x, y) in fields.items():
            calls += ["set_schematic_property_position",
                      json.dumps({"schematicPath": sch, "reference": ref, "property": field, "x": x, "y": y})]
    for ref, fields in d.get("properties", {}).items():
        for name, value in fields.items():
            calls += ["set_schematic_component_property",
                      json.dumps({"schematicPath": sch, "reference": ref, "name": name, "value": value})]
    out = call(calls)
    for line in out.splitlines():
        if line.startswith("==") or "Placed" in line or "⚠" in line or "ERROR" in line:
            print(line[:300])
    if d.get("dnp"):
        set_dnp(sch, d["dnp"])
        print(f"DNP set: {', '.join(d['dnp'])}")
    hide_virtual_refs(sch)
    print(call(["check_schematic_legibility", json.dumps({"schematicPath": sch})])[-3000:])


if __name__ == "__main__":
    main()
