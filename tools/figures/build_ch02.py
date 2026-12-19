#!/usr/bin/env python3
"""Build Chapter 2 schematics: discrete RTL NAND and CMOS NAND (74HC00)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic

# Rendered figures draw transistors in the circled symbol style
# (Chapters 1-2 presentation); KiCad sources keep simplified
# uncircled symbols. Same circuits and routing.

OUT = str(Path(__file__).resolve().parents[2] / "schematics")


def rtl_nand():
    sch = Schematic()
    for d in (kigen.resistor_def(), kigen.led_def(), kigen.vcc_def(),
              kigen.gnd_def(), kigen.npn_def(), kigen.in_port_def()):
        sch.add_lib(d)
    # main stack on Q1/Q2 pin column x=61.905 (transistor origins x=60)
    sch.place("my:VCC", "#PWR01", "+5V", 61.905, 52.0, ref_hide=True)
    sch.place("my:R", "R1", "4.7k", 61.905, 44.0)
    sch.place("my:NPN", "Q1", "2N3904", 60.0, 34.0)
    sch.place("my:NPN", "Q2", "2N3904", 60.0, 20.0)
    sch.place("my:GND", "#PWR02", "GND", 61.905, 10.0, ref_hide=True)
    sch.wire((61.905, 49.46), (61.905, 46.54))    # VCC -> R1
    sch.wire((61.905, 41.46), (80.0, 41.46))
    sch.wire((61.905, 41.46), (61.905, 37.81))    # bus -> Q1 C
    sch.wire((61.905, 30.19), (61.905, 23.81))    # Q1 E -> Q2 C
    sch.wire((61.905, 16.19), (61.905, 12.54))    # Q2 E -> GND
    # inputs
    sch.place("my:IN", "J1", "A", 22.0, 34.0)
    sch.place("my:R", "R2", "47k", 40.0, 34.0, angle=90)
    sch.wire((25.81, 34.0), (37.46, 34.0))
    sch.wire((42.54, 34.0), (56.19, 34.0))
    sch.place("my:IN", "J2", "B", 22.0, 20.0)
    sch.place("my:R", "R3", "47k", 40.0, 20.0, angle=90)
    sch.wire((25.81, 20.0), (37.46, 20.0))
    sch.wire((42.54, 20.0), (56.19, 20.0))
    # LED indicator branch (lights when output is HIGH)
    sch.wire((80.0, 41.46), (80.0, 36.54))
    sch.place("my:R", "R4", "330", 80.0, 34.0)
    sch.wire((80.0, 31.46), (80.0, 30.81))
    sch.place("my:LED", "D1", "LED_RED", 80.0, 27.0)
    sch.wire((80.0, 23.19), (80.0, 12.54))
    sch.place("my:GND", "#PWR03", "GND", 80.0, 10.0, ref_hide=True)
    return sch


def cmos_nand():
    sch = Schematic()
    for d in (kigen.vcc_def(), kigen.gnd_def(), kigen.pmos_def(),
              kigen.nmos_def(), kigen.in_port_def()):
        sch.add_lib(d)
    sch.place("my:VCC", "#PWR01", "VDD", 30.0, 53.0, ref_hide=True)
    sch.wire((30.0, 50.46), (30.0, 48.0))
    sch.wire((30.0, 48.0), (45.905, 48.0))        # VDD rail (split at taps)
    sch.wire((45.905, 48.0), (65.905, 48.0))
    sch.wire((65.905, 48.0), (70.0, 48.0))
    # PMOS pair (parallel, sources up)
    sch.place("my:PMOS", "Q1", "PMOS", 44.0, 40.0)
    sch.place("my:PMOS", "Q2", "PMOS", 64.0, 40.0)
    sch.wire((45.905, 43.81), (45.905, 48.0))
    sch.wire((65.905, 43.81), (65.905, 48.0))
    sch.wire((45.905, 36.19), (45.905, 32.0))
    sch.wire((65.905, 36.19), (65.905, 32.0))
    for x1, x2 in ((40.0, 45.905), (45.905, 55.905), (55.905, 65.905),
                   (65.905, 79.81)):              # output bus (split at taps)
        sch.wire((x1, 32.0), (x2, 32.0))
    # NMOS pair (series)
    sch.place("my:NMOS", "Q3", "NMOS", 54.0, 24.0)
    sch.place("my:NMOS", "Q4", "NMOS", 54.0, 10.0)
    sch.wire((55.905, 27.81), (55.905, 32.0))
    sch.wire((55.905, 20.19), (55.905, 13.81))
    sch.wire((55.905, 6.19), (55.905, 2.54))
    sch.place("my:GND", "#PWR02", "GND", 55.905, 0.0, ref_hide=True)
    # output port
    sch.place("my:IN", "J3", "Y", 76.0, 32.0)
    # input A -> Q1 G (PMOS) and Q3 G (NMOS)
    sch.place("my:IN", "J1", "A", 20.0, 40.0)
    sch.wire((23.81, 40.0), (36.0, 40.0))
    sch.wire((36.0, 40.0), (40.19, 40.0))
    sch.wire((36.0, 40.0), (36.0, 24.0))
    sch.wire((36.0, 24.0), (50.19, 24.0))
    # input B -> Q2 G (PMOS, routed over the top as in the figure)
    # and Q4 G (NMOS). Note: the book figure draws these integrated
    # MOSFETs in the circled fuller symbol style as a teaching
    # diagram; the KiCad source keeps the simplified symbols used
    # in schematics generally. Same circuit, same routing.
    sch.place("my:IN", "J2", "B", 20.0, 26.0)
    sch.wire((23.81, 26.0), (30.0, 26.0))
    sch.wire((30.0, 26.0), (38.0, 26.0))
    sch.wire((38.0, 26.0), (38.0, 46.3))
    sch.wire((38.0, 46.3), (57.5, 46.3))
    # drop clear of the figure's circled Q2 symbol (left edge
    # x=59.7), then straight in along the gate lead
    sch.wire((57.5, 46.3), (57.5, 40.0))
    sch.wire((57.5, 40.0), (60.19, 40.0))
    sch.wire((30.0, 26.0), (30.0, 10.0))
    sch.wire((30.0, 10.0), (50.19, 10.0))
    return sch


def main():
    jobs = [(rtl_nand, "ch02-rtl-nand.kicad_sch"),
            (cmos_nand, "ch02-cmos-nand.kicad_sch")]
    rc = 0
    for fn, name in jobs:
        path = f"{OUT}/{name}"
        with open(path, "w") as f:
            f.write(fn().sexpr())
        errors, warnings = kigen.validate(path)
        print(f"{name}: errors={errors}")
        for w in warnings:
            print(f"  warning: {w}")
        if errors:
            rc = 1
        else:
            print(f"{name}: VALIDATION PASSED")
    return rc


if __name__ == "__main__":
    sys.exit(main())
