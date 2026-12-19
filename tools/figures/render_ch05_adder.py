#!/usr/bin/env python3
"""Render the Chapter 5 4-bit adder figure: one 74HC283 with A0-A3 /
B0-B3 / CIN in from ports and S0-S3 / COUT out to horizontal LED
branches (1 kOhm to a shared GND bus).

Draws the same circuit/layout as build_ch05_adder.py (matplotlib, no
KiCad needed). Coordinates reuse the schematic sheet coordinates
(y up). Pin names + DIP pin numbers are printed inside the IC box,
next to the edge they belong to - the 283's pinout is scrambled, so
the numbers are part of the figure.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
from render_ch01 import line, zigzag_h, gnd, LW
from render_ch03 import vcc_lbl, dot, save
from build_ch05_adder import INPUTS, OUTPUTS, U1X, U1Y, PORT_X, BUS_X

OUT = str(Path(__file__).resolve().parents[2] / "images")
HW, HH = 12.7, 22.86   # IC box half-width / half-height (kigen ic_box_def)


def port_l(ax, x, y, name):
    """Port whose label sits to the left: the inputs here are 5.08
    apart, so the usual above-circle label would strike the circle
    above. Pin tip (and wire start) is at x+3.81, as in port()."""
    ax.add_patch(Circle((x, y), 1.27, fill=False, lw=LW, zorder=3))
    ax.text(x - 2.2, y, name, fontsize=11, ha="right", va="center",
            fontweight="bold")


def ic_box(ax, cx, cy, left, right, ref, value):
    """IC box with pin stubs and name+pin-number labels inside the box."""
    ax.add_patch(Polygon([[cx - HW, cy + HH], [cx + HW, cy + HH],
                          [cx + HW, cy - HH], [cx - HW, cy - HH]],
                         closed=True, fill=False, lw=LW, zorder=3))
    for i, (_, sig, num) in enumerate(left):
        y = cy + (len(left) - 1) * 5.08 / 2 - i * 5.08
        line(ax, [cx - HW - 2.54, cx - HW], [y, y])
        ax.text(cx - HW + 1.0, y, f"{sig} · {num}", fontsize=9,
                va="center")
    for i, (sig, num, _, _) in enumerate(right):
        y = cy + (len(right) - 1) * 5.08 / 2 - i * 5.08
        line(ax, [cx + HW, cx + HW + 2.54], [y, y])
        ax.text(cx + HW - 1.0, y, f"{sig} · {num}", fontsize=9,
                va="center", ha="right")
    # power stubs + labels inside the box
    line(ax, [cx, cx], [cy + HH, cy + HH + 2.54])
    ax.text(cx, cy + HH - 2.6, "VCC · 16", fontsize=9, ha="center",
            va="center")
    line(ax, [cx, cx], [cy - HH - 2.54, cy - HH])
    ax.text(cx, cy - HH + 2.6, "GND · 8", fontsize=9, ha="center",
            va="center")
    ax.text(cx, cy + 2.5, ref, fontsize=11, ha="center", va="center",
            fontweight="bold")
    ax.text(cx, cy - 1.5, value, fontsize=10.5, ha="center", va="center")


def led_h(ax, x, y):
    """Horizontal LED, anode left (pin x-3.81), cathode right (x+3.81)."""
    line(ax, [x - 3.81, x - 1.27], [y, y])
    ax.add_patch(Polygon([[x - 1.27, y + 1.27], [x - 1.27, y - 1.27],
                          [x + 1.27, y]], closed=True, fill=False,
                         lw=LW, zorder=3))
    line(ax, [x + 1.27, x + 1.27], [y - 1.27, y + 1.27])
    line(ax, [x + 1.27, x + 3.81], [y, y])
    for dx, dy in ((1.0, 1.9), (1.8, 1.3)):
        line(ax, [x + dx, x + dx + 0.9], [y + dy, y + dy + 0.9])
        ax.annotate("", xy=(x + dx + 1.15, y + dy + 1.15),
                    xytext=(x + dx + 0.75, y + dy + 0.75),
                    arrowprops=dict(arrowstyle="->", lw=1.1))


def adder():
    fig, ax = plt.subplots(figsize=(11.0, 7.2))
    ax.set_aspect("equal"); ax.axis("off")

    # input ports + wires to U1 (wire starts at the circle edge; the
    # pin stub to x+3.81 is part of the port symbol)
    for i, (_, sig, num) in enumerate(INPUTS):
        y = U1Y + (len(INPUTS) - 1) * 5.08 / 2 - i * 5.08
        port_l(ax, PORT_X, y, sig)
        line(ax, [PORT_X + 1.27, U1X - HW - 2.54], [y, y])
    # output branches: U1 pin -> 1k -> LED -> shared GND bus
    ys = []
    for i, (sig, num, rref, dref) in enumerate(OUTPUTS):
        y = U1Y + (len(OUTPUTS) - 1) * 5.08 / 2 - i * 5.08
        ys.append(y)
        line(ax, [U1X + HW + 2.54, 76.46], [y, y])
        zigzag_h(ax, y, 76.46, 81.54)
        line(ax, [81.54, 84.19], [y, y])
        led_h(ax, 88.0, y)
        line(ax, [91.81, BUS_X], [y, y])
        ax.text(79.0, y + 2.0, f"{rref} · 1 kΩ", fontsize=9,
                ha="center", va="center")
        ax.text(86.3, y + 2.0, dref, fontsize=9, ha="center",
                va="center")
        dot(ax, BUS_X, y)
    # GND bus down to the GND symbol
    for y1, y2 in zip(ys, ys[1:]):
        line(ax, [BUS_X, BUS_X], [y1, y2])
    line(ax, [BUS_X, BUS_X], [ys[-1], 29.84])
    gnd(ax, BUS_X, 29.84)
    # power
    vcc_lbl(ax, U1X, 71.96, "+5 V")
    line(ax, [U1X, U1X], [70.4, 71.96])
    gnd(ax, U1X, 16.54)
    line(ax, [U1X, U1X], [19.6, 16.54])

    ic_box(ax, U1X, U1Y, INPUTS, OUTPUTS, "U1", "74HC283")
    ax.text(8, 5.0,
            "For 8 bits, chain a second 283: the low chip's COUT (pin 9) drives the high chip's CIN (pin 7). "
            "No extra logic is needed.",
            fontsize=9.5, style="italic")
    ax.set_title("The 4-bit adder: one 74HC283, five LEDs",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(6, 108); ax.set_ylim(3, 80)
    fig.tight_layout()
    save(fig, "ch05-adder-4bit")


if __name__ == "__main__":
    adder()
