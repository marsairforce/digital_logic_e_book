#!/usr/bin/env python3
"""Render the Chapter 7 bench figure: NE555 astable (~4096 Hz) ->
74HC14 buffer -> 74HC4040 (Q11 = 1 Hz) -> 74HC390 units/tens
decades -> 8 BCD LEDs, with reset-at-60 (74HC08 AND + 74HC32 OR)
and the debounced manual RESET through a second 74HC14 gate.

Draws the same circuit/layout as build_ch07_bench.py (matplotlib,
no KiCad needed). Coordinates reuse the schematic sheet coordinates
(y up). Pin names + DIP pin numbers are printed inside each IC box.
Crossings without a dot are not connections; dots mark true
T-junctions only.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from render_ch01 import line, zigzag_h, zigzag_v, gnd, LW
from render_ch03 import vcc_lbl, dot, save
from render_ch05_adder import led_h
from build_ch07_bench import (U1X, U1Y, U2X, U2Y, U3X, U3Y, U4X, U4Y,
                              U5X, U5Y, U6X, U6Y, UNITS_LEDS, TENS_LEDS,
                              UNITS_BUS_X, TENS_BUS_X)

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


def switch_v(ax, x, y):
    """Vertical normally-open pushbutton, pins at y+2.54 / y-2.54."""
    line(ax, [x, x], [y + 2.54, y + 1.27])
    line(ax, [x - 1.27, x + 1.27], [y + 1.27, y + 1.27])
    line(ax, [x - 1.27, x + 1.27], [y - 1.27, y - 1.27])
    line(ax, [x, x], [y - 1.27, y - 2.54])
    line(ax, [x - 1.27, x + 1.27], [y + 1.27, y - 1.27])


def led_h_mirror(ax, x, y):
    """Horizontal LED, anode right (pin x+3.81), cathode left."""
    line(ax, [x + 3.81, x + 1.27], [y, y])
    ax.add_patch(Polygon([[x + 1.27, y + 1.27], [x + 1.27, y - 1.27],
                          [x - 1.27, y]], closed=True, fill=False,
                         lw=LW, zorder=3))
    line(ax, [x - 1.27, x - 1.27], [y - 1.27, y + 1.27])
    line(ax, [x - 1.27, x - 3.81], [y, y])
    for dx, dy in ((-1.0, 1.9), (-1.8, 1.3)):
        line(ax, [x + dx, x + dx - 0.9], [y + dy, y + dy + 0.9])
        ax.annotate("", xy=(x + dx - 1.15, y + dy + 1.15),
                    xytext=(x + dx - 0.75, y + dy + 0.75),
                    arrowprops=dict(arrowstyle="->", lw=1.1))


def ic_box(ax, cx, cy, left, right, top, bottom, ref=None, value=None,
           fs=8, top_num=True, bottom_num=True):
    """IC box with pin stubs and compact labels inside.

    Side pins get "SIG·num" (no spaces, so left/right labels on a
    shared row stay clear of each other). Top/bottom pins get only
    their number inside -- full names there would collide across
    the narrow box, so crowded edges are explained by a legend or
    a label beside the stub instead (see the call sites). ref/value
    are drawn inside only when given; small boxes carry their
    "Ux · part" title outside the box instead.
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
        if top_num:
            ax.text(x, cy + half_h - 2.6, num, fontsize=fs,
                    ha="center", va="center")
    for j, (num, sig) in enumerate(bottom):
        x = cx - (len(bottom) - 1) * 5.08 / 2 + j * 5.08
        line(ax, [x, x], [cy - half_h - 2.54, cy - half_h])
        if bottom_num:
            ax.text(x, cy - half_h + 2.6, num, fontsize=fs,
                    ha="center", va="center")
    if ref is not None:
        ax.text(cx, cy + 2.5, ref, fontsize=11, ha="center", va="center",
                fontweight="bold")
    if value is not None:
        ax.text(cx, cy - 2.5, value, fontsize=10, ha="center",
                va="center")


