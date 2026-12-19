#!/usr/bin/env python3
"""Build the Chapter 5 4-bit adder schematic: one 74HC283 (CD74HC283E),
A0-A3/B0-B3/CIN in from ports, S0-S3/COUT out to LED branches (1 kOhm
to GND, ~2.3 mA each, sourcing).

Pinout: Nexperia 74HC283 Rev. 03 Fig. 5 / TI CD74HC283 SCHS176E - the
scrambled one: S1 is pin 4, S2 pin 1, A3 pin 14, B3 pin 15. Bit
numbering here follows TI (S0-S3); same pins as Nexperia's S1-S4.

Layout (sheet coordinates, y up): U1 centred at (60, 45); inputs on
the left at 5.08 pitch, outputs on the right at 5.08 pitch, LED
branches horizontal (resistor then LED, anode left) to a shared GND
bus at x=96. Wires are split at T-junctions/taps; every pin must lie
on a wire net.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic

OUT = str(Path(__file__).resolve().parents[2] / "schematics")
U1X, U1Y = 60.0, 45.0
PORT_X = 20.0
BUS_X = 96.0

# (port ref, signal, 283 pin number) - left side, top to bottom
INPUTS = [("J1", "A0", "5"), ("J2", "A1", "3"), ("J3", "A2", "14"),
          ("J4", "A3", "12"), ("J5", "B0", "6"), ("J6", "B1", "2"),
          ("J7", "B2", "15"), ("J8", "B3", "11"), ("J9", "CIN", "7")]
# (signal, 283 pin number, resistor ref, LED ref) - right side, top to bottom
OUTPUTS = [("S0", "4", "R1", "D1"), ("S1", "1", "R2", "D2"),
           ("S2", "13", "R3", "D3"), ("S3", "10", "R4", "D4"),
           ("COUT", "9", "R5", "D5")]


def adder():
    sch = Schematic()
    ic = kigen.ic_box_def(
        "my:IC74HC283", "U", "4-bit binary full adder with fast carry",
        left=[(num, sig, "input") for (_, sig, num) in INPUTS],
        right=[(num, sig, "output") for (sig, num, _, _) in OUTPUTS],
        top=[("16", "VCC", "power_in")],
        bottom=[("8", "GND", "power_in")])
    for d in (ic, kigen.resistor_def(), kigen.led_def(), kigen.vcc_def(),
              kigen.gnd_def(), kigen.in_port_def()):
        sch.add_lib(d)
    sch.place("my:IC74HC283", "U1", "74HC283", U1X, U1Y)
    pin = {num: (U1X + dx, U1Y + dy)
           for num, (dx, dy) in ic.pin_xy.items()}

    # inputs: port -> U1 pin, straight horizontal wires
    for ref, sig, num in INPUTS:
        x, y = pin[num]
        sch.place("my:IN", ref, sig, PORT_X, y)
        sch.wire((PORT_X + 3.81, y), (x, y))

    # outputs: U1 pin -> 1k resistor -> LED -> shared GND bus
    for sig, num, rref, dref in OUTPUTS:
        x, y = pin[num]
        sch.place("my:R", rref, "1k", 79.0, y, angle=90)
        sch.place("my:LED", dref, "LED_RED", 88.0, y, angle=90)
        sch.wire((x, y), (76.46, y))            # U1 pin -> resistor
        sch.wire((81.54, y), (84.19, y))        # resistor -> LED anode
        sch.wire((91.81, y), (BUS_X, y))        # LED cathode -> GND bus
    # GND bus: split at every tap, then down to the GND symbol
    ys = [pin[num][1] for (_, num, _, _) in OUTPUTS]
    for y1, y2 in zip(ys, ys[1:]):
        sch.wire((BUS_X, y1), (BUS_X, y2))
    sch.place("my:GND", "#PWR02", "GND", BUS_X, 27.3, ref_hide=True)
    sch.wire((BUS_X, ys[-1]), (BUS_X, 29.84))

    # power: VCC on top, GND underneath
    sch.place("my:VCC", "#PWR01", "+5V", U1X, 74.5, ref_hide=True)
    sch.wire((U1X, 70.4), (U1X, 71.96))
    sch.place("my:GND", "#PWR03", "GND", U1X, 14.0, ref_hide=True)
    sch.wire((U1X, 19.6), (U1X, 16.54))
    return sch


def main():
    name = "ch05-adder-4bit.kicad_sch"
    path = f"{OUT}/{name}"
    with open(path, "w") as f:
        f.write(adder().sexpr())
    errors, warnings = kigen.validate(path)
    print(f"{name}: errors={errors}")
    for w in warnings:
        print(f"  warning: {w}")
    if errors:
        print(f"{name}: VALIDATION FAILED")
        return 1
    print(f"{name}: VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
