# STM32G431 pin assignment

**Part:** STM32G431RB in LQFP64. Grade 3 (−40 to 125 °C) is preferred, but JLCPCB
stocks only grade 6 (−40 to 85 °C), so the schematic carries the RBT6; see D1 in
[DECISIONS.md](DECISIONS.md). The pinout is identical.

**Source of truth:** [`hardware/pinout/stm32g431rbt.csv`](../hardware/pinout/stm32g431rbt.csv),
which lists one row per pin with its net, function, alternate-function (AF)
number and notes.

**Verification:** [`calc/check_pinout.py`](../calc/check_pinout.py) checks the
CSV against ST's STM32CubeMX pin database (`STM32G431R(6-8-B)Tx.xml` and
`GPIO-STM32G43x_gpio_v1_0_Modes.xml` from STMicroelectronics/STM32_open_pin_data).
It checks pin names, signal availability, AF numbers, duplicate use, the
comparator and ADC inputs named in the notes, and that no power-switching pin
is driven by the system bootloader. Last run (2026-12-01): **206 checks, 0
failures.** A deliberately broken copy (wrong AF, wrong ADC instance, brake
gate on a bootloader pin) failed with three errors, so the checks are live.

The AF numbers were also spot-checked by eye against DS12589 Rev 6 Table 13,
rows PB9 to PB15: PB15 TIM1_CH3N is AF4, while the other TIM1 pins use AF6.

## Assignment by function

| Function | Pins | Peripheral | Notes |
|---|---|---|---|
| High-side PWM (INHA/B/C) | PA8, PA9, PA10 | TIM1_CH1/2/3 (AF6) | DRV8320H in 6x PWM mode (MODE pin tied to AGND) |
| Low-side PWM (INLA/B/C) | PB13, PB14, PB15 | TIM1_CH1N/2N/3N (AF6, AF6, AF4) | Complementary outputs with TIM1 dead time |
| Gate-driver fault | PB12 | TIM1_BKIN (AF6) | nFAULT is open drain, with a 10 kΩ pull-up; active-low break |
| Gate-driver enable | PB10 | GPIO output | 100 kΩ external pull-down |
| Phase currents | PA1 (U), PA7 (V), PB0 (W) | ADC1_IN2 / ADC2_IN4 / ADC1_IN15; COMP1/2/4 INP | ADC1 and ADC2 run in dual simultaneous mode |
| DC-bus voltage | PC1 | ADC1_IN7 or ADC2_IN7; COMP3_INP | 100 k / 5.62 k divider, 2.2 nF |
| Bridge temperature | PC0 | ADC1_IN6 or ADC2_IN6 | NTC divider |
| Brake chopper gate | PB5 | TIM17_CH1 (AF10) | 100 kΩ external pull-down |
| Hall sensors | PC6, PC7, PC8 | TIM3_CH1/2/3 (AF2) | TIM3 Hall interface; 4.7 kΩ pull-ups to 3.3 V |
| SPI encoder | PC10, PC11, PC12, PA15 | SPI3 SCK/MISO/MOSI (AF6), CS on GPIO | CS has a 10 kΩ pull-up |
| USB device | PA11, PA12 | USB FS | VBUS detect on PC9 through a 100 k / 200 k divider |
| CAN FD | PB8, PB9 | FDCAN1_RX/TX (AF9) | STB on PD2; PB8 is also BOOT0, see below |
| Debug UART | PA2, PA3 | USART2 (AF7) | |
| SWD | PA13, PA14, PB3, NRST | SWDIO, SWCLK, SWO | 2×5 1.27 mm Cortex debug header |
| Clock | PF0, PF1 | HSE | 8 MHz crystal; PLL to 170 MHz |
| LEDs | PC13 (status), PB7 (fault) | GPIO | |
| Spare analog test pads | PC2, PC3, PA0, PB1 | ADC | |

## Internal analog and break routing

These connections are made inside the chip and use no pins. Table and section
numbers refer to RM0440 Rev 9.

| Signal | Source | Destination | Reference |
|---|---|---|---|
| U overcurrent | COMP1, INP = PA1 (INPSEL = 0), INM = DAC3_CH1 (INMSEL = 100) | TIM1 BKIN2 (BK2CMP1E) | RM0440 Tables 199 and 200 |
| V overcurrent | COMP2, INP = PA7 (INPSEL = 0), INM = DAC3_CH2 (INMSEL = 100) | TIM1 BKIN2 (BK2CMP2E) | as above |
| W overcurrent | COMP4, INP = PB0 (INPSEL = 0), INM = DAC3_CH2 (INMSEL = 100) | TIM1 BKIN2 (BK2CMP4E) | COMP4 can use only DAC3_CH2 or DAC1_CH1, so it shares DAC3_CH2 with COMP2; all three phases use the same threshold |
| Bus overvoltage | COMP3, INP = PC1 (INPSEL = 1), INM = DAC1_CH1 (INMSEL = 101) | TIM1 BKIN2 (BK2CMP3E) and TIM17 break (BKCMP3E) | DAC1_CH1 is set to internal-only mode, so PA4 stays free |
| Gate-driver fault | PB12, nFAULT | TIM1 BKIN (BKINE) | Hardware path; no firmware involved |

