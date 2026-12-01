# Datasheets and references used

Each source was downloaded on 2026-12-01 and read for the values in
`calc/params.py`. The revisions are the ones read. Recheck the manufacturer's
site for newer revisions before ordering.

| Part / document | Revision read | Source |
|---|---|---|
| Infineon BSC016N06NS | Rev 2.6, 2024-05-11 | https://www.infineon.com/assets/row/public/documents/24/49/infineon-bsc016n06ns-datasheet-en.pdf |
| TI CSD18540Q5B | SLPS488B, April 2017 | https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf |
| TI DRV8320/DRV8320R/DRV8323/DRV8323R | SLVSDJ3D, March 2022 | https://www.ti.com/lit/ds/symlink/drv8320.pdf |
| TI INA240 | SBOS662C, December 2021 | https://www.ti.com/lit/ds/symlink/ina240.pdf |
| Panasonic ZS series (EEHZS1J101P) | catalogue page dated 21-Apr-20 (Farnell copy; Panasonic's own site did not respond) | https://www.farnell.com/datasheets/2976785.pdf |
| ST STM32G431x6/x8/xB datasheet | DS12589 Rev 6 | https://www.st.com/resource/en/datasheet/stm32g431rb.pdf |
| ST RM0440 reference manual (STM32G4) | Rev 9 | https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf |
| ST AN2606, system memory boot mode | Rev 71 | https://www.st.com/resource/en/application_note/an2606-introduction-to-system-memory-boot-mode-on-stm32-mcus-stmicroelectronics.pdf |
| ST STM32CubeMX pin data: `STM32G431R(6-8-B)Tx.xml`, `GPIO-STM32G43x_gpio_v1_0_Modes.xml` | master branch, 2026-12-01 | https://github.com/STMicroelectronics/STM32_open_pin_data |

## Values read from graphs

These values are read by eye from a datasheet plot and are good to about
±5 %:

- BSC016N06NS Diagram 9: R<sub>DS(on)</sub> maximum versus T<sub>j</sub>.
- BSC016N06NS Diagram 12: diode forward voltage at about 15 A.
- CSD18540Q5B Figure 8: normalised R<sub>DS(on)</sub> versus temperature.

## Values the datasheets do not give, with what was assumed

| Value | Assumption | Where it is used |
|---|---|---|
| CSD18540Q5B maximum Q<sub>gd</sub>, Q<sub>oss</sub> and Q<sub>rr</sub> | typical + 50 %, + 25 % and + 50 % | Worst-corner losses for the alternate |
| DRV8320H VDS-trip tolerance | only typical values are published | Trip-current range (computed from the R<sub>DS(on)</sub> spread only) |
| EEHZS1J101P ESL, ESR when cold or aged | 8 nH; ESR × 1.5 | DC-link current split |
| Ceramic DC-link bank | 6 × 4.7 µF 100 V X7R 1210 at 45 % of capacitance, 5 mΩ, 1 nH | DC-link current split |
| Board thermal coefficients | h = 10 W/m²K, local spreading 15–25 K/W, local heat capacity 1.3 J/K | All temperatures |
| Commutation-loop inductance | 2, 4 and 6 nH | Overshoot and undershoot |
