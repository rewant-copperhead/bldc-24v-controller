# Fabrication and assembly notes

| Item | Value |
|---|---|
| Board | 80.0 × 75.0 mm, rectangular, four M3 (3.2 mm) non-plated holes 3.5 mm from each corner |
| Layers | 4 copper |
| Finished thickness | 1.6 mm |
| Material | FR-4, Tg ≥ 150 °C (JLCPCB standard 4-layer) |
| Copper | Outer layers 2 oz (70 µm) finished; inner layers 1 oz (35 µm) |
| Surface finish | ENIG preferred (fine-pitch QFN/LQFP/SOT-583); HASL lead-free acceptable |
| Solder mask / silkscreen | Green / white, both sides |
| Minimum track / space | 0.15 mm / 0.15 mm on all layers |
| Minimum drill (via) | 0.2 mm (footprint thermal vias); routing vias 0.3 mm drill, 0.6 mm pad; power vias 0.4 / 0.8 mm |
| Copper to board edge | ≥ 0.5 mm |
| Via treatment | Tented; no via-in-pad filling needed (thermal vias in the QFN/HSOP pads are KiCad footprint vias; let JLCPCB know if their process requires plugging) |
| Impedance control | None required (USB 2.0 full speed) |

## Stack-up (top to bottom)

This is JLCPCB's standard 1.6 mm 4-layer build (JLC04161H-7628 class). Confirm
the exact prepreg and core with JLCPCB at order time.

| Layer | Function | Copper |
|---|---|---|
| L1 F.Cu | Components, power zones (VIN_RAW, VBUS, switch nodes, brake), motor tracks, signals, GND fill | 2 oz |
| Prepreg | about 0.21 mm (7628) | — |
| L2 In1.Cu | Solid GND plane | 1 oz |
| Core | about 1.065 mm | — |
| L3 In2.Cu | VBUS plane under the power stage; signals and GND fill elsewhere | 1 oz |
| Prepreg | about 0.21 mm (7628) | — |
| L4 B.Cu | Switch-node strips (switch node to shunt), small passives, signals, GND fill | 2 oz |

## Assembly

- **Process:** JLCPCB PCBA, both sides (REQUIREMENTS, decided 2026-11-10). The top
  side carries the connectors, MOSFETs, ICs, inductor, crystal and bulk
  capacitors. The bottom side carries the small passives, ESD arrays, TVS, the
  brake driver and test pads.
- **Hand-soldered (allowed):** XT60PW-M (J101), KF128 terminals (J201, J601),
  JST PH connectors (J801–J804, J903, J904) and the 2.54 mm jumper header (J902),
  if JLCPCB's through-hole service is not used.
- **Do not fit:** C711, C721, C731 (INA240 input filter positions) and R503,
  R504 (IDRIVE strap options). They carry the DNP attribute.
- **Not purchased:** test pads, mounting holes and net ties.
- **Firmware before first power:** program the option bytes nSWBOOT0 = 0 and
  nBOOT0 = 1 over SWD (docs/BRINGUP.md, step 2.9).
