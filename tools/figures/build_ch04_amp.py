#!/usr/bin/env python3
"""Build Chapter 4 (audio amplifiers) schematics.

Panels share the spec machinery of build_ch03_cookbook.py (same
component dicts, coordinates and wires) so the rendered figures in
render_ch04_amp.py cannot drift from the .kicad_sch sources.

Panels: common-emitter gain stage, differential pair, complementary
Class AB output stage, LM386 bench amplifier.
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

# Common-emitter stage: +12 V, Rc 4.7k, divider 47k/10k,
# emitter 220 (unbypassed) + 820 (bypassed). Ic ~1.4 mA, gain ~20.
PANELS.append(dict(
    figure="gain-stages", file="ch04-amp-common-emitter",
    title="Common-emitter gain stage",
    comps=[
        C("VCC", "#PWR01", "+12 V", 44, 66, ldx=2.2, ldy=1.2),
        C("R", "R3", "4.7 kΩ", 44, 56, ldx=3.2),
        C("NPN", "Q1", "2N3904", 42.095, 45, ldx=5.6),
        C("R", "R4", "220 Ω", 44, 36, ldx=3.2),
        C("R", "R5", "820 Ω", 44, 27, ldx=3.2),
        C("C", "C3", "47 µF", 56, 27, ldx=3.2),
        C("GND", "#PWR02", "GND", 44, 19, ldx=2.6, ldy=-1.2),
        C("GND", "#PWR03", "GND", 56, 19, ldx=2.6, ldy=-1.2),
        C("R", "R1", "47 kΩ", 28, 56, ldx=-3.2),
        C("R", "R2", "10 kΩ", 28, 36, ldx=-3.2),
        C("GND", "#PWR04", "GND", 28, 27, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN", 6, 45, ldx=0, ldy=3.4),
        C("C", "C1", "1 µF", 17, 45, angle=90, ldx=0, ldy=3.6),
        C("C", "C2", "1 µF", 58, 51, angle=90, ldx=0, ldy=3.6),
        C("OUT", "J2", "OUT", 72, 51, ldx=0, ldy=3.4),
    ],
    wires=(W((44, 63.46), (44, 58.54)) + W((28, 63.46), (44, 63.46)) +
           W((28, 63.46), (28, 58.54)) + W((28, 53.46), (28, 45)) +
           W((28, 45), (38.285, 45)) + W((28, 45), (28, 38.54)) +
           W((28, 33.46), (28, 29.54)) +
           W((44, 53.46), (44, 48.81)) + W((44, 51), (55.46, 51)) +
           W((60.54, 51), (68.19, 51)) +
           W((44, 41.19), (44, 38.54)) + W((44, 33.46), (44, 29.54)) +
           W((44, 24.46), (44, 21.54)) +
           W((44, 29.54), (56, 29.54)) + W((56, 24.46), (56, 21.54)) +
           W((9.81, 45), (14.46, 45)) + W((19.54, 45), (28, 45))),
    texts=[],
    xlim=(-2, 80), ylim=(12, 72)))

# Differential pair with tail current source (Chapter 3 Recipe 5).
PANELS.append(dict(
    figure="gain-stages", file="ch04-amp-diff-pair",
    title="Differential pair",
    comps=[
        C("VCC", "#PWR01", "+12 V", 42, 60, ldx=2.2, ldy=1.2),
        C("R", "R1", "4.7 kΩ", 30, 50, ldx=-3.2),
        C("R", "R2", "4.7 kΩ", 54, 50, ldx=3.2),
        C("NPN", "Q1", "2N3904", 28.095, 39, ldx=-1.0, ldy=-6.8),
        C("NPN", "Q2", "2N3904", 52.095, 39, ldx=5.6, ldy=-6.8),
        C("LOAD", "I1", "current source", 42, 20, ldx=0, ldy=0),
        C("GND", "#PWR02", "GND", 42, 10, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN +", 8, 39, ldx=0, ldy=3.4),
        C("OUT", "J2", "IN −", 70, 39, ldx=0, ldy=3.4),
        C("OUT", "J3", "OUT", 70, 45, ldx=0, ldy=3.4),
    ],
    wires=(W((42, 57.46), (30, 57.46)) + W((42, 57.46), (54, 57.46)) +
           W((30, 57.46), (30, 52.54)) + W((54, 57.46), (54, 52.54)) +
           W((30, 47.46), (30, 42.81)) + W((54, 47.46), (54, 42.81)) +
           W((54, 45), (66.19, 45)) +
           W((30, 35.19), (30, 28)) + W((54, 35.19), (54, 28)) +
           W((30, 28), (54, 28)) + W((42, 28), (42, 25.08)) +
           W((42, 14.92), (42, 12.54)) +
           W((11.81, 39), (24.285, 39)) +
           # IN - routes over Q2 to its base pin (dotless crossings
           # of the OUT wire and R2 column), not through the symbol
           W((66.19, 39), (62, 39)) + W((62, 39), (62, 47)) +
           W((62, 47), (46, 47)) + W((46, 47), (46, 39)) +
           W((46, 39), (48.285, 39))),
    texts=[(42, 30.5, "emitters joined", "center")],
    xlim=(-2, 80), ylim=(4, 66)))

# Complementary Class AB emitter-follower output, diode bias.
# +/-9 V, 64 ohm headphones, 2N3904/2N3906.
PANELS.append(dict(
    figure="output-stage", file="ch04-amp-class-ab-output",
    title="Class AB complementary output stage",
    comps=[
        C("VCC", "#PWR01", "+9 V", 44, 68, ldx=2.2, ldy=1.2),
        C("NPN", "Q1", "2N3904", 42.095, 58, ldx=5.6),
        C("R", "R3", "10 Ω", 44, 50, ldx=3.2),
        C("R", "R4", "10 Ω", 44, 38, ldx=3.2),
        C("PNP", "Q2", "2N3906", 42.095, 28, ldx=5.6),
        C("VCC", "#PWR02", "−9 V", 44, 16, angle=180, ldx=2.2, ldy=-1.2),
        C("R", "R1", "4.7 kΩ", 28, 63, ldx=-3.2),
        C("DIODE", "D1", "1N4148", 28, 52, ldx=-3.2),
        C("DIODE", "D2", "1N4148", 28, 44, ldx=-3.2),
        C("R", "R2", "4.7 kΩ", 28, 25, ldx=-3.2),
        C("IN", "J1", "IN", 6, 58, ldx=0, ldy=3.4),
        C("C", "C1", "1 µF", 16, 58, angle=90, ldx=0, ldy=3.6),
        C("LOAD", "SP1", "64 Ω phones", 58, 32, ldx=0, ldy=0),
        C("GND", "#PWR03", "GND", 58, 22, ldx=2.6, ldy=-1.2),
        C("OUT", "J2", "OUT", 72, 44, ldx=0, ldy=3.4),
    ],
    wires=(W((44, 65.46), (44, 61.81)) + W((28, 65.46), (44, 65.46)) +
           W((28, 65.46), (28, 65.54)) + W((28, 60.46), (28, 58)) +
           W((28, 58), (38.285, 58)) + W((28, 58), (28, 54.54)) +
           W((28, 49.46), (28, 46.54)) + W((28, 41.46), (28, 28)) +
           W((28, 28), (38.285, 28)) + W((28, 28), (28, 27.54)) +
           W((28, 22.46), (28, 18.54)) + W((28, 18.54), (44, 18.54)) +
           W((44, 54.19), (44, 52.54)) + W((44, 47.46), (44, 44)) +
           W((44, 44), (68.19, 44)) + W((58, 44), (58, 37.08)) +
           W((58, 26.92), (58, 24.54)) +
           W((44, 44), (44, 40.54)) + W((44, 35.46), (44, 31.81)) +
           W((44, 24.19), (44, 18.54)) +
           W((9.81, 58), (13.46, 58)) + W((18.54, 58), (28, 58))),
    texts=[(11, 44, "bias string:\ntwo diode drops", "center")],
    xlim=(-2, 82), ylim=(10, 74)))

# LM386 bench amplifier. U1 centre (44,40); pin tips x=28.76/59.24,
# y=47.62/42.54/37.46/32.38 (see build_ch03_cookbook LM386 def).
#
# Layout notes (fine-tooth-comb pass): the output wire drops from
# pin 5 to y=25 and runs under the bypass/decoupling ground symbols,
# so no wire crosses a capacitor lead (previously the output wire
# crossed the C3 and C4 leads at their plates, reading as a
# connection). Pin 4 (GND) drops at x=27 to the ground node instead
# of running down the R1 body, which had shorted pin 3 (+IN) to
# ground. (The VS wire still crosses C3's lower lead at x=70: a
# plain right-angle crossing, no dot, well clear of the +9 V
# junction at x=80.) The Zobel R2+C6 taps the pin-5 node on the
# chip side of C5, as the chapter text describes ("R2 + C6 from
# pin 5 to ground", the TI typical-application arrangement).
PANELS.append(dict(
    figure="bench-amp", file="ch04-amp-lm386",
    title="Bench amplifier: LM386",
    comps=[
        C("LM386", "U1", "LM386N-3", 44, 40, ldx=0, ldy=0),
        C("IN", "J1", "IN", 6, 37.46, ldx=0, ldy=3.4),
        C("C", "C1", "1 µF", 16, 37.46, angle=90, ldx=0, ldy=4.4),
        C("R", "R1", "10 kΩ vol.", 24, 28, ldx=3.6, ldy=-0.5),
        C("GND", "#PWR01", "GND", 24, 20, ldx=2.6, ldy=-1.2),
        C("C", "C2", "10 µF gain", 44, 54, angle=90, ldx=0, ldy=4.6),
        C("C", "C3", "10 µF", 70, 39, ldx=3.4, ldy=1.2),
        C("GND", "#PWR03", "GND", 70, 33, ldx=2.6, ldy=-1.2),
        C("VCC", "#PWR04", "+9 V", 80, 48, ldx=2.2, ldy=1.2),
        C("C", "C4", "100 µF", 80, 34, ldx=3.2),
        C("GND", "#PWR05", "GND", 80, 28, ldx=2.6, ldy=-1.2),
        C("C", "C5", "250 µF", 77, 25, angle=90, ldx=2.0, ldy=-4.6),
        C("R", "R2", "10 Ω", 68, 19, ldx=3.2),
        C("C", "C6", "47 nF", 68, 11, ldx=3.2),
        C("GND", "#PWR06", "GND", 68, 5, ldx=2.6, ldy=-1.2),
        C("LOAD", "SP1", "8 Ω", 94, 19.92, ldx=0, ldy=0),
        C("GND", "#PWR07", "GND", 94, 11.5, ldx=2.6, ldy=-1.2),
    ],
    wires=(W((9.81, 37.46), (13.46, 37.46)) +
           W((18.54, 37.46), (24, 37.46)) + W((24, 37.46), (28.76, 37.46)) +
           W((24, 37.46), (24, 30.54)) + W((24, 25.46), (24, 22.54)) +
           W((28.76, 42.54), (21.5, 42.54)) + W((21.5, 42.54), (21.5, 22.54)) +
           W((21.5, 22.54), (24, 22.54)) +
           W((28.76, 32.38), (27, 32.38)) + W((27, 32.38), (27, 22.54)) +
           W((27, 22.54), (24, 22.54)) +
           W((28.76, 47.62), (28.76, 54)) + W((28.76, 54), (41.46, 54)) +
           W((46.54, 54), (59.24, 54)) + W((59.24, 54), (59.24, 47.62)) +
           W((59.24, 42.54), (70, 42.54)) + W((70, 42.54), (70, 41.54)) +
           W((70, 36.46), (70, 35.54)) +
           W((59.24, 37.46), (80, 37.46)) + W((80, 37.46), (80, 45.46)) +
           W((80, 37.46), (80, 36.54)) + W((80, 31.46), (80, 30.54)) +
           W((59.24, 32.38), (62, 32.38)) + W((62, 32.38), (62, 25)) +
           W((62, 25), (68, 25)) + W((68, 25), (74.46, 25)) +
           W((79.54, 25), (94, 25)) +
           W((94, 14.84), (94, 14.04)) +
           W((68, 25), (68, 21.54)) + W((68, 16.46), (68, 13.54)) +
           W((68, 8.46), (68, 7.54))),
    texts=[(46, 21, "pins 1–8 cap: gain 200 (omit for gain 20)", "center")],
    xlim=(-2, 106), ylim=(2, 62)))

def main():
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
