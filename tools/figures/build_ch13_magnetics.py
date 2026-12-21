#!/usr/bin/env python3
"""Build Chapter 13 (magnetics) schematics.

Panels share the spec machinery of build_ch03_cookbook.py so the
rendered figures in render_ch13_magnetics.py cannot drift from the
.kicad_sch sources. Panels: low-voltage transformer turns-ratio
bench, boost converter (recognition).

Transformer pin tips relative to centre: primary (-5.08, +/-3.81),
secondary (+5.08, +/-3.81), phase dots beside the top pins.
Inductor/resistor/diode pins (0, +/-2.54); angle 90 lays a part
horizontal (pin 1 on the left). MOSFET pin tips relative to centre:
gate (-3.81, 0), drain (+1.905, +3.81), source (+1.905, -3.81).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from build_ch03_cookbook import C, W, build_panel

# Rendered figures draw transistors in the circled symbol style
# (Chapters 1-2 presentation); KiCad sources keep simplified
# uncircled symbols. Same circuits and routing.

OUT = str(Path(__file__).resolve().parents[2] / "schematics")

PANELS = []

# Turns-ratio bench: isolated 12 V AC (wall transformer secondary or
# function generator) into the primary, meter/load on the secondary.
# Nothing in this panel is mains: the 12 V AC source is the output of
# a finished, enclosed supply, and the loose transformer under test
# only ever sees that 12 V.
PANELS.append(dict(
    figure="transformer-bench", file="ch13-magnetics-transformer-bench",
    title="Turns-ratio bench (low voltage only)",
    comps=[
        C("IN", "J1", "12 V AC", 14, 48, ldx=0, ldy=4.2),
        C("IN", "J2", "return", 14, 32, ldx=0, ldy=-4.2),
        C("XFMR", "T1", "small transformer", 42, 40, ldx=0, ldy=-7.6),
        C("R", "R1", "load 100 Ω", 70, 40, ldx=4.6),
        C("OUT", "J3", "Vs (AC volts)", 84, 43.81, ldx=0, ldy=4.2),
    ],
    wires=(W((17.81, 48), (36.92, 48)) + W((36.92, 48), (36.92, 43.81)) +
           W((17.81, 32), (36.92, 32)) + W((36.92, 32), (36.92, 36.19)) +
           W((47.08, 43.81), (70, 43.81)) + W((70, 43.81), (70, 42.54)) +
           W((70, 37.46), (70, 36.19)) + W((47.08, 36.19), (70, 36.19)) +
           W((70, 43.81), (80.19, 43.81))),
    texts=[(28, 52.5, "measure Vp here", "center"),
           (58, 30.5, "secondary floats:\nno shared ground", "center"),
           (42, 24.5, "dots mark the in-phase ends", "center")],
    xlim=(2, 92), ylim=(18, 64)))

# Boost converter, recognition level: switch on, inductor current
# ramps up; switch off, the inductor pushes current through the
# diode into the output capacitor at a higher voltage.
PANELS.append(dict(
    figure="boost", file="ch13-magnetics-boost",
    title="Boost converter (recognition)",
    comps=[
        C("VCC", "#PWR01", "+5 V", 14, 48, ldx=2.2, ldy=1.2),
        C("L", "L1", "47 µH", 30, 45.46, angle=90, ldx=0, ldy=3.8),
        C("NMOS", "Q1", "logic-level MOSFET", 50.095, 32,
          ldx=0, ldy=-8.2),
        C("IN", "J1", "gate drive (PWM)", 22, 32, ldx=0, ldy=4.2),
        C("DIODE", "D1", "Schottky", 64, 45.46, angle=90, ldx=0,
          ldy=3.8),
        C("C", "C1", "100 µF", 80, 36, ldx=3.4),  # value clear of the R1 lead
        C("R", "R1", "load", 92, 36, ldx=3.4),
        C("GND", "#PWR02", "GND", 64, 24.46, ldx=2.6, ldy=-1.2),
        C("OUT", "J2", "Vout > 5 V", 104, 45.46, ldx=0, ldy=4.2),
    ],
    wires=(W((14, 45.46), (27.46, 45.46)) + W((32.54, 45.46), (52, 45.46)) +
           W((52, 45.46), (52, 35.81)) +
           W((52, 28.19), (52, 27)) + W((52, 27), (64, 27)) +
           W((64, 27), (80, 27)) + W((80, 27), (92, 27)) +
           W((25.81, 32), (46.285, 32)) +
           W((52, 45.46), (61.46, 45.46)) + W((66.54, 45.46), (80, 45.46)) +
           W((80, 45.46), (92, 45.46)) +
           W((80, 45.46), (80, 38.54)) + W((80, 33.46), (80, 27)) +
           W((92, 45.46), (92, 38.54)) + W((92, 33.46), (92, 27)) +
           W((92, 45.46), (100.19, 45.46))),
    texts=[(30, 54.5, "switch on: current ramps up in L1", "center"),
           (64, 54.5, "switch off: L1 pushes\nthrough D1 into C1",
            "center")],
    xlim=(2, 116), ylim=(16, 62)))


def main():
    # Optional args: substrings of panel file names to build only those
    # (rebuilding all churns UUIDs in every .kicad_sch).
    only = sys.argv[1:]
    rc = 0
    for panel in PANELS:
        if only and not any(s in panel["file"] for s in only):
            continue
        path = f"{OUT}/{panel['file']}.kicad_sch"
        with open(path, "w") as f:
            f.write(build_panel(panel).sexpr())
        errors, warnings = kigen.validate(path)
        print(f"{panel['file']}: errors={errors} warnings={warnings}")
        if errors:
            rc = 1
    print("ALL VALIDATION PASSED" if rc == 0 else "VALIDATION FAILED")
    return rc


if __name__ == "__main__":
    sys.exit(main())
