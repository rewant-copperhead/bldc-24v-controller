#!/bin/sh
# Regenerate docs/calculations/*.md from the calculation scripts.
set -e
cd "$(dirname "$0")"
mkdir -p ../docs/calculations
python3 power_stage.py   > ../docs/calculations/power-stage.md
python3 dc_link.py       > ../docs/calculations/dc-link.md
python3 bus_and_sense.py > ../docs/calculations/bus-and-sense.md
python3 aux_power.py     > ../docs/calculations/aux-power.md
echo "Regenerated docs/calculations/. Pin check: python3 calc/check_pinout.py <mcu.xml> <gpio.xml>"
