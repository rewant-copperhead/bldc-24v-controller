# bldc-24v-controller

A 24V, 10A three-phase BLDC/PMSM motor controller using an STM32G431,
a TI DRV8320H gate driver, six external 60V MOSFETs and field-oriented control.

**Status:** complete KiCad 10 schematic (ten hierarchical sheets, ERC clean) and
a PCB layout in progress. Nothing has been built or tested.
The current and thermal figures are calculated targets, not measured
capabilities.

## Contents

| Path | Contents |
| ---- | -------- |
| `docs/REQUIREMENTS.md` | Engineering requirements, the person's decisions, open questions and assumptions |
| `docs/DECISIONS.md` | Design decisions from the engineering work, with reasons and what depends on them |
| `docs/calculations/` | Summary of key results and open risks, plus the generated calculation tables |
| `docs/PIN_ASSIGNMENT.md` | STM32G431RBT3 pin plan, internal comparator and break routing, conflicts resolved |
| `docs/DATASHEETS.md` | Datasheet revisions read, values read from graphs, and assumptions where datasheets are silent |
| `hardware/pinout/stm32g431rbt.csv` | The pin table (source of truth) |
| `hardware/kicad/` | KiCad 10 project: schematic, PCB, project symbol and footprint libraries |
| `hardware/gen/` | Scripts that generate each schematic sheet and the PCB through the KiCad MCP server and pcbnew, plus `verify.py` (netlist check) |
| `hardware/outputs/`, `hardware/reports/` | Schematic PDF, BOM, ERC report |
| `docs/BRINGUP.md` | Hardware bring-up and test plan |
| `docs/TOOLING.md` | KiCad 10 and KiCAD MCP Server setup |
| `calc/` | Calculation scripts (Python 3 and numpy) and the pin checker |

## Reproducing

```sh
pip install numpy
calc/run_all.sh                     # regenerates docs/calculations/*.md
python3 calc/check_pinout.py <STM32G431R(6-8-B)Tx.xml> <GPIO-STM32G43x_gpio_v1_0_Modes.xml>
```

The two XML files come from ST's STM32_open_pin_data repository; see the
docstring in `calc/check_pinout.py`.
