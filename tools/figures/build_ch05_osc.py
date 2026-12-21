#!/usr/bin/env python3
"""Build Chapter 5 (oscillators) schematics.

Panels share the spec machinery of build_ch03_cookbook.py so the
rendered figures in render_ch05_osc.py cannot drift from the
.kicad_sch sources. Panels: two-transistor astable, Schmitt RC,
ring oscillator, Wien bridge, phase-shift, LC gallery (Colpitts,
Hartley, Clapp, Armstrong), Pierce crystal.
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

# Two-transistor astable LED flasher, +5 V.
# Q1 centre (24.095,34): collector (26,37.81), emitter (26,30.19),
# base (20.285,34). Q2 centre (70.095,34): collector (72,37.81),
# emitter (72,30.19), base (66.285,34).
PANELS.append(dict(
    figure="relaxation", file="ch05-osc-astable",
    title="Two-transistor astable",
    comps=[
        C("VCC", "#PWR01", "+5 V", 49, 62, ldx=2.2, ldy=1.2),
        C("R", "R1", "470 Ω", 26, 54, ldx=-3.2),
        C("LED", "D1", "LED", 26, 45, ldx=-3.4),
        C("R", "R2", "470 Ω", 72, 54, ldx=3.2),
        C("LED", "D2", "LED", 72, 45, ldx=4.8),  # clear of the LED arrows
        C("NPN", "Q1", "2N3904", 24.095, 34, ldx=-1.0, ldy=-6.8),
        C("NPN", "Q2", "2N3904", 70.095, 34, ldx=5.6, ldy=-6.8),
        C("GND", "#PWR02", "GND", 26, 23, ldx=2.6, ldy=-1.2),
        C("GND", "#PWR03", "GND", 72, 23, ldx=2.6, ldy=-1.2),
        C("R", "R3", "47 kΩ", 14, 48, ldx=-3.2),
        C("R", "R4", "47 kΩ", 84, 48, ldx=3.2),
        C("C", "C1", "10 µF", 49, 46, angle=90, ldx=0, ldy=3.6),
        C("C", "C2", "10 µF", 49, 18, angle=90, ldx=0, ldy=-3.8),
    ],
    wires=(W((26, 59.46), (49, 59.46)) + W((49, 59.46), (72, 59.46)) +
           W((26, 59.46), (26, 56.54)) + W((72, 59.46), (72, 56.54)) +
           W((14, 59.46), (26, 59.46)) + W((14, 59.46), (14, 50.54)) +
           W((72, 59.46), (84, 59.46)) + W((84, 59.46), (84, 50.54)) +
           W((26, 51.46), (26, 48.81)) + W((72, 51.46), (72, 48.81)) +
           W((26, 41.19), (26, 39)) + W((26, 39), (26, 37.81)) +
           W((72, 41.19), (72, 39)) + W((72, 39), (72, 37.81)) +
           W((26, 30.19), (26, 25.54)) + W((72, 30.19), (72, 25.54)) +
           W((14, 45.46), (14, 34)) + W((14, 34), (20.285, 34)) +
           # R4 joins Q2's base node via the C1 vertical at x=60,
           # routing over the top instead of through Q2's symbol
           W((84, 45.46), (84, 42)) + W((84, 42), (60, 42)) +
           # C1: Q1 collector -> Q2 base (upper route)
           W((26, 39), (38, 39)) + W((38, 39), (38, 46)) +
           W((38, 46), (46.46, 46)) + W((51.54, 46), (60, 46)) +
           W((60, 46), (60, 34)) + W((60, 34), (66.285, 34)) +
           # C2: Q2 collector -> Q1 base (lower route, crosses Q2
           # base wire without a junction dot, as in textbooks)
           W((72, 39), (64, 39)) + W((64, 39), (64, 18)) +
           W((51.54, 18), (64, 18)) + W((14, 18), (46.46, 18)) +
           W((14, 18), (14, 34))),
    texts=[(49, 35, "cross-coupled:\neach collector drives\nthe other base",
            "center")],
    xlim=(2, 96), ylim=(10, 68)))

# Schmitt-trigger RC oscillator (74HC14).
PANELS.append(dict(
    figure="relaxation", file="ch05-osc-schmitt-rc",
    title="Schmitt RC oscillator",
    comps=[
        C("INV", "U1", "74HC14", 40, 40, ldx=0, ldy=-6.5),
        C("R", "R1", "10 kΩ", 40, 52, angle=90, ldx=0, ldy=3.6),
        C("C", "C1", "100 nF", 26, 30, ldx=-3.2),
        C("GND", "#PWR01", "GND", 26, 21, ldx=2.6, ldy=-1.2),
        C("OUT", "J1", "OUT", 66, 40, ldx=0, ldy=3.4),
    ],
    wires=(W((34.92, 40), (26, 40)) + W((26, 40), (26, 32.54)) +
           W((26, 27.46), (26, 23.54)) +
           W((46.35, 40), (62.19, 40)) +
           W((26, 40), (26, 52)) + W((26, 52), (37.46, 52)) +
           W((42.54, 52), (54, 52)) + W((54, 52), (54, 40))),
    texts=[(40, 61, "power pins not shown", "center"),
           (54, 34, "output feeds back\nthrough R1", "center")],
    xlim=(12, 76), ylim=(14, 68)))

# Ring oscillator: three inverters in a loop.
PANELS.append(dict(
    figure="ring", file="ch05-osc-ring",
    title="Ring oscillator (odd number of inverters)",
    comps=[
        C("INV", "U1", "74HC04", 24, 40, ldx=0, ldy=-6.5),
        C("INV", "U2", "74HC04", 50, 40, ldx=0, ldy=-6.5),
        C("INV", "U3", "74HC04", 76, 40, ldx=0, ldy=-6.5),
        C("OUT", "J1", "OUT", 96, 40, ldx=0, ldy=3.4),
    ],
    wires=(W((30.35, 40), (44.92, 40)) + W((56.35, 40), (70.92, 40)) +
           W((82.35, 40), (92.19, 40)) +
           W((82.35, 40), (82.35, 52)) + W((18.92, 52), (82.35, 52)) +
           W((18.92, 52), (18.92, 40))),
    texts=[(50, 56, "output back to input: the loop can never settle",
            "center")],
    xlim=(8, 104), ylim=(28, 62)))

# Wien-bridge sine oscillator, op-amp, diode amplitude limiting.
# R 16k, C 10nF -> ~1 kHz. Gain 3: Rf 20k over R1 10k.
PANELS.append(dict(
    figure="sine", file="ch05-osc-wien",
    title="Wien-bridge oscillator (~1 kHz)",
    comps=[
        C("OPAMP", "U1", "TL071", 52, 40, ldx=0, ldy=-7.5),
        C("R", "R3", "16 kΩ", 30, 37.46, angle=90, ldx=0, ldy=3.6),
        C("C", "C1", "10 nF", 16, 37.46, angle=90, ldx=0, ldy=3.6),
        C("R", "R4", "16 kΩ", 8, 28, ldx=-3.2),
        C("C", "C2", "10 nF", 8, 18, ldx=-3.2),
        C("GND", "#PWR01", "GND", 8, 9, ldx=2.6, ldy=-1.2),
        C("R", "R1", "10 kΩ", 40, 30, ldx=-3.2),
        C("GND", "#PWR02", "GND", 40, 21, ldx=2.6, ldy=-1.2),
        C("R", "R2", "20 kΩ", 52, 52, angle=90, ldx=6, ldy=0),  # right: D1/D2 bodies above/below
        C("DIODE", "D1", "1N4148", 52, 58, angle=90, ldx=0, ldy=3.4),
        C("DIODE", "D2", "1N4148", 52, 46, angle=270, ldx=4.2, ldy=0),
        C("OUT", "J1", "OUT", 78, 40, ldx=0, ldy=3.4),
    ],
    wires=(W((58.35, 40), (74.19, 40)) +
           W((58.35, 40), (66, 40)) + W((66, 40), (66, 58)) +
           W((54.54, 58), (66, 58)) + W((49.46, 58), (40, 58)) +
           W((40, 58), (40, 42.54)) +
           W((66, 40), (66, 46)) + W((54.54, 46), (66, 46)) +
           W((49.46, 46), (40, 46)) + W((40, 46), (40, 42.54)) +
           W((66, 52), (54.54, 52)) + W((49.46, 52), (40, 52)) +
           W((40, 52), (40, 42.54)) +
           W((46.92, 42.54), (40, 42.54)) +
           W((40, 42.54), (40, 32.54)) + W((40, 27.46), (40, 23.54)) +
           W((46.92, 37.46), (32.54, 37.46)) +
           W((27.46, 37.46), (18.54, 37.46)) +
           W((13.46, 37.46), (8, 37.46)) + W((8, 37.46), (8, 30.54)) +
           W((8, 25.46), (8, 20.54)) + W((8, 15.46), (8, 11.54)) +
           W((58.35, 40), (66, 40))),
    texts=[(24, 46, "Wien network:\nseries R3C1, parallel R4C2",
            "center"),
           (52, 66, "diodes limit amplitude", "center")],
    xlim=(-4, 88), ylim=(4, 70)))

# Phase-shift oscillator: three RC sections, gain -29.
# R 10k, C 10nF -> f = 1/(2 pi R C sqrt(6)) ~ 650 Hz.
PANELS.append(dict(
    figure="sine", file="ch05-osc-phase-shift",
    title="Phase-shift oscillator (~650 Hz)",
    comps=[
        C("OPAMP", "U1", "TL071", 66, 40, ldx=0, ldy=-7.5),
        C("R", "R4", "300 kΩ", 66, 54, angle=90, ldx=0, ldy=3.6),
        C("C", "C1", "10 nF", 14, 42.54, angle=90, ldx=0, ldy=3.6),
        C("C", "C2", "10 nF", 30, 42.54, angle=90, ldx=0, ldy=3.6),
        C("C", "C3", "10 nF", 46, 42.54, angle=90, ldx=0, ldy=3.6),
        C("R", "R1", "10 kΩ", 22, 32, ldx=-3.2),
        C("R", "R2", "10 kΩ", 38, 32, ldx=-3.2),
        C("GND", "#PWR01", "GND", 22, 23, ldx=2.6, ldy=-1.2),
        C("GND", "#PWR02", "GND", 38, 23, ldx=2.6, ldy=-1.2),
        C("R", "R3", "10 kΩ", 60.92, 32, ldx=-8.6),  # left: right side is U1 label
        C("GND", "#PWR04", "GND", 60.92, 23, ldx=2.6, ldy=-1.2),
        C("OUT", "J1", "OUT", 92, 40, ldx=0, ldy=3.4),
        C("GND", "#PWR05", "GND", 56, 28, ldx=-5.6, ldy=-3.4),  # clear of R3 lead
    ],
    wires=(W((72.35, 40), (88.19, 40)) +
           W((60.92, 37.46), (56, 37.46)) + W((56, 37.46), (56, 30.54)) +
           W((80, 40), (80, 54)) + W((68.54, 54), (80, 54)) +
           W((63.46, 54), (54, 54)) + W((54, 54), (54, 42.54)) +
           W((60.92, 42.54), (54, 42.54)) +
           W((60.92, 42.54), (60.92, 34.54)) +
           W((60.92, 29.46), (60.92, 25.54)) +
           W((48.54, 42.54), (54, 42.54)) +
           W((43.46, 42.54), (38, 42.54)) + W((38, 42.54), (38, 34.54)) +
           W((38, 29.46), (38, 25.54)) +
           W((32.54, 42.54), (38, 42.54)) +
           W((27.46, 42.54), (22, 42.54)) + W((22, 42.54), (22, 34.54)) +
           W((22, 29.46), (22, 25.54)) +
           W((16.54, 42.54), (22, 42.54)) +
           W((11.46, 42.54), (6, 42.54)) + W((6, 42.54), (6, 60)) +
           W((6, 60), (80, 60)) + W((80, 60), (80, 54))),
    texts=[(30, 50, "three RC sections: 60° each, 180° total",
            "center")],
    xlim=(0, 100), ylim=(16, 62)))


def lc_panel(figure, file, title, tank_comps, tank_wires, texts):
    """Common-base transistor + tank at collector, feedback to emitter.
    Q1 centre (28.095,30); collector (30,33.81), emitter (30,26.19),
    base (24.285,30). Tank node (44,44), rail +5 V at y=58."""
    comps = [
        C("VCC", "#PWR01", "+5 V", 44, 62, ldx=2.2, ldy=1.2),
        C("NPN", "Q1", "2N3904", 28.095, 30, ldx=-4.5, ldy=7.5),
        C("R", "R1", "47 kΩ", 16, 44, ldx=-3.2),
        C("R", "R2", "10 kΩ", 16, 22, ldx=-3.2),
        C("C", "Cb", "100 nF", 20, 20, ldx=-4.5, ldy=-2.6),  # left-below, clear of leads
        C("GND", "#PWR02", "GND", 16, 13, ldx=-8.6, ldy=-1.2),  # clear of Cb lead
        C("GND", "#PWR03", "GND", 20, 11, ldx=2.6, ldy=-1.2),
        C("R", "Re", "470 Ω", 30, 19, ldx=3.2),
        C("GND", "#PWR04", "GND", 30, 10, ldx=2.6, ldy=-1.2),
        C("OUT", "J1", "OUT", 68, 44, ldx=0, ldy=3.4),
    ] + tank_comps
    wires = (W((30, 33.81), (30, 44)) + W((30, 44), (64.19, 44)) +
             W((16, 58), (44, 58)) + W((44, 58), (44, 59.46)) +
             W((16, 58), (16, 46.54)) + W((16, 41.46), (16, 30)) +
             W((16, 30), (24.285, 30)) + W((16, 30), (16, 24.54)) +
             W((16, 19.46), (16, 15.54)) +
             W((20, 30), (20, 22.54)) + W((20, 17.46), (20, 13.54)) +
             W((30, 26.19), (30, 21.54)) + W((30, 16.46), (30, 12.54)))
    return dict(figure=figure, file=file, title=title, comps=comps,
                wires=wires + tank_wires, texts=texts,
                xlim=(4, 78), ylim=(4, 68))


# Colpitts: L 10uH, C1=C2=200pF (series 100pF) -> ~5 MHz.
PANELS.append(lc_panel(
    "lc-gallery", "ch05-osc-colpitts", "Colpitts (capacitive tap)",
    [C("L", "L1", "10 µH", 44, 51, ldx=3.2),
     C("C", "C1", "200 pF", 44, 39, ldx=3.2),
     C("C", "C2", "200 pF", 44, 30, ldx=3.2),
     C("GND", "#PWR05", "GND", 44, 21, ldx=2.6, ldy=-1.2)],
    W((44, 58), (44, 53.54)) + W((44, 48.46), (44, 44)) +
    W((44, 44), (44, 41.54)) + W((44, 36.46), (44, 34.5)) +
    W((44, 34.5), (34, 34.5)) + W((34, 34.5), (34, 24)) +
    W((30, 24), (34, 24)) + W((44, 34.5), (44, 32.54)) +
    W((44, 27.46), (44, 23.54)),
    [(52, 34.5, "tap to emitter", "left")]))

# Hartley: tapped inductor L1+L2, C across the whole tank,
# collector drives the top of the tank through a feed resistor.
PANELS.append(lc_panel(
    "lc-gallery", "ch05-osc-hartley", "Hartley (inductive tap)",
    [C("L", "L1", "5 µH", 44, 39, ldx=3.2),
     C("L", "L2", "5 µH", 44, 28, ldx=3.2),
     C("C", "C1", "100 pF", 54, 36, ldx=3.2),
     C("R", "Rf", "1 kΩ feed", 62, 51, ldx=3.2),
     C("GND", "#PWR05", "GND", 44, 20, ldx=2.6, ldy=-1.2),
     C("GND", "#PWR06", "GND", 54, 26, ldx=2.6, ldy=-1.2)],
    W((44, 44), (44, 41.54)) + W((44, 36.46), (44, 34)) +
    W((44, 34), (34, 34)) + W((34, 34), (34, 24)) +
    W((30, 24), (34, 24)) + W((44, 34), (44, 30.54)) +
    W((44, 25.46), (44, 22.54)) +
    W((54, 44), (54, 38.54)) + W((54, 33.46), (54, 28.54)) +
    W((44, 58), (62, 58)) + W((62, 58), (62, 53.54)) +
    W((62, 48.46), (62, 44)),
    [(46, 32, "tap to emitter", "left")]))

# Clapp: Colpitts with C3 in series with L; frequency set mostly
# by L and C3, tap ratio by C1/C2.
PANELS.append(lc_panel(
    "lc-gallery", "ch05-osc-clapp", "Clapp (series capacitor)",
    [C("L", "L1", "10 µH", 44, 53, ldx=3.2),
     C("C", "C3", "120 pF", 44, 46, ldx=3.2),
     C("C", "C1", "1 nF", 44, 37, ldx=3.2),
     C("C", "C2", "1 nF", 44, 28, ldx=3.2),
     C("GND", "#PWR05", "GND", 44, 19, ldx=2.6, ldy=-1.2)],
    W((44, 58), (44, 55.54)) + W((44, 50.46), (44, 48.54)) +
    W((44, 43.46), (44, 44)) + W((44, 44), (44, 39.54)) +
    W((44, 34.46), (44, 32.5)) + W((44, 32.5), (34, 32.5)) +
    W((34, 32.5), (34, 24)) + W((30, 24), (34, 24)) +
    W((44, 32.5), (44, 30.54)) + W((44, 25.46), (44, 21.54)),
    [(54, 46.5, "C3 sets f", "left")]))

# Armstrong: tank L1/C1 at collector, tickler L2 coupled to L1
# feeding the emitter.
PANELS.append(lc_panel(
    "lc-gallery", "ch05-osc-armstrong", "Armstrong (tickler coil)",
    [C("L", "L1", "10 µH", 44, 51, ldx=3.2),
     C("C", "C1", "100 pF", 54, 51, ldx=3.2),
     C("L", "L2", "tickler", 44, 36, ldx=3.2),
     C("GND", "#PWR05", "GND", 44, 26, ldx=2.6, ldy=-1.2)],
    W((44, 58), (44, 53.54)) + W((44, 48.46), (44, 44)) +
    W((54, 58), (44, 58)) + W((54, 58), (54, 53.54)) +
    W((54, 48.46), (54, 44)) +
    W((44, 38.54), (44, 40)) + W((34, 40), (44, 40)) +
    W((34, 40), (34, 24)) + W((30, 24), (34, 24)) +
    W((44, 33.46), (44, 28.54)),
    [(49, 41, "coupled\ncoils", "left")]))  # below OUT wire, not struck by it

# Pierce crystal oscillator: unbuffered inverter, load caps,
# bias resistor Rf, series resistor Rs limiting drive.
PANELS.append(dict(
    figure="pierce", file="ch05-osc-pierce",
    title="Pierce crystal oscillator",
    comps=[
        C("INV", "U1", "74HCU04", 36, 40, ldx=0, ldy=-6.5),
        C("XTAL", "Y1", "16 MHz", 36, 54, angle=90, ldx=0, ldy=3.6),
        C("R", "Rf", "1 MΩ", 36, 62, angle=90, ldx=0, ldy=3.6),
        C("C", "C1", "27 pF", 24, 30, ldx=-3.2),
        C("C", "C2", "27 pF", 52, 30, ldx=3.2),
        C("GND", "#PWR01", "GND", 24, 21, ldx=2.6, ldy=-1.2),
        C("GND", "#PWR02", "GND", 52, 21, ldx=2.6, ldy=-1.2),
        # Rs body sits left of the x=52 node, right terminal on it;
        # centred on the node, the vertical wire ran through the
        # resistor body and its labels, with a dangling stub right
        C("R", "Rs", "330 Ω", 49.46, 40, angle=90, ldx=-1.5, ldy=3.6),
        C("OUT", "J1", "OUT (buffer me)", 92, 16, ldx=0, ldy=3.4),
    ],
    wires=(W((30.92, 40), (24, 40)) + W((24, 40), (24, 32.54)) +
           W((24, 27.46), (24, 23.54)) +
           W((42.35, 40), (46, 40)) + W((46, 40), (46.92, 40)) +
           W((52, 40), (52, 32.54)) + W((52, 27.46), (52, 23.54)) +
           W((46, 40), (46, 16)) + W((46, 16), (88.19, 16)) +
           W((24, 40), (24, 54)) + W((24, 54), (33.46, 54)) +
           W((38.54, 54), (52, 54)) + W((52, 54), (52, 40)) +
           W((24, 54), (24, 62)) + W((24, 62), (33.46, 62)) +
           W((38.54, 62), (52, 62)) + W((52, 62), (52, 54))),
    texts=[(36, 68, "Rf biases the inverter into its linear region",
            "center"),
           (54, 47, "Rs limits\ncrystal drive", "left")],  # clear of x=52 wire
    xlim=(8, 100), ylim=(14, 72)))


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
