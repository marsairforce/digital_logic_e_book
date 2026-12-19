#!/usr/bin/env python3
"""Render the Chapter 8 NE555 astable figure (1 Hz design): R1 =
6.8 kOhm, R2 = 150 kOhm, C1 = 4.7 uF, CONT decoupled with 0.01 uF,
RESET tied to VCC, OUT through 1 kOhm + LED to GND with a CLK OUT
terminal tapped off the OUT net.

Draws the same circuit/layout as build_ch08_555.py (matplotlib,
no KiCad needed). Coordinates reuse the schematic sheet coordinates
(y up). Pin names + DIP pin numbers are printed inside the IC box.
Crossings without a dot are not connections; dots mark true
T-junctions only.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
from render_ch01 import line, zigzag_h, zigzag_v, gnd, LW
from render_ch03 import vcc_lbl, dot, save
from render_ch05_adder import led_h
from build_ch08_555 import (U1X, U1Y, SPINE_X, TIMING_Y, RETURN_Y,
                            C1_X, DISCH_X, C2_X, CLK_X, GND_X)

OUT = str(Path(__file__).resolve().parents[2] / "images")


def vcc_sym(ax, x, y_pin):
    """VCC arrow without a label (for crowded pairs)."""
    line(ax, [x, x], [y_pin, y_pin + 2.0])
    line(ax, [x - 0.9, x, x + 0.9], [y_pin + 1.2, y_pin + 2.0, y_pin + 1.2])


def cap_v(ax, x, y):
    """Vertical capacitor, pins at y+2.54 / y-2.54."""
    line(ax, [x, x], [y + 2.54, y + 0.635])
    line(ax, [x - 1.27, x + 1.27], [y + 0.635, y + 0.635])
    line(ax, [x - 1.27, x + 1.27], [y - 0.635, y - 0.635])
    line(ax, [x, x], [y - 0.635, y - 2.54])


def ic_box(ax, cx, cy, left, right, top, bottom, fs=8):
    """IC box with pin stubs and compact labels inside.

    Side pins get "SIG·num". Top/bottom pins get only their number
    inside; the top pair is explained by the labels beside the
    stubs (see the call site).
    """
    n_side = max(len(left), len(right), 1)
    n_tb = max(len(top), len(bottom), 1)
    half_h = max(n_side * 5.08 / 2, 2.54)
    half_w = max(n_tb * 5.08 / 2, 12.7)
    ax.add_patch(Polygon([[cx - half_w, cy + half_h],
                          [cx + half_w, cy + half_h],
                          [cx + half_w, cy - half_h],
                          [cx - half_w, cy - half_h]],
                         closed=True, fill=False, lw=LW, zorder=3))
    for i, (num, sig) in enumerate(left):
        y = cy + (len(left) - 1) * 5.08 / 2 - i * 5.08
        line(ax, [cx - half_w - 2.54, cx - half_w], [y, y])
        ax.text(cx - half_w + 1.0, y, f"{sig}·{num}", fontsize=fs,
                va="center")
    for i, (num, sig) in enumerate(right):
        y = cy + (len(right) - 1) * 5.08 / 2 - i * 5.08
        line(ax, [cx + half_w, cx + half_w + 2.54], [y, y])
        ax.text(cx + half_w - 1.0, y, f"{sig}·{num}", fontsize=fs,
                va="center", ha="right")
    for j, (num, sig) in enumerate(top):
        x = cx - (len(top) - 1) * 5.08 / 2 + j * 5.08
        line(ax, [x, x], [cy + half_h, cy + half_h + 2.54])
        ax.text(x, cy + half_h - 2.6, num, fontsize=fs,
                ha="center", va="center")
    for j, (num, sig) in enumerate(bottom):
        x = cx - (len(bottom) - 1) * 5.08 / 2 + j * 5.08
        line(ax, [x, x], [cy - half_h - 2.54, cy - half_h])
        ax.text(x, cy - half_h + 2.6, num, fontsize=fs,
                ha="center", va="center")


def astable():
    fig, ax = plt.subplots(figsize=(11.0, 6.8))
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- every wire segment from build_ch08_555.py, in order
    # (power stubs end at the symbol pin, as in render_ch07_bench)
    segs = [
        # timing node: TRIG/THRES tie, C1, R2 return
        ((29.76, 62.54), (29.76, 60.0)), ((29.76, 60.0), (29.76, 57.46)),
        ((SPINE_X, TIMING_Y), (C1_X, TIMING_Y)),
        ((C1_X, TIMING_Y), (29.76, TIMING_Y)),
        ((C1_X, TIMING_Y), (C1_X, 50.54)),
        ((C1_X, 45.46), (C1_X, 41.54)),
        ((SPINE_X, TIMING_Y), (SPINE_X, RETURN_Y)),
        ((SPINE_X, RETURN_Y), (DISCH_X, RETURN_Y)),
        # DISCH node: R1 / R2
        ((DISCH_X, 72.54), (DISCH_X, 73.0)),
        ((DISCH_X, 67.46), (DISCH_X, TIMING_Y)),
        ((60.24, TIMING_Y), (DISCH_X, TIMING_Y)),
        ((DISCH_X, TIMING_Y), (DISCH_X, 52.54)),
        ((DISCH_X, 47.46), (DISCH_X, RETURN_Y)),
        # CONT decoupling
        ((60.24, 54.92), (C2_X, 54.92)),
        ((C2_X, 54.92), (C2_X, 46.54)),
        ((C2_X, 41.46), (C2_X, 37.54)),
        # 555 power stubs
        ((42.46, 70.16), (42.46, 70.62)),
        ((47.54, 70.16), (47.54, 70.62)),
        ((45.0, 49.84), (45.0, 49.38)),
        # OUT: CLK OUT tap, LED branch
        ((60.24, 65.08), (CLK_X, 65.08)),
        ((CLK_X, 65.08), (77.46, 65.08)),
        ((CLK_X, 65.08), (CLK_X, 74.0)),
        ((82.54, 65.08), (86.19, 65.08)),
        ((93.81, 65.08), (GND_X, 65.08)),
        ((GND_X, 65.08), (GND_X, 39.54)),
    ]
    for (x1, y1), (x2, y2) in segs:
        line(ax, [x1, x2], [y1, y2])
    # dots at true T-junctions (not at crossings or corners):
    # the OUT wire crosses the DISCH vertical at (72, 65.08) with
    # no dot -- not a connection.
    for x, y in [(29.76, TIMING_Y), (C1_X, TIMING_Y),
                 (DISCH_X, TIMING_Y), (CLK_X, 65.08)]:
        dot(ax, x, y)

    # ---- passives
    zigzag_v(ax, DISCH_X, 72.54, 67.46)
    ax.text(DISCH_X + 2.5, 70.0, "R1 · 6.8 kΩ", fontsize=9, va="center")
    zigzag_v(ax, DISCH_X, 52.54, 47.46)
    ax.text(DISCH_X + 2.5, 50.0, "R2 · 150 kΩ", fontsize=9, va="center")
    cap_v(ax, C1_X, 48.0)
    ax.text(C1_X + 2.5, 48.0, "C1 · 4.7 µF", fontsize=9, va="center")
    cap_v(ax, C2_X, 44.0)
    ax.text(C2_X - 2.5, 44.0, "C2 · 0.01 µF", fontsize=9, va="center",
            ha="right")
    zigzag_h(ax, 65.08, 77.46, 82.54)
    ax.text(80.0, 61.9, "R3 · 1 kΩ", fontsize=9, ha="center",
            va="center")
    led_h(ax, 90.0, 65.08)
    ax.text(90.0, 68.3, "D1", fontsize=9, ha="center", va="center")

    # ---- power symbols
    vcc_sym(ax, 42.46, 70.62)
    vcc_lbl(ax, 47.54, 70.62, "+5 V")
    gnd(ax, 45.0, 49.38)
    vcc_lbl(ax, DISCH_X, 73.0, "+5 V")
    gnd(ax, C1_X, 41.54)
    gnd(ax, C2_X, 37.54)
    gnd(ax, GND_X, 39.54)

    # ---- CLK OUT terminal
    ax.add_patch(Circle((CLK_X, 74.0), 1.27, fill=False, lw=LW,
                        zorder=3))
    ax.text(CLK_X, 77.3, "CLK OUT", fontsize=11, ha="center",
            fontweight="bold")

    # ---- IC box + title
    ic_box(ax, U1X, U1Y, [("2", "TRIG"), ("6", "THRES")],
           [("3", "OUT"), ("7", "DISCH"), ("5", "CONT")],
           [("4", "RESET"), ("8", "VCC")], [("1", "GND")])
    ax.text(40.5, 72.5, "RESET·4", fontsize=8, ha="right", va="center")
    ax.text(U1X, 41.5, "U1 · NE555", fontsize=11, ha="center",
            va="center", fontweight="bold")

    # ---- annotations
    ax.text(2, 26.0,
            "Design frequency 0.9986 Hz from nominal values "
            "(tHIGH 0.51 s, tLOW 0.49 s); the built circuit's frequency "
            "is set by component tolerances, above all C1.",
            fontsize=9.5, style="italic")
    ax.text(2, 22.5,
            "A crossing without a dot is not a connection: the OUT wire "
            "crosses the R1/R2 chain without joining it.",
            fontsize=9.5, style="italic")
    ax.set_title("NE555 astable — 1 Hz design",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(-2, 108)
    ax.set_ylim(20, 86)
    fig.tight_layout()
    save(fig, "ch08-555-astable")


if __name__ == "__main__":
    astable()