def bench():
    fig, ax = plt.subplots(figsize=(15.5, 10.5))
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- every wire segment from build_ch07_bench.py, in order
    segs = [
        # 555: TRIG/THRES tie + timing node
        ((16.76, 132.54), (16.76, 130.0)), ((16.76, 130.0), (16.76, 127.46)),
        ((6.0, 130.0), (10.0, 130.0)), ((10.0, 130.0), (16.76, 130.0)),
        ((10.0, 130.0), (10.0, 120.54)), ((10.0, 115.46), (10.0, 110.08)),
        # DISCH node: RA / RB / trim / timing node
        ((55.0, 142.54), (55.0, 143.0)), ((55.0, 137.46), (55.0, 130.0)),
        ((47.24, 130.0), (55.0, 130.0)), ((55.0, 130.0), (55.0, 124.54)),
        ((55.0, 119.46), (55.0, 114.54)), ((55.0, 109.46), (55.0, 100.0)),
        ((55.0, 100.0), (6.0, 100.0)), ((6.0, 100.0), (6.0, 130.0)),
        # CONT decoupling
        ((47.24, 124.92), (62.0, 124.92)), ((62.0, 124.92), (62.0, 120.54)),
        ((62.0, 115.46), (62.0, 110.08)),
        # 555 power stubs
        ((29.46, 140.16), (29.46, 140.62)), ((34.54, 140.16), (34.54, 140.62)),
        ((32.0, 119.84), (32.0, 119.38)),
        # 555 OUT -> HC14 gate 1
        ((47.24, 135.08), (56.0, 135.08)), ((56.0, 135.08), (56.0, 132.54)),
        ((56.0, 132.54), (64.76, 132.54)),
        # HC14 power stubs
        ((80.0, 137.62), (80.0, 138.08)), ((80.0, 122.38), (80.0, 121.92)),
        # HC14 1Y -> 4040 CP
        ((95.24, 132.54), (102.0, 132.54)), ((102.0, 132.54), (102.0, 130.0)),
        ((102.0, 130.0), (109.76, 130.0)),
        # 4040 power stubs
        ((125.0, 135.08), (125.0, 135.54)), ((125.0, 124.92), (125.0, 124.46)),
        # 4040 Q11 -> 390 CP0u
        ((140.24, 130.0), (148.0, 130.0)), ((148.0, 130.0), (148.0, 92.0)),
        ((148.0, 92.0), (109.76, 92.0)), ((109.76, 92.0), (109.76, 82.16)),
        # 390 power stubs
        ((125.0, 87.24), (125.0, 87.70)), ((125.0, 56.76), (125.0, 56.30)),
        # 390 jumpers + cascade
        ((102.0, 77.08), (102.0, 50.0)), ((102.0, 50.0), (119.92, 50.0)),
        ((119.92, 50.0), (119.92, 56.76)),
        ((150.0, 66.92), (150.0, 50.0)), ((150.0, 50.0), (130.08, 50.0)),
        ((130.08, 50.0), (130.08, 56.76)),
        ((109.76, 61.84), (109.76, 44.0)), ((109.76, 44.0), (140.24, 44.0)),
        ((140.24, 44.0), (140.24, 61.84)),
        # MR bus
        ((114.84, 56.76), (114.84, 48.0)), ((135.16, 56.76), (135.16, 48.0)),
        ((114.84, 48.0), (135.16, 48.0)), ((135.16, 48.0), (208.0, 48.0)),
        ((208.0, 48.0), (208.0, 25.0)), ((208.0, 25.0), (200.24, 25.0)),
        # HC08 power stubs + AND -> OR
        ((185.0, 52.62), (185.0, 53.08)), ((185.0, 37.38), (185.0, 36.92)),
        ((200.24, 45.0), (212.0, 45.0)), ((212.0, 45.0), (212.0, 27.54)),
        ((212.0, 27.54), (169.76, 27.54)),
        # HC32 power stubs
        ((185.0, 32.62), (185.0, 33.08)), ((185.0, 17.38), (185.0, 16.92)),
        # debounce: pull-up, switch, series, cap, gate in/out
        ((45.0, 110.54), (45.0, 111.0)), ((45.0, 105.46), (45.0, 100.0)),
        ((45.0, 100.0), (45.0, 94.54)), ((45.0, 100.0), (52.46, 100.0)),
        ((45.0, 89.46), (45.0, 86.08)),
        ((57.54, 100.0), (59.0, 100.0)), ((59.0, 100.0), (62.0, 100.0)),
        ((59.0, 100.0), (59.0, 96.54)), ((59.0, 91.46), (59.0, 88.08)),
        ((62.0, 100.0), (62.0, 127.46)), ((62.0, 127.46), (64.76, 127.46)),
        ((95.24, 127.46), (100.0, 127.46)), ((100.0, 127.46), (100.0, 22.46)),
        ((100.0, 22.46), (169.76, 22.46)),
        # AND input taps
        ((148.0, 77.08), (148.0, 47.54)), ((148.0, 47.54), (169.76, 47.54)),
        ((152.0, 72.0), (152.0, 42.46)), ((152.0, 42.46), (169.76, 42.46)),
        # LED bus stubs to GND symbols
        ((78.0, 61.84), (78.0, 56.84)), ((174.0, 66.92), (174.0, 64.38)),
    ]
    for (x1, y1), (x2, y2) in segs:
        line(ax, [x1, x2], [y1, y2])
    # units LED branches
    for sig, num, rref, dref, y in UNITS_LEDS:
        if y == 77.08:
            line(ax, [109.76, 102.0], [y, y])
            line(ax, [102.0, 97.54], [y, y])
        else:
            line(ax, [109.76, 97.54], [y, y])
        zigzag_h(ax, y, 97.54, 92.46)
        line(ax, [92.46, 89.81], [y, y])
        led_h_mirror(ax, 86.0, y)
        line(ax, [82.19, UNITS_BUS_X], [y, y])
        ax.text(95.0, y + 2.2, f"{rref} · 1 kΩ", fontsize=9,
                ha="center", va="center")
        ax.text(86.0, y + 2.2, dref, fontsize=9, ha="center", va="center")
        dot(ax, UNITS_BUS_X, y)
    for y1, y2 in zip([r[4] for r in UNITS_LEDS],
                      [r[4] for r in UNITS_LEDS][1:]):
        line(ax, [UNITS_BUS_X, UNITS_BUS_X], [y1, y2])
    # tens LED branches
    for sig, num, rref, dref, y in TENS_LEDS:
        tap = {77.08: 148.0, 72.0: 152.0, 66.92: 150.0}.get(y)
        if tap is not None:
            line(ax, [140.24, tap], [y, y])
            line(ax, [tap, 154.46], [y, y])
        else:
            line(ax, [140.24, 154.46], [y, y])
        zigzag_h(ax, y, 154.46, 159.54)
        line(ax, [159.54, 162.19], [y, y])
        led_h(ax, 166.0, y)
        line(ax, [169.81, TENS_BUS_X], [y, y])
        ax.text(157.0, y + 2.2, f"{rref} · 1 kΩ", fontsize=9,
                ha="center", va="center")
        ax.text(166.0, y + 2.2, dref, fontsize=9, ha="center", va="center")
        dot(ax, TENS_BUS_X, y)
    for y1, y2 in zip([r[4] for r in TENS_LEDS],
                      [r[4] for r in TENS_LEDS][1:]):
        line(ax, [TENS_BUS_X, TENS_BUS_X], [y1, y2])
    # dots at true T-junctions (not at crossings or corners)
    for x, y in [(16.76, 130.0), (10.0, 130.0), (55.0, 130.0),
                 (45.0, 100.0), (59.0, 100.0),
                 (102.0, 77.08), (150.0, 66.92), (148.0, 77.08),
                 (152.0, 72.0), (114.84, 48.0), (135.16, 48.0)]:
        dot(ax, x, y)

    # ---- passives
    zigzag_v(ax, 55.0, 142.54, 137.46)
    ax.text(52.5, 144.5, "R11 · 1 kΩ (RA)", fontsize=9, va="center",
            ha="right")
    zigzag_v(ax, 55.0, 124.54, 119.46)
    ax.text(57.5, 122.0, "R12 · 15 kΩ (RB)", fontsize=9, va="center")
    zigzag_v(ax, 55.0, 114.54, 109.46)
    line(ax, [53.2, 56.8], [113.5, 110.5])
    ax.annotate("", xy=(56.8, 110.5), xytext=(53.2, 113.5),
                arrowprops=dict(arrowstyle="->", lw=1.1))
    ax.text(58.0, 104.0, "R13 · 10 kΩ trim", fontsize=9, va="center")
    cap_v(ax, 10.0, 118.0)
    ax.text(12.5, 118.0, "C1 · 10 nF", fontsize=9, va="center")
    cap_v(ax, 62.0, 118.0)
    ax.text(64.5, 118.0, "C2 · 10 nF", fontsize=9, va="center")
    zigzag_v(ax, 45.0, 110.54, 105.46)
    ax.text(47.5, 108.0, "R9 · 10 kΩ", fontsize=9, va="center")
    switch_v(ax, 45.0, 92.0)
    ax.text(42.5, 92.0, "S1 · RESET", fontsize=9, va="center",
            ha="right")
    zigzag_h(ax, 100.0, 52.46, 57.54)
    ax.text(46.0, 102.2, "R10 · 10 kΩ", fontsize=9, ha="center",
            va="center")
    cap_v(ax, 59.0, 94.0)
    ax.text(61.5, 94.0, "C3 · 100 nF", fontsize=9, va="center")

    # ---- power symbols
    vcc_sym(ax, 29.46, 140.62)
    vcc_lbl(ax, 34.54, 140.62, "+5 V")
    gnd(ax, 32.0, 119.38)
    vcc_lbl(ax, 55.0, 143.0, "+5 V")
    vcc_lbl(ax, 45.0, 111.0, "+5 V")
    gnd(ax, 10.0, 110.08)
    gnd(ax, 62.0, 110.08)
    gnd(ax, 45.0, 86.08)
    gnd(ax, 59.0, 88.08)
    vcc_lbl(ax, 80.0, 138.08, "+5 V")
    gnd(ax, 80.0, 121.92)
    vcc_lbl(ax, 125.0, 135.54, "+5 V")
    gnd(ax, 125.0, 124.46)
    vcc_lbl(ax, 125.0, 87.70, "+5 V")
    gnd(ax, 125.0, 56.30)
    gnd(ax, 78.0, 56.84)
    gnd(ax, 174.0, 64.38)
    vcc_lbl(ax, 185.0, 53.08, "+5 V")
    gnd(ax, 185.0, 36.92)
    vcc_lbl(ax, 185.0, 33.08, "+5 V")
    gnd(ax, 185.0, 16.92)

    # ---- IC boxes (+ titles placed where they stay clear of wires;
    # U4 is big enough for its title inside, the others are not)
    ic_box(ax, U1X, U1Y, [("2", "TRIG"), ("6", "THRES")],
           [("3", "OUT"), ("7", "DISCH"), ("5", "CONT")],
           [("4", "RESET"), ("8", "VCC")], [("1", "GND")],
           top_num=False)
    ax.text(28.0, 139.5, "RESET·4", fontsize=8, ha="right", va="center")
    ax.text(U1X, 114.0, "U1 · NE555", fontsize=11, ha="center",
            va="center", fontweight="bold")
    ic_box(ax, U2X, U2Y, [("1", "1A"), ("3", "2A")],
           [("2", "1Y"), ("4", "2Y")], [("14", "VCC")], [("7", "GND")])
    ax.text(67.3, 141.2, "U2 · 74HC14", fontsize=11, va="center",
            fontweight="bold")
    ic_box(ax, U3X, U3Y, [("10", "CP")], [("1", "Q11")],
           [("16", "VCC")], [("11", "MR")], bottom_num=False)
    ax.text(122.4, 123.8, "MR·11", fontsize=8, ha="right", va="center")
    ax.text(112.3, 141.0, "U3 · 74HC4040", fontsize=11, va="center",
            fontweight="bold")
    ic_box(ax, U4X, U4Y, [("1", "CP0u"), ("3", "Q0u"), ("5", "Q1u"),
                          ("6", "Q2u"), ("7", "Q3u")],
           [("9", "Q3t"), ("10", "Q2t"), ("11", "Q1t"), ("13", "Q0t"),
            ("15", "CP0t")], [("16", "VCC")],
           [("2", "MRu"), ("4", "CP1u"), ("8", "GND"), ("12", "CP1t"),
            ("14", "MRt")], "U4", "74HC390", bottom_num=False)
    ic_box(ax, U5X, U5Y, [("1", "1A"), ("2", "1B")], [("3", "1Y")],
           [("14", "VCC")], [("7", "GND")])
    ax.text(172.3, 57.5, "U5 · 74HC08", fontsize=11, va="center",
            fontweight="bold")
    ic_box(ax, U6X, U6Y, [("1", "1A"), ("2", "1B")], [("3", "1Y")],
           [("14", "VCC")], [("7", "GND")])
    ax.text(U6X, 11.5, "U6 · 74HC32", fontsize=11, ha="center",
            va="center", fontweight="bold")

    # ---- annotations
    ax.text(86.0, 82.5, "UNITS", fontsize=11, ha="center",
            fontweight="bold")
    ax.text(166.0, 87.5, "TENS", fontsize=11, ha="center",
            fontweight="bold")
    ax.text(150.5, 110.0, "1 Hz", fontsize=10, va="center",
            fontweight="bold")
    ax.text(46.0, 128.0, "≈4096 Hz", fontsize=10, va="center")
    ax.text(125.0, 40.0,
            "U4 bottom, left→right: MRu·2, CP1u·4, GND·8, CP1t·12, MRt·14",
            fontsize=9.5, ha="center", style="italic")
    ax.text(125.0, 33.5, "units Q3 → tens CP0 (one falling edge per 10 s)",
            fontsize=9.5, ha="center", style="italic")
    ax.text(8, 8.0,
            "Trim R13 until Q11 blinks once per second: 4096 Hz ÷ 4096 = 1 Hz. "
            "The count runs 00–59: tens Q1·Q2 (tens = 6) and manual RESET both "
            "clear both 390 halves through the OR gate.",
            fontsize=9.5, style="italic")
    ax.text(8, 3.5,
            "Only the gates used are drawn. Tie every unused 74HC14 / 74HC08 / "
            "74HC32 input to GND; the unused 74HC4040 outputs (Q0–Q10) are left "
            "unconnected. The 7-segment stage comes in a later chapter.",
            fontsize=9.5, style="italic")
    ax.set_title("The seconds counter: 555 → ÷4096 → 390 → BCD LEDs",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(-4, 230)
    ax.set_ylim(-1, 156)
    fig.tight_layout()
    save(fig, "ch07-seconds-counter")


if __name__ == "__main__":
    bench()
