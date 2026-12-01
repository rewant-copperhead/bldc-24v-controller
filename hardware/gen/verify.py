"""Check a generated sheet against KiCad's own netlist.

usage: python3 hardware/gen/verify.py /tmp/x.json [/tmp/y.json ...]
Exports the whole project's netlist with kicad-cli and confirms that every pin
each generator declared is on the net it declared. Prints the ERC summary too.
"""
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCH = ROOT / "hardware/kicad/bldc-24v-controller.kicad_sch"


def netlist():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "n.net"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(out), str(SCH)],
                       check=True, capture_output=True)
        t = out.read_text()
    t = t[t.index("(nets"):]
    nets = {}
    for b in re.split(r"\n\t\t\(net\n", t)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', b).group(1)
        for ref, pin in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', b):
            nets[(ref, pin)] = name
    return nets


def erc():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "erc.rpt"
        subprocess.run(["kicad-cli", "sch", "erc", "-o", str(out), str(SCH)], check=True, capture_output=True)
        kinds = Counter(re.findall(r"^\[(\w+)\]", out.read_text(), re.M))
    return kinds


def main():
    nets = netlist()
    bad = 0
    total = 0
    for f in sys.argv[1:]:
        d = json.load(open(f))
        for c in d["batch"]["components"]:
            ref = c.get("reference")
            if not ref:
                continue
            for pin, net in c.get("nets", {}).items():
                total += 1
                got = nets.get((ref, pin))
                if got != net:
                    bad += 1
                    print(f"MISMATCH {ref}.{pin}: declared {net}, netlist {got}")
    print(f"{total} declared pin connections checked, {bad} mismatches")
    print("ERC:", dict(erc()))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
