#!/usr/bin/env python3
"""Build Chapter 1 LED-driver schematics (BJT and MOSFET versions).

Outputs .kicad_sch files into the book repo's schematics/ folder and
validates each with kigen's independent validator.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic

OUT = str(Path(__file__).resolve().parents[2] / "schematics")

# Shared layout (sheet coordinates; y decreases downward on the page):
#   Load chain aligned with Q1 C/D-E/S pin column x=52.705:
#   +5V (52.705,45) -> LED D1 (52.705,35) -> R1 150R (52.705,25)
#   -> Q1 C/D pin (52.705,18.81); Q1 origin (50.8,15), E/S -> GND.
#   CTRL port J1 (20.32,15) pin (24.13,15) -> R2 horizontal (35,15)
#   -> Q1 control pin (46.99,15). MOSFET version adds R3 100k pull-down
#   at x=41 from the gate node to GND (41,-1).
#
# The rendered bench-build figures draw Q1 in the circled fuller
# symbol style of the Chapter 1 symbol figures (teaching figures);
# this KiCad source keeps the simplified uncircled symbols, per the
# book's schematics convention. Same circuit, same routing.

def base(transistor):
    sch = Schematic()
    sch.add_lib(kigen.resistor_def())
    sch.add_lib(kigen.led_def())
    sch.add_lib(kigen.vcc_def())
    sch.add_lib(kigen.gnd_def())
    sch.add_lib(kigen.in_port_def())
    if transistor == "npn":
        sch.add_lib(kigen.npn_def())
        sch.place("my:NPN", "Q1", "MMBT3904", 50.8, 15.0)
        r2val = "2.2k"
    else:
        sch.add_lib(kigen.nmos_def())
        sch.place("my:NMOS", "Q1", "2N7002", 50.8, 15.0)
        r2val = "100"
    sch.place("my:VCC", "#PWR01", "+5V", 52.705, 45.0, ref_hide=True)
    sch.place("my:LED", "D1", "LED_RED", 52.705, 35.0)
    sch.place("my:R", "R1", "150", 52.705, 25.0)
    sch.place("my:GND", "#PWR02", "GND", 52.705, 5.0, ref_hide=True)
    sch.place("my:IN", "J1", "CTRL", 20.32, 15.0)
    sch.place("my:R", "R2", r2val, 35.0, 15.0, angle=90)
    # top chain
    sch.wire((52.705, 42.46), (52.705, 38.81))  # VCC -> LED anode
    sch.wire((52.705, 31.19), (52.705, 27.54))  # LED cathode -> R1.1
    sch.wire((52.705, 22.46), (52.705, 18.81))  # R1.2 -> Q1 C/D
    sch.wire((52.705, 11.19), (52.705, 7.54))   # Q1 E/S -> GND
    # control chain
    sch.wire((24.13, 15.0), (32.46, 15.0))      # J1 -> R2
    if transistor == "nmos":
        sch.place("my:R", "R3", "100k", 41.0, 7.0)
        sch.place("my:GND", "#PWR03", "GND", 41.0, -3.0, ref_hide=True)
        sch.wire((37.54, 15.0), (41.0, 15.0))   # R2 -> tap
        sch.wire((41.0, 15.0), (46.99, 15.0))   # tap -> gate
        sch.wire((41.0, 15.0), (41.0, 9.54))    # tap -> R3.1
        sch.wire((41.0, 4.46), (41.0, -0.46))   # R3.2 -> GND
    else:
        sch.wire((37.54, 15.0), (46.99, 15.0))  # R2 -> base
    return sch


def main():
    jobs = [("npn", "ch01-bjt-led-driver.kicad_sch"),
            ("nmos", "ch01-mosfet-led-driver.kicad_sch")]
    rc = 0
    for kind, name in jobs:
        path = f"{OUT}/{name}"
        with open(path, "w") as f:
            f.write(base(kind).sexpr())
        errors, warnings = kigen.validate(path)
        print(f"{name}: errors={errors} warnings={warnings}")
        if errors:
            rc = 1
        else:
            print(f"{name}: VALIDATION PASSED")
    return rc


if __name__ == "__main__":
    sys.exit(main())
