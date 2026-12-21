#!/usr/bin/env python3
"""Build Chapter 3 cookbook schematics (16 panels: 7 figures x a/b
plus single-panel Recipes 2c and 4c).

One .kicad_sch per panel in the book repo's schematics/ folder, each
validated with kigen's independent validator. The PANELS spec below is
shared with render_ch03_cookbook.py so the rendered figures and the
KiCad sources cannot drift apart: same components, same coordinates,
same wires.

Sheet coordinates: y up. Transistor pin tips relative to centre:
control (-3.81, 0), top (+1.905, +3.81), bottom (+1.905, -3.81).
Resistor/diode/zener/capacitor pins (0, +/-2.54); LED (0, +/-3.81);
load box (0, +/-5.08); IN port pin (+3.81, 0); OUT port pin (-3.81, 0);
VCC pin (0, -2.54); GND pin (0, +2.54). Angle 90 on a resistor lays it
horizontal (pin 1 left). Angle 180 on a diode/zener puts the cathode
on top; on a PMOS it puts the drain on top, source at bottom, gate
right (Recipe 6a reverse-polarity guard).

Rendered figures draw transistors in the circled symbol style of
Chapters 1-2 (render_ch03_cookbook.py, circled=True); the KiCad
sources built here keep the simplified uncircled symbols. Same
circuit, same routing, same pin coordinates either way.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic

OUT = str(Path(__file__).resolve().parents[2] / "schematics")

LIBS = {
    "R": kigen.resistor_def, "LED": kigen.led_def, "NPN": kigen.npn_def,
    "PNP": kigen.pnp_def, "NMOS": kigen.nmos_def, "PMOS": kigen.pmos_def,
    "DMOS": kigen.dmos_def, "DIODE": kigen.diode_def,
    "ZENER": kigen.zener_def, "C": kigen.capacitor_def,
    "LOAD": kigen.load_def, "IN": kigen.in_port_def,
    "OUT": kigen.out_port_def, "VCC": kigen.vcc_def, "GND": kigen.gnd_def,
    "OPAMP": kigen.opamp_def, "L": kigen.inductor_def,
    "XTAL": kigen.crystal_def, "INV": kigen.inverter_def,
    "XFMR": kigen.transformer_def,
    "LM386": lambda: kigen.ic_box_def(
        "my:LM386", "U", "LM386 low-voltage audio power amplifier",
        left=[("1", "GAIN", "passive"), ("2", "-IN", "input"),
              ("3", "+IN", "input"), ("4", "GND", "power_in")],
        right=[("8", "GAIN", "passive"), ("7", "BYPASS", "passive"),
               ("6", "VS", "power_in"), ("5", "OUT", "output")]),
}
LIB_ID = {k: "my:" + k for k in LIBS}


def C(kind, ref, value, x, y, angle=0, ldx=3.2, ldy=0.0):
    return dict(kind=kind, ref=ref, value=value, x=x, y=y, angle=angle,
                ldx=ldx, ldy=ldy)


def W(*pts):
    """Wire segments between consecutive points."""
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]


# ------------------------------------------------------------ panels
# Each panel: figure, file, title, comps, wires, texts, xlim, ylim.
# texts: (x, y, string, ha) free annotations.

PANELS = []

# Recipe 1a — NPN low-side
PANELS.append(dict(
    figure="low-side-drivers", file="ch03-cookbook-1a-low-side-npn",
    title="Recipe 1a — NPN low-side driver",
    comps=[
        C("VCC", "#PWR01", "+5 V", 38, 52, ldx=2.2, ldy=1.2),
        C("LED", "D1", "LED (red)", 38, 44, ldx=5.2),
        C("R", "R1", "150 Ω", 38, 35),
        C("NPN", "Q1", "2N3904", 36.095, 24, ldx=5.6),
        C("GND", "#PWR02", "GND", 38, 14, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN 0/5 V", 8, 24, ldx=0, ldy=3.4),
        C("R", "R2", "2.2 kΩ", 20, 24, angle=90, ldx=0, ldy=3.6),
    ],
    wires=(W((38, 49.46), (38, 47.81)) + W((38, 40.19), (38, 37.54)) +
           W((38, 32.46), (38, 27.81)) + W((38, 20.19), (38, 16.54)) +
           W((11.81, 24), (17.46, 24)) + W((22.54, 24), (32.285, 24))),
    texts=[], xlim=(0, 58), ylim=(6, 58)))

# Recipe 1b — NMOS low-side
PANELS.append(dict(
    figure="low-side-drivers", file="ch03-cookbook-1b-low-side-nmos",
    title="Recipe 1b — NMOS low-side driver",
    comps=[
        C("VCC", "#PWR01", "+5 V", 38, 52, ldx=2.2, ldy=1.2),
        C("LED", "D1", "LED (red)", 38, 44, ldx=5.2),
        C("R", "R1", "150 Ω", 38, 35),
        C("NMOS", "Q1", "BSS138", 36.095, 24, ldx=5.6),
        C("GND", "#PWR02", "GND", 38, 14, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN 0/5 V", 8, 24, ldx=0, ldy=3.4),
        C("R", "R2", "100 Ω", 20, 24, angle=90, ldx=0, ldy=3.6),
        C("R", "R3", "100 kΩ", 28, 14, ldx=-3.2),
        C("GND", "#PWR03", "GND", 28, 6, ldx=2.6, ldy=-1.2),
    ],
    wires=(W((38, 49.46), (38, 47.81)) + W((38, 40.19), (38, 37.54)) +
           W((38, 32.46), (38, 27.81)) + W((38, 20.19), (38, 16.54)) +
           W((11.81, 24), (17.46, 24)) + W((22.54, 24), (32.285, 24)) +
           W((28, 24), (28, 16.54)) + W((28, 11.46), (28, 8.54))),
    texts=[], xlim=(0, 58), ylim=(-2, 58)))

# Recipe 2a — PNP high-side
PANELS.append(dict(
    figure="high-side-drivers", file="ch03-cookbook-2a-high-side-pnp",
    title="Recipe 2a — PNP high-side driver",
    comps=[
        C("VCC", "#PWR01", "+5 V", 38, 52, ldx=2.2, ldy=1.2),
        C("PNP", "Q1", "2N3906", 36.095, 42, ldx=5.6),
        C("R", "R1", "150 Ω", 38, 33),
        C("LED", "D1", "LED (red)", 38, 24, ldx=5.2),
        C("GND", "#PWR02", "GND", 38, 14, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN (active low)", 8, 42, ldx=0, ldy=3.4),
        C("R", "R2", "2.2 kΩ", 20, 42, angle=90, ldx=0, ldy=3.6),
    ],
    wires=(W((38, 49.46), (38, 45.81)) + W((38, 38.19), (38, 35.54)) +
           W((38, 30.46), (38, 27.81)) + W((38, 20.19), (38, 16.54)) +
           W((11.81, 42), (17.46, 42)) + W((22.54, 42), (32.285, 42))),
    texts=[], xlim=(0, 58), ylim=(6, 58)))

# Recipe 2b — PMOS + level shift
PANELS.append(dict(
    figure="high-side-drivers", file="ch03-cookbook-2b-high-side-pmos",
    title="Recipe 2b — PMOS + level shift",
    comps=[
        C("VCC", "#PWR01", "+12 V", 38, 52, ldx=2.2, ldy=1.2),
        C("PMOS", "Q1", "P-ch MOSFET", 36.095, 42, ldx=5.6),
        C("LOAD", "L1", "LOAD", 38, 30, ldx=0, ldy=0),
        C("GND", "#PWR02", "GND", 38, 19, ldx=2.6, ldy=-1.2),
        C("R", "R1", "10 kΩ", 28, 46.92, ldx=-3.2),
        C("NPN", "Q2", "2N3904", 26.095, 30, ldx=2.2, ldy=-6.8),
        C("GND", "#PWR03", "GND", 28, 20, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN 0/5 V", 6, 30, ldx=0, ldy=3.4),
        C("R", "R2", "10 kΩ", 15, 30, angle=90, ldx=0, ldy=3.6),
    ],
    wires=(W((38, 49.46), (38, 45.81)) + W((28, 49.46), (38, 49.46)) +
           W((28, 44.38), (28, 42)) + W((28, 42), (32.285, 42)) +
           W((38, 38.19), (38, 35.08)) + W((38, 24.92), (38, 21.54)) +
           W((28, 42), (28, 33.81)) + W((28, 26.19), (28, 22.54)) +
           W((9.81, 30), (12.46, 30)) + W((17.54, 30), (22.285, 30))),
    texts=[], xlim=(-2, 58), ylim=(12, 58)))

# Recipe 2c — PNP high-side + NPN predriver: logic HIGH turns it on.
# Single-panel figure (three panels would shrink labels at book width).
PANELS.append(dict(
    figure="high-side-logic-high",
    file="ch03-cookbook-2c-high-side-logic-high",
    title="Recipe 2c — logic-high high-side drive",
    comps=[
        C("VCC", "#PWR01", "+5 V", 44, 52, ldx=2.2, ldy=1.2),
        C("PNP", "Q1", "2N3906", 42.095, 44, ldx=5.6),
        C("R", "R1", "150 Ω", 44, 34),
        C("LED", "D1", "LED (red)", 44, 25, ldx=5.2),
        C("GND", "#PWR02", "GND", 44, 16, ldx=2.6, ldy=-1.2),
        C("R", "R2", "10 kΩ", 32, 46.92, ldx=-3.2),
        C("R", "R3", "2.2 kΩ", 32, 38, ldx=3.2),
        C("NPN", "Q2", "2N3904", 30.095, 28, ldx=5.6, ldy=-3.5),
        C("GND", "#PWR03", "GND", 32, 18, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN 0/5 V", 6, 28, ldx=0, ldy=3.4),
        C("R", "R4", "4.7 kΩ", 16, 28, angle=90, ldx=0, ldy=3.6),
        C("R", "R5", "100 kΩ", 23, 18, ldx=-3.2),
        C("GND", "#PWR04", "GND", 23, 10, ldx=2.6, ldy=-1.2),
    ],
    wires=(W((32, 49.46), (44, 49.46)) + W((44, 49.46), (44, 47.81)) +
           W((44, 40.19), (44, 36.54)) + W((44, 31.46), (44, 28.81)) +
           W((44, 21.19), (44, 18.54)) +
           W((32, 44.38), (32, 44)) +
           W((32, 44), (38.285, 44)) + W((32, 44), (32, 40.54)) +
           W((32, 35.46), (32, 31.81)) + W((32, 24.19), (32, 20.54)) +
           W((9.81, 28), (13.46, 28)) + W((18.54, 28), (26.285, 28)) +
           W((23, 28), (23, 20.54)) + W((23, 15.46), (23, 12.54))),
    texts=[(44, 57, "logic HIGH = LED on", "center")],
    xlim=(-2, 62), ylim=(4, 60)))

# Recipe 3a — relay + flyback
PANELS.append(dict(
    figure="inductive-loads", file="ch03-cookbook-3a-relay-driver",
    title="Recipe 3a — relay driver + flyback diode",
    comps=[
        C("VCC", "#PWR01", "+5 V", 38, 52, ldx=2.2, ldy=1.2),
        C("LOAD", "L1", "RELAY COIL", 38, 42, ldx=0, ldy=0),
        C("DIODE", "D1", "1N4007", 50, 42, angle=180, ldx=3.4),
        C("NMOS", "Q1", "BSS138", 36.095, 28, ldx=5.6),
        C("GND", "#PWR02", "GND", 38, 18, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN 0/5 V", 8, 28, ldx=0, ldy=3.4),
        C("R", "R1", "100 Ω", 20, 28, angle=90, ldx=0, ldy=3.6),
        C("R", "R2", "100 kΩ", 28, 18, ldx=-3.2),
        C("GND", "#PWR03", "GND", 28, 10, ldx=2.6, ldy=-1.2),
    ],
    wires=(W((38, 49.46), (38, 47.08)) +
           W((38, 47.08), (50, 47.08), (50, 44.54)) +
           W((50, 39.46), (50, 36.92), (38, 36.92)) +
           W((38, 36.92), (38, 31.81)) + W((38, 24.19), (38, 20.54)) +
           W((11.81, 28), (17.46, 28)) + W((22.54, 28), (32.285, 28)) +
           W((28, 28), (28, 20.54)) + W((28, 15.46), (28, 12.54))),
    texts=[(50, 50.5, "cathode to +rail", "center")],
    xlim=(0, 64), ylim=(2, 58)))

# Recipe 3b — motor + PWM
PANELS.append(dict(
    figure="inductive-loads", file="ch03-cookbook-3b-motor-driver",
    title="Recipe 3b — motor driver + PWM",
    comps=[
        C("VCC", "#PWR01", "+12 V", 38, 52, ldx=2.2, ldy=1.2),
        C("LOAD", "L1", "DC MOTOR", 38, 42, ldx=0, ldy=0),
        C("DIODE", "D1", "1N4007 / Schottky", 50, 42, angle=180, ldx=3.4),
        C("NMOS", "Q1", "IRLZ44N", 36.095, 28, ldx=5.6),
        C("GND", "#PWR02", "GND", 38, 18, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN / PWM", 8, 28, ldx=0, ldy=3.4),
        C("R", "R1", "100 Ω", 20, 28, angle=90, ldx=0, ldy=3.6),
        C("R", "R2", "100 kΩ", 28, 18, ldx=-3.2),
        C("GND", "#PWR03", "GND", 28, 10, ldx=2.6, ldy=-1.2),
    ],
    wires=(W((38, 49.46), (38, 47.08)) +
           W((38, 47.08), (50, 47.08), (50, 44.54)) +
           W((50, 39.46), (50, 36.92), (38, 36.92)) +
           W((38, 36.92), (38, 31.81)) + W((38, 24.19), (38, 20.54)) +
           W((11.81, 28), (17.46, 28)) + W((22.54, 28), (32.285, 28)) +
           W((28, 28), (28, 20.54)) + W((28, 15.46), (28, 12.54))),
    texts=[(50, 50.5, "cathode to +rail", "center")],
    xlim=(0, 70), ylim=(2, 58)))

# Recipe 4a — emitter follower
PANELS.append(dict(
    figure="followers", file="ch03-cookbook-4a-emitter-follower",
    title="Recipe 4a — emitter follower",
    comps=[
        C("VCC", "#PWR01", "+5 V", 38, 52, ldx=2.2, ldy=1.2),
        C("NPN", "Q1", "2N3904", 36.095, 38, ldx=5.6, ldy=3.5),
        C("OUT", "J2", "OUT ≈ IN − 0.7 V", 54, 34.19, ldx=0, ldy=3.4),
        C("R", "R2", "1 kΩ load", 38, 26),
        C("GND", "#PWR02", "GND", 38, 17, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN", 8, 38, ldx=0, ldy=3.4),
        C("R", "R1", "100 Ω", 20, 38, angle=90, ldx=0, ldy=3.6),
    ],
    # OUT jogs below Q1's circled symbol (bottom 33.45) so its
    # junction with the emitter column sits outside the circle
    wires=(W((38, 49.46), (38, 41.81)) +
           W((38, 32.7), (50.19, 32.7), (50.19, 34.19)) +
           W((38, 34.19), (38, 32.7)) + W((38, 32.7), (38, 28.54)) +
           W((38, 23.46), (38, 19.54)) +
           W((11.81, 38), (17.46, 38)) + W((22.54, 38), (32.285, 38))),
    texts=[], xlim=(0, 66), ylim=(9, 58)))

# Recipe 4b — Darlington
PANELS.append(dict(
    figure="followers", file="ch03-cookbook-4b-darlington",
    title="Recipe 4b — Darlington pair",
    comps=[
        C("VCC", "#PWR01", "+5 V", 48, 52, ldx=2.2, ldy=1.2),
        C("NPN", "Q1", "2N3904", 34, 42, ldx=-3.0, ldy=5.5),
        C("NPN", "Q2", "2N3904", 44, 34, ldx=5.6, ldy=3.5),
        C("OUT", "J2", "OUT ≈ IN − 1.4 V", 60, 30.19, ldx=0, ldy=3.4),
        C("R", "R2", "load", 45.905, 22),
        C("GND", "#PWR02", "GND", 45.905, 13, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN", 8, 42, ldx=0, ldy=3.4),
        C("R", "R1", "10 kΩ", 19, 42, angle=90, ldx=0, ldy=3.6),
    ],
    wires=(W((48, 49.46), (35.905, 49.46)) +
           W((35.905, 49.46), (35.905, 45.81)) +
           W((45.905, 49.46), (45.905, 37.81)) +
           W((35.905, 38.19), (35.905, 34), (40.19, 34)) +
           W((45.905, 28.7), (56.19, 28.7), (56.19, 30.19)) +
           W((45.905, 30.19), (45.905, 28.7)) +
           W((45.905, 28.7), (45.905, 24.54)) +
           W((45.905, 19.46), (45.905, 15.54)) +
           W((11.81, 42), (16.46, 42)) + W((21.54, 42), (30.19, 42))),
    texts=[], xlim=(0, 72), ylim=(5, 58)))

# Recipe 4c — Sziklai (complementary feedback) pair as a follower:
# Q1 NPN input, its collector drives Q2 PNP base, Q1 emitter tied to
# Q2 collector = output. Behaves as one big NPN, one junction drop.
# Single-panel figure, same reason as 2c.
PANELS.append(dict(
    figure="sziklai", file="ch03-cookbook-4c-sziklai",
    title="Recipe 4c — Sziklai pair",
    comps=[
        C("VCC", "#PWR01", "+5 V", 45.905, 52, ldx=2.2, ldy=1.2),
        C("PNP", "Q2", "2N3906", 44, 38, ldx=5.6, ldy=3.5),
        C("NPN", "Q1", "2N3904", 34, 30, ldx=0, ldy=-7.8),
        C("OUT", "J2", "OUT ≈ IN − 0.7 V", 62, 34.19, ldx=0, ldy=3.4),
        C("R", "R2", "load", 45.905, 26),
        C("GND", "#PWR02", "GND", 45.905, 17, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN", 8, 30, ldx=0, ldy=3.4),
        C("R", "R1", "10 kΩ", 19, 30, angle=90, ldx=0, ldy=3.6),
    ],
    wires=(W((45.905, 49.46), (45.905, 41.81)) +
           W((35.905, 33.81), (35.905, 38), (40.19, 38)) +
           # OUT bus below Q2's circled symbol (bottom 33.45);
           # Q1's emitter drops below its own circle to join it
           W((41, 32.7), (45.905, 32.7)) +
           W((45.905, 32.7), (58.19, 32.7), (58.19, 34.19)) +
           W((45.905, 34.19), (45.905, 32.7)) +
           W((45.905, 32.7), (45.905, 28.54)) +
           W((45.905, 23.46), (45.905, 19.54)) +
           W((35.905, 26.19), (35.905, 24.7), (41, 24.7),
             (41, 32.7)) +
           W((11.81, 30), (16.46, 30)) + W((21.54, 30), (30.19, 30))),
    texts=[(24, 44, "one junction drop,\ngain of two transistors", "center")],
    xlim=(0, 74), ylim=(9, 58)))

# Recipe 5a — BJT current sink, Zener reference on +12 V rail
PANELS.append(dict(
    figure="current-sources", file="ch03-cookbook-5a-bjt-current-sink",
    title="Recipe 5a — BJT current sink",
    comps=[
        C("VCC", "#PWR01", "+12 V", 38, 54, ldx=2.2, ldy=1.2),
        C("LED", "D2", "LED string", 38, 46, ldx=5.2),
        C("NPN", "Q1", "2N3904", 36.095, 34, ldx=5.6),
        C("R", "R2", "R_E 220 Ω", 38, 24),
        C("GND", "#PWR02", "GND", 38, 15, ldx=2.6, ldy=-1.2),
        C("R", "R1", "10 kΩ", 20, 46, ldx=-3.2),
        C("ZENER", "D1", "5.1 V Zener", 20, 38, angle=180, ldx=-3.4),
        C("GND", "#PWR03", "GND", 20, 29, ldx=2.6, ldy=-1.2),
    ],
    wires=(W((20, 51.46), (38, 51.46)) + W((38, 51.46), (38, 49.81)) +
           W((38, 42.19), (38, 37.81)) + W((38, 30.19), (38, 26.54)) +
           W((38, 21.46), (38, 17.54)) +
           W((20, 51.46), (20, 48.54)) + W((20, 43.46), (20, 40.54)) +
           W((20, 40.54), (24, 40.54), (24, 34), (32.285, 34)) +
           W((20, 35.46), (20, 31.54))),
    texts=[(44, 30, "I ≈ (Vz − 0.7) / R_E", "left")],
    xlim=(4, 66), ylim=(7, 60)))

# Recipe 5b — depletion FET current source
PANELS.append(dict(
    figure="current-sources", file="ch03-cookbook-5b-depletion-source",
    title="Recipe 5b — depletion FET source",
    comps=[
        C("VCC", "#PWR01", "+5 V", 38, 52, ldx=2.2, ldy=1.2),
        C("LED", "D1", "LED string", 38, 44, ldx=5.2),
        C("DMOS", "Q1", "LND150 / DN2530", 36.095, 32, ldx=5.6),
        C("R", "R1", "R_S (trim)", 38, 22),
        C("GND", "#PWR02", "GND", 38, 13, ldx=2.6, ldy=-1.2),
    ],
    wires=(W((38, 49.46), (38, 47.81)) + W((38, 40.19), (38, 35.81)) +
           W((38, 28.19), (38, 24.54)) + W((38, 19.46), (38, 15.54)) +
           W((32.285, 32), (24, 32), (24, 15.54), (38, 15.54))),
    texts=[(20, 36, "gate tied to\nbottom of R_S:\nself-biased", "center")],
    xlim=(8, 64), ylim=(5, 58)))

# Recipe 6a — PMOS reverse-polarity guard (drain to battery)
PANELS.append(dict(
    figure="protection", file="ch03-cookbook-6a-reverse-guard",
    title="Recipe 6a — PMOS reverse-polarity guard",
    comps=[
        C("VCC", "#PWR01", "BAT +", 34.095, 52, ldx=2.2, ldy=1.2),
        C("PMOS", "Q1", "P-ch MOSFET", 36, 38, angle=180, ldx=-6.5),
        C("LOAD", "L1", "LOAD", 34.095, 26, ldx=0, ldy=0),
        C("GND", "#PWR02", "GND (BAT −)", 34.095, 15, ldx=2.6, ldy=-1.2),
        C("GND", "#PWR03", "GND", 48, 20, ldx=2.6, ldy=-1.2),
    ],
    wires=(W((34.095, 49.46), (34.095, 41.81)) +
           W((34.095, 34.19), (34.095, 31.08)) +
           W((34.095, 20.92), (34.095, 17.54)) +
           W((39.81, 38), (48, 38), (48, 22.54))),
    texts=[(34, 57, "drain to battery, source to load", "center"),
           (40, 32.5, "gate\nto GND", "left")],  # clear of the x=48 gate wire
    xlim=(14, 62), ylim=(7, 60)))

# Recipe 6b — load switch + soft start
PANELS.append(dict(
    figure="protection", file="ch03-cookbook-6b-load-switch",
    title="Recipe 6b — load switch + soft start",
    comps=[
        C("VCC", "#PWR01", "+5 V", 38, 52, ldx=2.2, ldy=1.2),
        C("PMOS", "Q1", "P-ch MOSFET", 36.095, 42, ldx=5.6, ldy=3.5),
        C("OUT", "J2", "OUT", 54, 38.19, ldx=0, ldy=3.4),
        C("R", "R3", "load", 38, 30),
        C("GND", "#PWR02", "GND", 38, 21, ldx=2.6, ldy=-1.2),
        C("R", "R1", "10 kΩ", 25.5, 46.92, ldx=-5.2),
        C("C", "C1", "100 nF", 30, 45.73, ldx=-3.8, ldy=-6.6),  # plate clear of Q1 circle
        C("NPN", "Q2", "2N3904", 26.095, 30, ldx=2.2, ldy=-6.8),
        C("GND", "#PWR03", "GND", 28, 20, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "EN", 6, 30, ldx=0, ldy=3.4),
        C("R", "R2", "10 kΩ", 15, 30, angle=90, ldx=0, ldy=3.6),
    ],
    wires=(W((38, 49.46), (38, 45.81)) + W((25.5, 49.46), (38, 49.46)) +
           W((25.5, 44.38), (25.5, 42), (28, 42)) + W((28, 42), (32.285, 42)) +
           W((30, 49.46), (30, 48.27)) + W((30, 43.19), (30, 42)) +
           W((38, 36.7), (50.19, 36.7), (50.19, 38.19)) +
           W((38, 38.19), (38, 36.7)) + W((38, 36.7), (38, 32.54)) +
           W((38, 27.46), (38, 23.54)) +
           W((28, 42), (28, 33.81)) + W((28, 26.19), (28, 22.54)) +
           W((9.81, 30), (12.46, 30)) + W((17.54, 30), (22.285, 30))),
    texts=[], xlim=(-2, 62), ylim=(13, 58)))

# Recipe 7a — open-collector
PANELS.append(dict(
    figure="open-collector", file="ch03-cookbook-7a-open-collector",
    title="Recipe 7a — open-collector output",
    comps=[
        C("VCC", "#PWR01", "+5 V (or +12 V)", 38, 52, ldx=2.2, ldy=1.2),
        C("R", "R2", "4.7 kΩ", 38, 44),
        C("OUT", "J2", "OUT", 54, 38, ldx=0, ldy=3.4),
        C("NPN", "Q1", "2N3904", 36.095, 30, ldx=5.6),
        C("GND", "#PWR02", "GND", 38, 20, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN", 8, 30, ldx=0, ldy=3.4),
        C("R", "R1", "2.2 kΩ", 20, 30, angle=90, ldx=0, ldy=3.6),
    ],
    wires=(W((38, 49.46), (38, 46.54)) + W((38, 41.46), (38, 38)) +
           W((38, 38), (50.19, 38)) + W((38, 38), (38, 33.81)) +
           W((38, 26.19), (38, 22.54)) +
           W((11.81, 30), (17.46, 30)) + W((22.54, 30), (32.285, 30))),
    texts=[], xlim=(0, 66), ylim=(12, 58)))

# Recipe 7b — wired-OR
PANELS.append(dict(
    figure="open-collector", file="ch03-cookbook-7b-wired-or",
    title="Recipe 7b — wired-OR (active low)",
    comps=[
        C("VCC", "#PWR01", "+5 V", 43, 52, ldx=2.2, ldy=1.2),
        C("R", "R3", "4.7 kΩ", 43, 44),
        C("OUT", "J3", "shared OUT", 64, 38, ldx=0, ldy=3.4),
        C("NPN", "Q1", "2N3904", 30, 30, ldx=-1.0, ldy=-6.5),
        C("GND", "#PWR02", "GND", 31.905, 20, ldx=2.6, ldy=-1.2),
        C("IN", "J1", "IN A", 6, 30, ldx=0, ldy=3.4),
        C("R", "R1", "2.2 kΩ", 16, 30, angle=90, ldx=0, ldy=3.6),
        C("NPN", "Q2", "2N3904", 52, 30, ldx=5.2, ldy=-4.5),
        C("GND", "#PWR03", "GND", 53.905, 20, ldx=2.6, ldy=-1.2),
        C("IN", "J2", "IN B", 37.5, 30, ldx=0, ldy=3.4),
        C("R", "R2", "2.2 kΩ", 44.5, 30, angle=90, ldx=0, ldy=3.6),
    ],
    wires=(W((43, 49.46), (43, 46.54)) + W((43, 41.46), (43, 38)) +
           W((31.905, 38), (60.19, 38)) +
           W((31.905, 38), (31.905, 33.81)) +
           W((53.905, 38), (53.905, 33.81)) +
           W((31.905, 26.19), (31.905, 22.54)) +
           W((53.905, 26.19), (53.905, 22.54)) +
           W((9.81, 30), (13.46, 30)) + W((18.54, 30), (26.19, 30)) +
           W((41.31, 30), (41.96, 30)) + W((47.04, 30), (48.19, 30))),
    texts=[(35, 40.3, "any ON = low", "center")],  # clear of R3 lead x=43
    xlim=(-2, 74), ylim=(12, 58)))


def build_panel(panel):
    sch = Schematic()
    for comp in panel["comps"]:
        if LIB_ID[comp["kind"]] not in sch.libs:
            sch.add_lib(LIBS[comp["kind"]]())
    for comp in panel["comps"]:
        sch.place(LIB_ID[comp["kind"]], comp["ref"], comp["value"],
                  comp["x"], comp["y"], angle=comp["angle"],
                  ref_hide=comp["ref"].startswith("#PWR"),
                  label_dx=comp["ldx"], label_dy=comp["ldy"])
    for p1, p2 in panel["wires"]:
        sch.wire(p1, p2)
    for jx, jy in t_junctions(panel["wires"]):
        sch.junction(jx, jy)
    return sch


def t_junctions(wires):
    """Points where a wire endpoint lands in another wire's interior
    (a T junction, which KiCad marks with an explicit junction dot),
    plus endpoints shared by three or more wire ends."""
    pts = []
    ends = [p for seg in wires for p in seg]
    for p in ends:
        if ends.count(p) >= 3 and p not in pts:
            pts.append(p)
    for p in ends:
        for a, b in wires:
            if p in (a, b):
                continue
            (x1, y1), (x2, y2) = a, b
            if x1 == x2 == p[0] and min(y1, y2) < p[1] < max(y1, y2):
                if p not in pts:
                    pts.append(p)
            if y1 == y2 == p[1] and min(x1, x2) < p[0] < max(x1, x2):
                if p not in pts:
                    pts.append(p)
    return pts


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
