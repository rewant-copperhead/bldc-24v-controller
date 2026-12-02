# Symbol and footprint checks

This file records what was checked for each critical part. "Pins" means the
symbol's pin numbers and names were compared with the datasheet pin table.
"Land pattern" means the footprint's pads were compared with the manufacturer's
recommended land pattern. **"Not checked" is a real gap**, to close before
ordering.

| Part (ref) | Symbol | Pins checked against | Footprint | Land pattern |
|---|---|---|---|---|
| STM32G431RBT6 (U401) | KiCad `MCU_ST_STM32G4:STM32G431RBTx` | ST pin data XML and DS12589 Rev 6 Table 12/13; all 64 pins also checked against the netlist by `calc/check_pinout.py` and `hardware/gen/verify.py` | `Package_QFP:LQFP-64_10x10mm_P0.5mm` | KiCad standard LQFP-64 10 × 10 mm, 0.5 mm, matching DS12589 package outline: **not compared dimension by dimension** |
| DRV8320H (U501) | Project `bldc:DRV8320H`, drawn from SLVSDJ3D Table 6-1 | All 32 pins + thermal pad, Table 6-1 (DRV8320H column) | `QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm_ThermalVias` | Body, pitch and 3.45 mm exposed pad match RTV0032E; **pad length (TI 0.6 mm × 0.24 mm) not compared** |
| BSC016N06NS (Q601–Q606) | Project `bldc:BSC016N06NS` (from KiCad's CSD18540Q5B symbol) | Datasheet Rev 2.6 p. 1: S 1–3, G 4, D 5–8 | `Package_SON:Infineon_PG-TDSON-8_6.15x5.15mm` | KiCad's Infineon PG-TDSON-8 pattern; **not compared with Infineon's recommended footprint drawing**. CSD18540Q5B (alternate) uses the same footprint: **TI's VSON land pattern not compared** |
| BSC030N08NS5 (Q101) | Project `bldc:BSC030N08NS5` | Datasheet p. 1: S 1–3, G 4, D 5–8 | Same as above | Same as above |
| BSC0702LS (Q201) | Project `bldc:BSC0702LS` | Datasheet Rev 2.5 p. 1 | Same as above | Same as above |
| INA240A1PWR (U701–U703) | KiCad `Amplifier_Current:INA240A1PW` | SBOS662C Table 6-1 (TSSOP): GND 4, IN− 3, IN+ 2, NC 1, OUT 8, REF1 7, REF2 6, VS 5 | `Package_SO:TSSOP-8_4.4x3mm_P0.65mm` | KiCad standard TSSOP-8: not compared |
| Bourns CSS2H-2512K-2L00F (RS701–RS703) | KiCad `Device:R_Shunt` (pins 1/4 current, 2/3 sense) | Two-terminal part; Kelvin by land pattern | Project `bldc:R_Shunt_Bourns_CSS2H-2512_Kelvin` | **Built from Bourns's recommended pad layout**: 1.80 × 3.40 mm pads, 3.40 mm apart, sense taps from the inner edges, net-tied |
| LM74700-Q1 (U101) | KiCad `Power_Management:LM74700` | SNOSD17G Table 5-1 (DBV) | `Package_TO_SOT_SMD:SOT-23-6` | KiCad standard: not compared |
| LM5164 (U301) | KiCad `Regulator_Switching:LM5164DDA` | SNVSAU4D Table 4-1 | `Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm_ThermalVias` | KiCad's footprint for this symbol: not compared with TI DDA drawing |
| TPS2116 (U302) | KiCad `Power_Management:TPS2116DRL` | SLVSFG1A Table 5-1 | `Package_TO_SOT_SMD:SOT-583-8` | Not compared |
| TLV75533 (U303) | KiCad `Regulator_Linear:TLV75533PDBV` | TI DBV pinout (IN 1, GND 2, EN 3, NC 4, OUT 5) | `SOT-23-5` | Not compared |
| UCC27511A (U201) | KiCad `Driver_FET:UCC27511ADBV` | Datasheet Table 4-1 | `SOT-23-6` | Not compared |
| MCP2562FD (U902) | KiCad `Interface_CAN_LIN:MCP2562-E-SN` | MCP2562FD datasheet pinout (SOIC): TXD 1, VSS 2, VDD 3, RXD 4, VIO 5, CANL 6, CANH 7, STBY 8 | `SOIC-8_3.9x4.9mm_P1.27mm` | Not compared |
| SRV05-4 (U801, U802) | KiCad `Power_Protection:SRV05-4` | Semtech datasheet: I/O 1, 3, 4, 6; REF1 (GND) 2; REF2 (VCC) 5 | `SOT-23-6` | Not compared |
| USBLC6-2SC6 (U901) | KiCad `Power_Protection:USBLC6-2SC6` | KiCad symbol pins only | `SOT-23-6` | Not compared |
| NUP2105L (D901) | KiCad `Power_Protection:NUP2105L` | KiCad symbol pins only | `SOT-23` | Not compared |
| XT60PW-M (J101) | KiCad `Connector:Conn_01x02_Pin` | Polarity from KiCad's AMASS footprint silkscreen: pad 1 "−", pad 2 "+" | `Connector_AMASS:AMASS_XT60PW-M_1x02_P7.20mm_Horizontal` | KiCad footprint (references the Amass XT60PW-M drawing): not re-checked |
| KF128-5.08 (J201, J601) | KiCad screw-terminal symbols | — | `TerminalBlock_Phoenix:...MKDS-1,5-x-5.08` | **Phoenix MKDS footprint used for a Kefa KF128: pitch matches (5.08 mm); hole size and body outline not compared** |
| HRO TYPE-C-31-M-12 (J901) | KiCad `Connector:USB_C_Receptacle_USB2.0_16P` | — | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | KiCad's footprint for this exact part: not re-checked |
| EEHZS1J101P (C201–C203) | `Device:C_Polarized` | — | `Capacitor_SMD:CP_Elec_10x12.5` | **Panasonic G12 land pattern not compared** |
| YXC X50328MSB2GI (Y401) | `Device:Crystal` | — | `Crystal:Crystal_SMD_5032-2Pin_5.0x3.2mm` | **YXC drawing not read** |

Netlist-level verification of every generated sheet (`hardware/gen/verify.py`):
581 declared pin connections match KiCad's exported netlist, 0 mismatches.