Behaviour on each fault:

- **TIM1 break:** with OSSI = 1, all six outputs go to their idle state (low,
  so every gate is off) within the comparator delay of 31 ns maximum
  (DS12589 Table 73). The outputs stay latched off until firmware clears the
  break and sets MOE again.
- **TIM17 break:** with OIS1 = 1, the brake output goes to its idle state,
  which is *on*. That dumps the bus into the brake resistor while the inverter
  is off. This is how a hardware overvoltage event applies the brake without
  firmware. Check this behaviour during bring-up (gate-drive stage, with a
  bench supply raised past the trip point).

Thresholds and DAC codes are in
[calculations/bus-and-sense.md](calculations/bus-and-sense.md).

## Peripheral conflicts and how they were resolved

1. **USB and FDCAN1 both want PA11/PA12.** In LQFP64, FDCAN1 can only use
   PA11/PA12 or PB8/PB9. USB is fixed on PA11/PA12, so FDCAN1 goes to PB8/PB9.
2. **PB8 is also BOOT0.** On a new chip, BOOT0 is read from the pin, and the
   CAN transceiver's RXD idles high, so a blank chip starts in the system
   bootloader. That is harmless, because the gate driver stays disabled
   (conflict 3). At first programming over SWD, write the option bytes
   **nSWBOOT0 = 0** and **nBOOT0 = 1**. The boot mode then comes from the
   option bytes, and PB8 is free for FDCAN1_RX. This step is in the bring-up
   guide, and firmware should check it at startup.
3. **The system bootloader drives PWM pins.** AN2606 Rev 71 Table 116 lists
   these settings:
   - PA9 as USART1_TX: push-pull, idles high (INHB).
   - PA10 as USART1_RX and PA8 as I2C2_SDA: pull-ups (INHC, INHA).
   - PB12 to PB15 as SPI2, and PA4 to PA7 as SPI1.

   So in the bootloader the high-side inputs can read high. Two measures keep
   the bridge off:
   - **DRV_ENABLE on PB10.** No bootloader interface uses PB10, and a 100 kΩ
     external pull-down holds it low. The DRV8320H is therefore asleep, with
     its gates held off, whenever firmware is not running. Even if the inputs
     were active, the DRV8320H turns both MOSFETs of a leg off when INHx and
     INLx are both high.
   - **BRAKE_PWM on PB5**, not on PA6, which the bootloader drives as
     SPI1_MISO. PB5 isn't a JTAG pin, so it has no pull-up at reset either.
4. **Debug-pin pulls at reset.** PA15 (JTDI) and PB4 (NJTRST) have pull-ups
   at reset, and PA13/PA14 are SWD. None of them carries a power-switching
   signal. PA15 is the encoder chip select, so its reset pull-up keeps the
   encoder deselected.
5. **USB-C dead-battery pins.** PB4 and PB6 (UCPD1_CC2/CC1) are left unused,
   and firmware sets PWR_CR3.UCPD_DBDIS. The board terminates CC with
   discrete 5.1 kΩ resistors.
6. **DAC outputs.** PA4 and PA5 (DAC1_OUT1/2) carry nothing. DAC1_CH1 is used
   internally only.
7. **ADC pairing.** U (PA1) can be read by ADC1 or ADC2, V (PA7) only by
   ADC2, and W (PB0) only by ADC1. Injected sequence: ADC1 converts U then W,
   while ADC2 converts V then VBUS, so U and V are sampled at the same
   instant. All conversions are triggered by TIM1 at the counter peak, which
   is the centre of the PWM period.

## Reset and power-up state of the signals that matter

| Net | State before firmware runs | Why it is safe |
|---|---|---|
| DRV_ENABLE (PB10) | Floating input, held low by 100 kΩ | Gate driver in sleep; gates held low |
| INHx / INLx | Inputs, held low by the DRV8320H's internal 100 kΩ pull-downs; some driven in bootloader mode | The driver is disabled |
| BRAKE_PWM (PB5) | Floating input, held low by 100 kΩ | Brake off |
| DRV_NFAULT (PB12) | 10 kΩ pull-up | — |
| CAN_STB (PD2) | Pulled to standby | Transceiver silent |
| ENC_CS (PA15) | JTDI pull-up plus 10 kΩ pull-up | Encoder deselected |

The firmware start-up order is in the bring-up guide (still to be written):

1. Clocks.
2. GPIO safe states.
3. TIM1 with MOE = 0.
4. Comparators and DACs, with their break routes enabled.
5. Calibrate ADC offsets with the bridge disabled.
6. Check bus voltage, temperature and nFAULT.
7. Only then set DRV_ENABLE, wait the DRV8320H wake time (1 ms maximum),
   check nFAULT again, and set MOE.
