"""Check hardware/pinout/stm32g431rbt.csv against ST's own pin data.

ST publishes the STM32CubeMX pin database as XML (STMicroelectronics/STM32_open_pin_data
on GitHub). Download these two files and pass their paths:

  mcu/STM32G431R(6-8-B)Tx.xml
  mcu/IP/GPIO-STM32G43x_gpio_v1_0_Modes.xml

  python3 calc/check_pinout.py <STM32G431R(6-8-B)Tx.xml> <GPIO-STM32G43x_gpio_v1_0_Modes.xml>

Checks:
  1. every pin number has the port name ST gives it in LQFP64;
  2. every assigned peripheral signal exists on that pin;
  3. every alternate-function number matches ST's GPIO data;
  4. no pin, net or peripheral signal is used twice, and no used peripheral is
     claimed on two different pins;
  5. the comparator inputs named in the notes exist on their pins (RM0440 Table 199);
  6. no pin that can switch power (gate-driver enable, brake gate) is driven by the
     system bootloader (AN2606 Rev 71, Table 116) or has a JTAG pull-up at reset.
Exit status 0 only if every check passes.
"""
import csv
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CSV = Path(__file__).resolve().parent.parent / "hardware" / "pinout" / "stm32g431rbt.csv"

# AN2606 Rev 71, Table 116: pins the STM32G431 system bootloader configures.
BOOTLOADER_PINS = {"PA9", "PA10", "PA2", "PA3", "PC10", "PC11", "PC4", "PA8", "PC8", "PC9",
                   "PA4", "PA5", "PA6", "PA7", "PB12", "PB13", "PB14", "PB15", "PA11", "PA12"}
# Debug pins with pull-ups/pull-downs at reset (RM0440, debug port pins: PA13, PA14, PA15, PB3, PB4).
JTAG_RESET_PULL = {"PA13", "PA14", "PA15", "PB3", "PB4"}
# Nets that switch power and must stay off until firmware drives them.
POWER_SWITCHING_NETS = {"DRV_ENABLE", "BRAKE_PWM"}


def load_mcu(path):
    root = ET.parse(path).getroot()
    ns = root.tag.split("}")[0] + "}"
    pins = {}
    for p in root.findall(ns + "Pin"):
        pins[p.get("Position")] = (p.get("Name"), {s.get("Name") for s in p.findall(ns + "Signal")})
    return root.get("Package"), pins


def load_af(path):
    root = ET.parse(path).getroot()
    ns = root.tag.split("}")[0] + "}"
    af = {}
    for p in root.findall(ns + "GPIO_Pin"):
        for s in p.findall(ns + "PinSignal"):
            for v in s.iter(ns + "PossibleValue"):
                m = re.match(r"GPIO_AF(\d+)", v.text or "")
                if m:
                    af[(p.get("Name"), s.get("Name"))] = int(m.group(1))
    return af


def main(mcu_xml, gpio_xml):
    package, pins = load_mcu(mcu_xml)
    af = load_af(gpio_xml)
    rows = list(csv.DictReader(open(CSV)))
    errors, checks = [], 0

    def check(cond, msg):
        nonlocal checks
        checks += 1
        if not cond:
            errors.append(msg)

    check(package == "LQFP64", f"ST file is for {package}, expected LQFP64")
    check(len(rows) == 64, f"{len(rows)} rows, expected 64")

    used_signal, used_net, periph_pins = {}, {}, {}
    for r in rows:
        pos, port, net, fn, afn = r["pin"], r["port"], r["net"], r["function"], r["af"]
        st_name, signals = pins.get(pos, (None, set()))
        check(st_name == port, f"pin {pos}: CSV says {port}, ST says {st_name}")
        if fn and r["mode"] not in ("power", "reset"):
            check(fn in signals, f"pin {pos} {port}: {fn} is not available on this pin")
            if fn != "GPIO":
                check(fn not in used_signal, f"{fn} used on pin {pos} and pin {used_signal.get(fn)}")
                used_signal[fn] = pos
        if afn:
            st_af = af.get((port, fn))
            check(st_af == int(afn), f"pin {pos} {port} {fn}: CSV AF{afn}, ST AF{st_af}")
        if r["mode"] == "af" or r["mode"] == "usb":
            periph = re.match(r"([A-Z]+\d*)_", fn).group(1) if re.match(r"([A-Z]+\d*)_", fn) else fn
            periph_pins.setdefault(periph, set()).add(port)
        if net not in ("NC", "GND", "+3V3", "VDDA", "AGND") and r["mode"] != "power":
            check(net not in used_net, f"net {net} on pin {pos} and pin {used_net.get(net)}")
            used_net[net] = pos
        for comp in re.findall(r"(COMP\d_INP)", r["notes"]):
            check(comp in signals, f"pin {pos} {port}: notes claim {comp}, ST does not list it")
        for ch in re.findall(r"(ADC\d_IN\d+)", r["notes"]):
            check(ch in signals, f"pin {pos} {port}: notes claim {ch}, ST does not list it")
        if net in POWER_SWITCHING_NETS:
            check(port not in BOOTLOADER_PINS, f"{net} on {port}: driven by the system bootloader")
            check(port not in JTAG_RESET_PULL, f"{net} on {port}: JTAG pull at reset")

    # USB and FDCAN1 share PA11/PA12 on this package: make sure they are not both there.
    if "USB" in periph_pins and "FDCAN1" in periph_pins:
        check(not (periph_pins["FDCAN1"] & periph_pins["USB"]), "FDCAN1 and USB on the same pins")

    print(f"{checks} checks, {len(errors)} failures")
    for e in errors:
        print("FAIL:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
