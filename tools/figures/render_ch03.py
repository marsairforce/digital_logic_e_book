#!/usr/bin/env python3
"""Render Chapter 3 figures: RTL NOR, DTL NAND, TTL NAND, ECL NOR, NMOS NOT.

Draws the same circuits/layout as build_ch03.py (matplotlib, no KiCad
needed). Coordinates reuse the schematic sheet coordinates (y up).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
from render_ch01 import (line, zigzag_v, zigzag_h, gnd, vcc, led, npn,
                          npn_circled, label, LW)
from render_ch02 import mosfet_circled

OUT = str(Path(__file__).resolve().parents[2] / "images")


def diode_v(ax, x, y):
    """Vertical diode, anode top (pin y+2.54), cathode bottom (y-2.54)."""
    line(ax, [x, x], [y + 2.54, y + 1.27])
    ax.add_patch(Polygon([[x - 1.27, y + 1.27], [x + 1.27, y + 1.27],
                          [x, y - 1.27]], closed=True, fill=False,
                         lw=LW, zorder=3))
    line(ax, [x - 1.27, x + 1.27], [y - 1.27, y - 1.27])
    line(ax, [x, x], [y - 1.27, y - 2.54])


def diode_h(ax, x, y):
    """Horizontal diode, anode left (pin x-2.54), cathode right (x+2.54)."""
    line(ax, [x - 2.54, x - 1.27], [y, y])
    ax.add_patch(Polygon([[x - 1.27, y + 1.27], [x - 1.27, y - 1.27],
                          [x + 1.27, y]], closed=True, fill=False,
                         lw=LW, zorder=3))
    line(ax, [x + 1.27, x + 1.27], [y - 1.27, y + 1.27])
    line(ax, [x + 1.27, x + 2.54], [y, y])


def vcc_lbl(ax, x, y_pin, text):
    line(ax, [x, x], [y_pin, y_pin + 2.0])
    line(ax, [x - 0.9, x, x + 0.9], [y_pin + 1.2, y_pin + 2.0, y_pin + 1.2])
    ax.text(x + 2.2, y_pin + 1.4, text, fontsize=10.5, va="center",
            fontweight="bold")


def vcc_lbl_l(ax, x, y_pin, text):
    """Supply symbol with the label on the left (mirror of vee_l)."""
    line(ax, [x, x], [y_pin, y_pin + 2.0])
    line(ax, [x - 0.9, x, x + 0.9], [y_pin + 1.2, y_pin + 2.0, y_pin + 1.2])
    ax.text(x - 2.2, y_pin + 1.4, text, fontsize=10.5, va="center",
            ha="right", fontweight="bold")


def vee(ax, x, y_pin, text):
    """Negative-rail symbol: pin arrives at y_pin from above."""
    line(ax, [x, x], [y_pin, y_pin - 2.0])
    line(ax, [x - 0.9, x, x + 0.9], [y_pin - 1.2, y_pin - 2.0, y_pin - 1.2])
    ax.text(x + 2.2, y_pin - 1.4, text, fontsize=10.5, va="center",
            fontweight="bold")


def vee_l(ax, x, y_pin, text):
    """Negative-rail symbol with the label on the left."""
    line(ax, [x, x], [y_pin, y_pin - 2.0])
    line(ax, [x - 0.9, x, x + 0.9], [y_pin - 1.2, y_pin - 2.0, y_pin - 1.2])
    ax.text(x - 2.2, y_pin - 1.4, text, fontsize=10.5, va="center",
            ha="right", fontweight="bold")


def port(ax, x, y, name):
    ax.add_patch(Circle((x, y), 1.27, fill=False, lw=LW, zorder=3))
    ax.text(x, y + 3.3, name, fontsize=11, ha="center", fontweight="bold")


def port_r(ax, x, y, name):
    """Port whose pin points left (pin tip at x-3.81)."""
    ax.add_patch(Circle((x, y), 1.27, fill=False, lw=LW, zorder=3))
    line(ax, [x - 1.27, x - 3.81], [y, y])
    ax.text(x, y + 3.3, name, fontsize=11, ha="center", fontweight="bold")


def dot(ax, x, y):
    ax.add_patch(Circle((x, y), 0.42, facecolor="black", zorder=5))


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(f"{OUT}/{name}.{ext}",
                    dpi=220 if ext == "png" else None, bbox_inches="tight")
    plt.close(fig)
    print(name, "done")


def rtl_nor():
    fig, ax = plt.subplots(figsize=(7.4, 6.6))
    ax.set_aspect("equal"); ax.axis("off")
    line(ax, [60, 60], [49.46, 46.54])
    line(ax, [51.905, 60], [41.46, 41.46])
    line(ax, [60, 71.905], [41.46, 41.46])
    line(ax, [71.905, 86], [41.46, 41.46])
    line(ax, [51.905, 51.905], [41.46, 37.81])
    line(ax, [71.905, 71.905], [41.46, 37.81])
    line(ax, [51.905, 51.905], [30.19, 12.54])
    line(ax, [71.905, 71.905], [30.19, 12.54])
    line(ax, [25.81, 37.46], [34, 34]); line(ax, [42.54, 46.19], [34, 34])
    line(ax, [25.81, 37.46], [20, 20]); line(ax, [42.54, 64], [20, 20])
    line(ax, [64, 64], [20, 34]); line(ax, [64, 66.19], [34, 34])
    line(ax, [86, 86], [41.46, 36.54])
    line(ax, [86, 86], [31.46, 30.81])
    line(ax, [86, 86], [23.19, 12.54])
    line(ax, [86, 93.81], [41.46, 41.46])

    vcc(ax, 60, 49.46)
    zigzag_v(ax, 60, 46.54, 41.46)
    label(ax, 60, 44, "R1", "4.7 kΩ", dx=-11.5)
    npn_circled(ax, 50, 34); label(ax, 55.8, 34, "Q1", "2N3904", dx=0, dy=0.4)
    npn_circled(ax, 70, 34); label(ax, 75.8, 34, "Q2", "2N3904", dx=0, dy=0.4)
    gnd(ax, 51.905, 12.54)
    gnd(ax, 71.905, 12.54)
    dot(ax, 60, 41.46); dot(ax, 71.905, 41.46); dot(ax, 51.905, 41.46)
    port(ax, 22, 34, "A"); line(ax, [23.27, 25.81], [34, 34])
    zigzag_h(ax, 34, 37.46, 42.54)
    label(ax, 40, 34, "R2", "47 kΩ", dx=-4.5, dy=3.4)
    port(ax, 22, 20, "B"); line(ax, [23.27, 25.81], [20, 20])
    zigzag_h(ax, 20, 37.46, 42.54)
    label(ax, 40, 20, "R3", "47 kΩ", dx=-1.5, dy=3.4)
    zigzag_v(ax, 86, 36.54, 31.46)
    label(ax, 86, 34, "R4", "330 Ω")
    led(ax, 86, 27)
    label(ax, 86, 27, "D1", "LED", dx=4.9)
    gnd(ax, 86, 12.54)
    port(ax, 90, 41.46, "Y")
    ax.set_title("A NOR gate from two transistors — the gate that flew to the Moon (RTL)",
                 fontsize=12, fontweight="bold", pad=12)
    ax.set_xlim(10, 106); ax.set_ylim(-4, 57)
    fig.tight_layout()
    save(fig, "ch03-rtl-nor")


def dtl_nand():
    fig, ax = plt.subplots(figsize=(6.8, 6.6))
    ax.set_aspect("equal"); ax.axis("off")
    line(ax, [40, 40], [49.46, 46.54])
    line(ax, [25.81, 31.46], [44, 44])
    line(ax, [25.81, 31.46], [34, 34])
    line(ax, [36.54, 36.54], [44, 34])
    line(ax, [36.54, 40], [41.46, 41.46])
    line(ax, [40, 40], [41.46, 36.54])
    line(ax, [40, 40], [31.46, 28.54])
    line(ax, [40, 40], [23.46, 20])
    line(ax, [40, 46], [20, 20])
    line(ax, [51.715, 51.715], [36.46, 34.54])
    line(ax, [51.715, 51.715], [29.46, 27])
    line(ax, [51.715, 51.715], [27, 23.81])
    line(ax, [51.715, 51.715], [16.19, 12.54])
    line(ax, [51.715, 65.81], [27, 27])

    vcc(ax, 40, 49.46)
    zigzag_v(ax, 40, 46.54, 41.46)
    label(ax, 40, 44, "R1", "4.7 kΩ", dx=2.2)
    diode_h(ax, 34, 44); label(ax, 34, 44, "D1", "1N4148", dx=-1.5, dy=3.4)
    diode_h(ax, 34, 34); label(ax, 34, 34, "D2", "1N4148", dx=-7.5, dy=3.4)  # value clear of cathode wire
    diode_v(ax, 40, 34); label(ax, 40, 34, "D3", "1N4148", dx=2.2)
    diode_v(ax, 40, 26); label(ax, 40, 26, "D4", "1N4148", dx=2.2)
    npn_circled(ax, 49.81, 20); label(ax, 55.6, 20, "Q1", "2N3904", dx=0, dy=0.4)
    zigzag_v(ax, 51.715, 34.54, 29.46)
    label(ax, 51.715, 32, "R2", "2.2 kΩ", dx=2.2)
    vcc(ax, 51.715, 36.46)
    gnd(ax, 51.715, 12.54)
    dot(ax, 36.54, 41.46); dot(ax, 51.715, 27)
    port(ax, 22, 44, "A"); line(ax, [23.27, 25.81], [44, 44])
    port(ax, 22, 34, "B"); line(ax, [23.27, 25.81], [34, 34])
    port(ax, 62, 27, "Y")
    ax.text(8, -5.5, "D1, D2 — the AND      D3, D4 — level shifters (two diode drops)",
            fontsize=9.5, style="italic")
    ax.set_title("A NAND gate from diodes and one transistor (DTL)",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(8, 76); ax.set_ylim(-7, 57)
    fig.tight_layout()
    save(fig, "ch03-dtl-nand")


def ttl_nand():
    fig, ax = plt.subplots(figsize=(9.8, 6.8))
    ax.set_aspect("equal"); ax.axis("off")
    line(ax, [36.19, 36.19], [55.46, 54.54])
    # Q1a/Q1b common base: drop at x=33.5, clear of both circles
    # (left edge 35.7), then straight in along each base lead;
    # dropping at the base pin x=36.19 vanishes inside the circles
    line(ax, [36.19, 36.19], [49.46, 45])
    line(ax, [36.19, 33.5], [45, 45])
    line(ax, [33.5, 33.5], [45, 26])
    line(ax, [33.5, 36.19], [40, 40]); line(ax, [33.5, 36.19], [26, 26])
    # Q1a collector to the common-collector/Q2-base node: routed
    # around the right of Q1a's circle. Down the pin column it
    # would pass through Q1a's emitter pin (same x) and read as
    # (and, in KiCad, be) a collector-emitter short. The drop at
    # x=47.5 crosses the A wire without a dot: not a connection.
    line(ax, [41.905, 41.905], [43.81, 46.5])
    line(ax, [41.905, 47.5], [46.5, 46.5])
    line(ax, [47.5, 47.5], [46.5, 33])
    line(ax, [41.905, 41.905], [33, 29.81])
    line(ax, [41.905, 60.19], [33, 33])
    # emitter inputs jog below their circles so the junction with
    # the pin column is visible outside the circle
    line(ax, [41.905, 41.905], [36.19, 35])
    line(ax, [41.905, 52.19], [35, 35])
    line(ax, [41.905, 41.905], [22.19, 20.5])
    line(ax, [41.905, 52.19], [20.5, 20.5])
    line(ax, [52.19, 52.19], [20.5, 22.19])
    line(ax, [65.905, 65.905], [49.46, 46.54])
    line(ax, [65.905, 65.905], [41.46, 36.81])
    line(ax, [65.905, 65.905], [29.19, 26])
    line(ax, [65.905, 65.905], [26, 24.54])
    line(ax, [65.905, 65.905], [19.46, 18.54])
    # Q3 base: rise at x=82, clear of its circle (left edge 83.7),
    # then straight in along the base lead
    line(ax, [65.905, 82], [41.46, 41.46])
    line(ax, [82, 82], [41.46, 44]); line(ax, [82, 84.19], [44, 44])
    line(ax, [89.905, 89.905], [57.46, 54.54])
    line(ax, [89.905, 89.905], [49.46, 47.81])
    line(ax, [89.905, 89.905], [40.19, 36.54])
    line(ax, [89.905, 89.905], [31.46, 27])
    line(ax, [89.905, 89.905], [23.81, 27])
    # Q4 base: same, drop at x=82 clear of its circle
    line(ax, [65.905, 82], [26, 26])
    line(ax, [82, 82], [26, 20]); line(ax, [82, 84.19], [20, 20])
    line(ax, [89.905, 89.905], [16.19, 12.54])
    line(ax, [89.905, 103.81], [27, 27])

    vcc(ax, 36.19, 55.46)
    zigzag_v(ax, 36.19, 54.54, 49.46)
    label(ax, 36.19, 52, "R1", "4 kΩ", dx=-11.5)
    npn_circled(ax, 40, 40); label(ax, 50, 41, "Q1a", "2N3904", dx=0, dy=0.4)
    npn_circled(ax, 40, 26); label(ax, 50, 28, "Q1b", "2N3904", dx=0, dy=0.4)
    # Q2 pin labels suppressed: its "B" landed beside the A port
    npn_circled(ax, 64, 33, pin_labels=False); label(ax, 69.8, 33, "Q2", "2N3904", dx=0, dy=0.4)
    zigzag_v(ax, 65.905, 46.54, 41.46)
    label(ax, 65.905, 44, "R2", "1.6 kΩ", dx=2.2)
    vcc(ax, 65.905, 49.46)
    zigzag_v(ax, 65.905, 24.54, 19.46)
    label(ax, 65.905, 22, "R3", "1 kΩ", dx=2.2)
    gnd(ax, 65.905, 18.54)
    npn_circled(ax, 88, 44); label(ax, 93.8, 44, "Q3", "2N3904", dx=0, dy=0.4)
    zigzag_v(ax, 89.905, 54.54, 49.46)
    label(ax, 89.905, 52, "R4", "130 Ω", dx=2.2)
    vcc(ax, 89.905, 57.46)
    diode_v(ax, 89.905, 34); label(ax, 89.905, 34, "D1", "1N4148", dx=2.2)
    npn_circled(ax, 88, 20); label(ax, 93.8, 20, "Q4", "2N3904", dx=0, dy=0.4)
    gnd(ax, 89.905, 12.54)
    dot(ax, 41.905, 33); dot(ax, 47.5, 33)
    dot(ax, 41.905, 35); dot(ax, 41.905, 20.5)
    dot(ax, 65.905, 26); dot(ax, 89.905, 27)
    port_r(ax, 56, 35, "A")
    port_r(ax, 56, 22.19, "B")
    port(ax, 100, 27, "Y")
    ax.text(8, -5.5, "Q1a + Q1b — one multi-emitter input transistor      Q2 — phase splitter      Q3, Q4 + D1 — totem-pole output",
            fontsize=9.5, style="italic")
    ax.set_title("One 7400 NAND gate, drawn with discrete parts (TTL)",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(8, 116); ax.set_ylim(-7, 65)
    fig.tight_layout()
    save(fig, "ch03-ttl-nand")


def ecl_nor():
    # Coordinates mirror build_ch03.ecl_nor(); see the layout notes
    # there. Pin letters are suppressed in this dense figure: the
    # B/C/E tags landed on buses and in empty space, and the symbol
    # shapes (base bar, emitter arrow) already say which pin is which.
    fig, ax = plt.subplots(figsize=(11.0, 6.8))
    ax.set_aspect("equal"); ax.axis("off")
    line(ax, [42, 42], [49.46, 46.54])
    line(ax, [79.905, 79.905], [49.46, 46.54])
    # collector bus above the input pair's circles (top 34.55),
    # meeting each collector stub at its tip; at pin height the
    # bus would vanish into both circles
    line(ax, [27.905, 27.905], [33.81, 35])
    line(ax, [55.905, 55.905], [33.81, 35])
    line(ax, [27.905, 55.905], [35, 35])
    line(ax, [42, 42], [35, 41.46])
    line(ax, [79.905, 79.905], [33.81, 37])
    line(ax, [79.905, 79.905], [37, 41.46])
    # common-emitter bus below the circles (bottom 25.45), each
    # emitter dropping to it, junction dots outside the circles
    for ex in (27.905, 55.905, 79.905):
        line(ax, [ex, ex], [26.19, 24.7])
    line(ax, [27.905, 79.905], [24.7, 24.7])
    line(ax, [70, 70], [24.7, 20.54])
    line(ax, [70, 70], [15.46, 12.54])
    line(ax, [15.81, 22.19], [30, 30])
    line(ax, [15.81, 47], [20, 20])
    line(ax, [47, 47], [20, 30])
    line(ax, [47, 50.19], [30, 30])
    # VBB routes under Q2's circle to its base lead (crossing the
    # emitter bus without a dot); straight in from the right it
    # would touch the circle's right side with the base stub
    # dangling on the left
    line(ax, [72, 74.19], [30, 30])
    line(ax, [72, 72], [30, 20])
    line(ax, [72, 86.19], [20, 20])
    # Q3 base: rise at x=45.5, clear of its circle (left edge
    # 47.7), from the collector bus, then in along the base lead
    line(ax, [45.5, 45.5], [35, 44])
    line(ax, [45.5, 48.19], [44, 44])
    line(ax, [53.905, 53.905], [49.46, 47.81])
    line(ax, [53.905, 53.905], [40.19, 36])
    line(ax, [53.905, 62], [36, 36])
    line(ax, [62, 68], [36, 36])
    line(ax, [62, 62], [36, 30.54])
    line(ax, [62, 62], [25.46, 22.54])
    # Q4 base: rise at x=86, clear of its circle (left edge 87.7)
    line(ax, [79.905, 86], [37, 37])
    line(ax, [86, 86], [37, 44]); line(ax, [86, 88.19], [44, 44])
    line(ax, [93.905, 93.905], [49.46, 47.81])
    line(ax, [93.905, 93.905], [40.19, 36])
    line(ax, [93.905, 98], [36, 36])
    line(ax, [98, 102.19], [36, 36])
    line(ax, [98, 98], [36, 30.54])
    line(ax, [98, 98], [25.46, 22.54])

    vcc_lbl(ax, 42, 49.46, "VCC (0 V)")
    zigzag_v(ax, 42, 46.54, 41.46)
    label(ax, 42, 44, "R1", "220 Ω", dx=-11.5)
    vcc_lbl(ax, 79.905, 49.46, "VCC (0 V)")
    zigzag_v(ax, 79.905, 46.54, 41.46)
    label(ax, 79.905, 44, "R2", "220 Ω", dx=2.2, dy=2.5)
    npn_circled(ax, 26, 30, pin_labels=False)
    label(ax, 31.8, 30, "Q1a", "2N3904", dx=0, dy=0.4)
    npn_circled(ax, 54, 30, pin_labels=False)
    label(ax, 40, 30, "Q1b", "2N3904", dx=0, dy=-7.5)
    npn_circled(ax, 78, 30, pin_labels=False)
    label(ax, 80.4, 30, "Q2", "2N3904", dx=2.2, dy=-3)
    zigzag_v(ax, 70, 20.54, 15.46)
    label(ax, 70, 18, "Rtail", "750 Ω", dx=2.2)
    vee(ax, 70, 12.54, "VEE (−5.2 V)")
    npn_circled(ax, 52, 44, pin_labels=False)
    label(ax, 57.8, 44, "Q3", "2N3904", dx=0, dy=0.4)
    vcc_lbl(ax, 53.905, 49.46, "VCC (0 V)")
    zigzag_v(ax, 62, 30.54, 25.46)
    label(ax, 62, 28, "R3", "50 Ω", dx=2.2, dy=1.0)
    vee_l(ax, 62, 22.54, "VTT (−2 V)")
    npn_circled(ax, 92, 44, pin_labels=False)
    label(ax, 97.8, 44, "Q4", "2N3904", dx=0, dy=0.4)
    vcc_lbl(ax, 93.905, 49.46, "VCC (0 V)")
    zigzag_v(ax, 98, 30.54, 25.46)
    label(ax, 98, 28, "R4", "50 Ω", dx=2.2)
    vee(ax, 98, 22.54, "VTT (−2 V)")
    dot(ax, 42, 35); dot(ax, 79.905, 37)
    dot(ax, 70, 24.7); dot(ax, 62, 36); dot(ax, 98, 36)
    port(ax, 12, 30, "A"); line(ax, [13.27, 15.81], [30, 30])
    port(ax, 12, 20, "B"); line(ax, [13.27, 15.81], [20, 20])
    port_r(ax, 90, 20, "VBB")
    port_r(ax, 71.81, 36, "NOR")
    port_r(ax, 106, 36, "OR")
    ax.text(8, -5.5, "Q1a, Q1b — input pair      Q2 — reference, base at VBB (−1.29 V)      Q3, Q4 — emitter followers",
            fontsize=9.5, style="italic")
    ax.set_title("An ECL OR/NOR gate — current steering, no saturation",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(4, 114); ax.set_ylim(-7, 57)
    fig.tight_layout()
    save(fig, "ch03-ecl-nor")

def nmos_not():
    fig, ax = plt.subplots(figsize=(6.8, 6.4))
    ax.set_aspect("equal"); ax.axis("off")
    line(ax, [51.905, 51.905], [46.46, 43.81])
    line(ax, [51.905, 51.905], [36.19, 32])
    line(ax, [51.905, 51.905], [23.81, 32])
    line(ax, [51.905, 51.905], [16.19, 12.54])
    line(ax, [46.19, 40], [40, 40])
    line(ax, [40, 40], [40, 32])
    line(ax, [40, 51.905], [32, 32])
    line(ax, [25.81, 46.19], [20, 20])
    line(ax, [51.905, 65.81], [32, 32])

    vcc_lbl(ax, 51.905, 46.46, "VDD (+3.3 V)")
    # Circled fuller symbols, as in the Chapter 2 CMOS diagram:
    # Q1's solid channel bar says depletion-mode, Q2's segmented
    # channel says enhancement-mode. Body diode omitted, matching
    # the CMOS figure. The KiCad source keeps the simplified
    # uncircled symbols (no circles in schematics).
    mosfet_circled(ax, 50, 40, depletion=True)
    label(ax, 56.2, 40, "Q1", "BSS126", dx=0, dy=0.4)
    mosfet_circled(ax, 50, 20)
    label(ax, 56.2, 20, "Q2", "NTS4409N", dx=0, dy=0.4)
    gnd(ax, 51.905, 12.54)
    dot(ax, 51.905, 32); dot(ax, 40, 32)
    port(ax, 22, 20, "IN"); line(ax, [23.27, 25.81], [20, 20])
    port(ax, 62, 32, "Y")
    ax.text(8, -5.5, "Q1 — depletion load, gate tied to source      Q2 — enhancement switch",
            fontsize=9.5, style="italic")
    ax.set_title("A depletion-load NMOS inverter",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(8, 78); ax.set_ylim(-7, 55)
    fig.tight_layout()
    save(fig, "ch03-nmos-not")


if __name__ == "__main__":
    rtl_nor()
    dtl_nand()
    ttl_nand()
    ecl_nor()
    nmos_not()
