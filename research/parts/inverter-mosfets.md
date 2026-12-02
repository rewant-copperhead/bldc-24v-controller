# Inverter MOSFET comparison

**The choice itself was made before this repository existed.** The requirements
name the Infineon BSC016N06NS as the inverter MOSFET, with the TI CSD18540Q5B as
the approved alternate on a shared 5 × 6 mm footprint. This file reconstructs
the comparison from the datasheets read on 2026-12-01 (docs/DATASHEETS.md), the
loss model in calc/power_stage.py and the JLCPCB catalogue of 2026-12-01.
Switching energies are analytical estimates, not measurements.

| Quantity | Infineon BSC016N06NS | TI CSD18540Q5B | Source |
|---|---|---|---|
| V(BR)DSS | 60 V | 60 V | Datasheets, static characteristics |
| RDS(on) max, VGS = 10 V, 25 °C | 1.6 mΩ (ID 50 A) | 2.2 mΩ (ID 28 A) | BSC016N06NS Table 4; CSD18540Q5B Sec. 5.1 |
| RDS(on) max at 150 °C | 2.70 mΩ (Diagram 9, graph) | 3.96 mΩ (Fig. 8 normalised × 2.2 mΩ, graph) | calc/params.py |
| Qg, 0–10 V, typ / max | 71 / 95 nC | 41 / 53 nC | Table 6; Sec. 5.1 |
| Qgd, typ | 13 nC | 6.7 nC | Same |
| Qrr, typ | 78 nC (50 A, 100 A/µs) | 145 nC (28 A, 300 A/µs) | Table 7; Sec. 5.1 |
| Qoss, typ | 81 nC | 83 nC | Same |
| Switching energy per hard transition at 24 V, 14 A, IDRIVE Hi-Z (estimate) | ≈ 44 µJ (turn-on 175 ns + turn-off 88 ns) | ≈ 19 µJ (77 + 38 ns) | calc/power_stage.py, 0.5·V·I·(ton + toff) |
| Loss per FET at 10 A RMS, 24 V, typ corner (estimate) | 0.52 W | 0.41 W | docs/calculations/power-stage.md |
| Loss per FET at 10 A RMS, IDRIVE 75 k to DVDD (estimate) | 0.36 W | 0.34 W | Same |
| RthJC max | 0.9 K/W | 0.8 K/W | Table 3; Sec. 5.2 |
| Tj max | 175 °C | 175 °C | Absolute maximum ratings |
| SOA | Diagram 3: DC and pulse SOA; ID at 25 °C case limited to 234 A | Fig. 10: SOA; IDM rated | Datasheets (graphs; neither limits the 28 A peak at 24–38 V) |
| VDS overshoot at 28 A, 4 nH loop, IDRIVE Hi-Z (estimate) | 3.4 V | 10.9 V | docs/calculations/power-stage.md |
| Package | PG-TDSON-8 (SuperSO8) 5 × 6 mm | VSON-8 (SON 5 × 6 mm) | Same pinout: S 1–3, G 4, D 5–8 |
| JLCPCB stock, 2026-12-01 | 10,577 (C454269), US$1.15 | 26 (C86513), US$2.31; other listings are JSMSEMI clones | JLCPCB catalogue |

## Result

- **The BSC016N06NS has lower conduction loss**, at 1.6 mΩ against 2.2 mΩ. That
  dominates at 20 A and in a locked rotor.
- **The CSD18540Q5B switches about three times faster.** At the same IDRIVE that
  gives lower switching loss but about three times the overshoot. If it is fitted,
  it needs a slower IDRIVE strap (DECISIONS D3).
- **Stock decides it at JLCPCB.** Only 26 genuine CSD18540Q5B parts are listed,
  against more than 10,000 BSC016N06NS. Keep the CSD18540Q5B as the footprint-
  compatible alternate for other sources.

Other parts on the board, chosen in this repository:

- BSC030N08NS5: 80 V, 3.0 mΩ. Reverse-polarity switch (DECISIONS D19).
- BSC0702LS: 60 V logic-level, 3.9 mΩ at 4.5 V. Brake switch (D21).
