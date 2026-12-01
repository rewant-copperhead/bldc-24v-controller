"""Apply a generated sheet (JSON from hardware/gen/sheet_*.py) through the KiCad MCP server."""
import json
import subprocess
import sys
from pathlib import Path

CLIENT = Path(__file__).resolve().parents[2] / "tools" / "mcp_call.mjs"
d = json.load(open(sys.argv[1]))
b = d["batch"]
sch = b["schematicPath"]
calls = ["set_schematic_paper", json.dumps({"schematicPath": sch, "paper": "A3"}),
         "batch_add_and_connect", json.dumps(b)]
if d.get("no_connect_pins"):
    ref = b["components"][0]["reference"]
    calls += ["batch_add_no_connects",
              json.dumps({"schematicPath": sch, "pins": [{"componentRef": ref, "pinName": p} for p in d["no_connect_pins"]]})]
calls += ["autoplace_schematic_fields", json.dumps({"schematicPath": sch})]
for ref, fields in d.get("field_positions", {}).items():
    for field, (x, y) in fields.items():
        calls += ["set_schematic_property_position",
                  json.dumps({"schematicPath": sch, "reference": ref, "property": field, "x": x, "y": y})]
for ref, fields in d.get("properties", {}).items():
    for name, value in fields.items():
        calls += ["set_schematic_component_property",
                  json.dumps({"schematicPath": sch, "reference": ref, "name": name, "value": value})]
calls += [
          "check_schematic_legibility", json.dumps({"schematicPath": sch})]
out = subprocess.run(["node", str(CLIENT), "call", *calls], capture_output=True, text=True, timeout=900)
print(out.stdout[-6000:])
if out.returncode:
    print(out.stderr[-2000:], file=sys.stderr)
    sys.exit(out.returncode)
