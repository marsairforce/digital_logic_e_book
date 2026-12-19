#!/usr/bin/env python3
"""Build the Chapter 2 Schmitt trigger schematic: emitter-coupled pair
(Q1/Q2, 2N3904) with Q2's base fed by a divider from Q1's collector
(the Wikipedia classic), plus a Q3 buffer driving the LED indicator.

Layout notes (sheet coordinates, y up; NPN base left / collector
top-right / emitter bottom-right):
- Q1 left, Q2 right, same height. Rc1/Rc2 vertical above each collector.
- R1 horizontal on the Q1-collector node at y=37.81, dropping at x=59.5
  (clear of the figure's circled Q2 symbol) into Q2's base lead. R2 hangs off the R1 wire (tap at x=58) down to GND.
- The common-emitter bus sits LOW (y=10), below R2's GND symbol, so
  R2's vertical drop never crosses it; both emitters drop to the bus and
  Re (the tail resistor) drops from the bus to its own GND.
- Output bus at y=41.46 from the Q2-collector node to the Y port; Q3's
  base resistor taps the bus at x=76. Q3's collector branch (470 ohm +
  LED to +5 V) stands to the right of the bus end, so the bus never
  crosses the LED branch.
- Every T-junction is split: wires only join at shared endpoints.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic

# Rendered figures draw transistors in the circled symbol style
# (Chapters 1-2 presentation); KiCad sources keep simplified
# uncircled symbols. Same circuits and routing.

OUT = str(Path(__file__).resolve().parents[2] / "schematics")


def schmitt():
    sch = Schematic()
    for d in (kigen.resistor_def(), kigen.led_def(), kigen.vcc_def(),
              kigen.gnd_def(), kigen.npn_def(), kigen.in_port_def()):
        sch.add_lib(d)
    # transistors
    sch.place("my:NPN", "Q1", "2N3904", 40.0, 34.0)
    sch.place("my:NPN", "Q2", "2N3904", 66.0, 34.0)
    sch.place("my:NPN", "Q3", "2N3904", 92.35, 24.0)
    # collector loads + supplies
    sch.place("my:VCC", "#PWR01", "+5V", 41.905, 52.0, ref_hide=True)
    sch.place("my:R", "Rc1", "3.3k", 41.905, 44.0)
    sch.place("my:VCC", "#PWR02", "+5V", 67.905, 52.0, ref_hide=True)
    sch.place("my:R", "Rc2", "2.2k", 67.905, 44.0)
    # feedback divider Q1 collector -> Q2 base
    sch.place("my:R", "R1", "2.2k", 52.0, 37.81, angle=90)
    sch.place("my:R", "R2", "4.7k", 58.0, 26.0)
    sch.place("my:GND", "#PWR03", "GND", 58.0, 14.0, ref_hide=True)
    # input network
    sch.place("my:IN", "J1", "IN", 14.0, 34.0)
    sch.place("my:R", "Rin", "4.7k", 26.0, 34.0, angle=90)
    sch.place("my:R", "Rpd", "100k", 32.0, 24.0)
    sch.place("my:GND", "#PWR04", "GND", 32.0, 14.0, ref_hide=True)
    # common-emitter tail
    sch.place("my:R", "Re", "1.0k", 54.905, 2.0)
    sch.place("my:GND", "#PWR05", "GND", 54.905, -4.0, ref_hide=True)
    # output port
    sch.place("my:IN", "J2", "Y", 84.0, 41.46)
    # Q3 buffer + LED indicator branch
    sch.place("my:R", "Rb3", "10k", 82.0, 24.0, angle=90)
    sch.place("my:R", "Rled", "470", 94.255, 34.0)
    sch.place("my:LED", "D1", "LED_RED", 94.255, 41.0)
    sch.place("my:VCC", "#PWR06", "+5V", 94.255, 50.0, ref_hide=True)
    sch.place("my:GND", "#PWR07", "GND", 94.255, 14.0, ref_hide=True)

    # Q1 collector node: VCC -> Rc1 -> Q1 C, then R1 across to Q2 base
    sch.wire((41.905, 49.46), (41.905, 46.54))    # VCC -> Rc1
    sch.wire((41.905, 41.46), (41.905, 37.81))    # Rc1 -> Q1 C
    sch.wire((41.905, 37.81), (49.46, 37.81))     # Q1 C -> R1
    sch.wire((54.54, 37.81), (58.0, 37.81))       # R1 -> R2 tap (split)
    sch.wire((58.0, 37.81), (59.5, 37.81))        # R2 tap -> Q2 B drop
    sch.wire((59.5, 37.81), (59.5, 34.0))         # drop, clear of circle
    sch.wire((59.5, 34.0), (62.19, 34.0))         # -> Q2 B lead
    # R2: Q2-base node -> GND
    sch.wire((58.0, 37.81), (58.0, 28.54))        # tap -> R2
    sch.wire((58.0, 23.46), (58.0, 16.54))        # R2 -> GND
    # Q2 collector node: VCC -> Rc2 -> Q2 C, then the output bus
    sch.wire((67.905, 49.46), (67.905, 46.54))    # VCC -> Rc2
    sch.wire((67.905, 41.46), (67.905, 37.81))    # Rc2 -> Q2 C
    sch.wire((67.905, 41.46), (76.0, 41.46))      # bus -> Q3 tap (split)
    sch.wire((76.0, 41.46), (87.81, 41.46))       # Q3 tap -> Y port pin
    # Q3 base resistor taps the output bus
    sch.wire((76.0, 41.46), (76.0, 24.0))         # tap down
    sch.wire((76.0, 24.0), (79.46, 24.0))         # -> Rb3
    sch.wire((84.54, 24.0), (88.54, 24.0))        # Rb3 -> Q3 B
    # Q3 collector branch: 470 ohm + LED up to +5 V
    sch.wire((94.255, 47.46), (94.255, 44.81))    # VCC -> LED anode
    sch.wire((94.255, 37.19), (94.255, 36.54))    # LED cathode -> Rled
    sch.wire((94.255, 31.46), (94.255, 27.81))    # Rled -> Q3 C
    # Q3 emitter -> GND
    sch.wire((94.255, 20.19), (94.255, 16.54))    # Q3 E -> GND
    # common emitters: both drop to the low bus, Re tails off to GND
    sch.wire((41.905, 30.19), (41.905, 10.0))     # Q1 E down
    sch.wire((67.905, 30.19), (67.905, 10.0))     # Q2 E down
    sch.wire((41.905, 10.0), (54.905, 10.0))      # bus -> Re tap (split)
    sch.wire((54.905, 10.0), (67.905, 10.0))      # Re tap -> Q2 E drop
    sch.wire((54.905, 10.0), (54.905, 4.54))      # tap -> Re
    sch.wire((54.905, -0.54), (54.905, -1.46))    # Re -> GND
    # input: IN -> Rin -> Q1 B, with Rpd to GND
    sch.wire((17.81, 34.0), (23.46, 34.0))        # IN -> Rin
    sch.wire((28.54, 34.0), (32.0, 34.0))         # Rin -> Rpd tap (split)
    sch.wire((32.0, 34.0), (36.19, 34.0))         # Rpd tap -> Q1 B
    sch.wire((32.0, 34.0), (32.0, 26.54))         # tap -> Rpd
    sch.wire((32.0, 21.46), (32.0, 16.54))        # Rpd -> GND
    return sch


def main():
    name = "ch02-schmitt-trigger.kicad_sch"
    path = f"{OUT}/{name}"
    with open(path, "w") as f:
        f.write(schmitt().sexpr())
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
