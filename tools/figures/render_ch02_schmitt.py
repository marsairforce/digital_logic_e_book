#!/usr/bin/env python3
"""Render the Chapter 2 Schmitt trigger figure.

Draws the same circuit/layout as build_ch02_schmitt.py (matplotlib,
no KiCad needed). Coordinates reuse the schematic sheet coordinates
(y up). Style follows render_ch02.py / render_ch03.py.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from render_ch01 import line, zigzag_v, zigzag_h, gnd, vcc, led, npn, label, LW
from render_ch03 import dot, save

OUT = str(Path(__file__).resolve().parents[2] / "images")


def port(ax, x, y, name):
    ax.add_patch(Circle((x, y), 1.27, fill=False, lw=LW, zorder=3))
    ax.text(x, y + 3.3, name, fontsize=11, ha="center", fontweight="bold")


def npn_no_b(ax, x, y):
    """NPN without the B pin letter: Q2's base wire drops onto the pin
    from above, right where the helper puts the B, so it would strike
    through the letter. C and E letters are unaffected."""
    from matplotlib.patches import Polygon
    line(ax, [x, x], [y - 2.54, y + 2.54])                    # base bar
    line(ax, [x - 3.81, x], [y, y])                           # base lead
    line(ax, [x, x + 1.905], [y + 1.905, y + 3.81])           # collector
    line(ax, [x, x + 1.905], [y - 1.905, y - 3.81])           # emitter
    ax.add_patch(Polygon([[x + 1.905, y - 3.81], [x + 0.547, y - 3.046],
                          [x + 1.141, y - 2.452]], closed=True,
                         facecolor="black", zorder=4))
    ax.text(x + 3.4, y + 4.3, "C", fontsize=9, ha="center")
    ax.text(x + 3.4, y - 4.9, "E", fontsize=9, ha="center")


def schmitt():
    fig, ax = plt.subplots(figsize=(9.6, 6.7))
    ax.set_aspect("equal"); ax.axis("off")
    # Q1 collector node: VCC -> Rc1 -> Q1 C, then R1 across to Q2 base
    line(ax, [41.905, 41.905], [49.46, 46.54])
    line(ax, [41.905, 41.905], [41.46, 37.81])
    line(ax, [41.905, 49.46], [37.81, 37.81])
    line(ax, [54.54, 58], [37.81, 37.81])
    line(ax, [58, 62.19], [37.81, 37.81])
    line(ax, [62.19, 62.19], [37.81, 34])
    # R2: Q2-base node -> GND
    line(ax, [58, 58], [37.81, 28.54])
    line(ax, [58, 58], [23.46, 16.54])
    # Q2 collector node: VCC -> Rc2 -> Q2 C, then the output bus
    line(ax, [67.905, 67.905], [49.46, 46.54])
    line(ax, [67.905, 67.905], [41.46, 37.81])
    line(ax, [67.905, 76], [41.46, 41.46])
    line(ax, [76, 87.81], [41.46, 41.46])
    # Q3 base resistor taps the output bus
    line(ax, [76, 76], [41.46, 24])
    line(ax, [76, 79.46], [24, 24])
    line(ax, [84.54, 88.54], [24, 24])
    # Q3 collector branch: 470 ohm + LED up to +5 V
    line(ax, [94.255, 94.255], [47.46, 44.81])
    line(ax, [94.255, 94.255], [37.19, 36.54])
    line(ax, [94.255, 94.255], [31.46, 27.81])
    # Q3 emitter -> GND
    line(ax, [94.255, 94.255], [20.19, 16.54])
    # common emitters: both drop to the low bus, Re tails off to GND
    line(ax, [41.905, 41.905], [30.19, 10])
    line(ax, [67.905, 67.905], [30.19, 10])
    line(ax, [41.905, 54.905], [10, 10])
    line(ax, [54.905, 67.905], [10, 10])
    line(ax, [54.905, 54.905], [10, 4.54])
    line(ax, [54.905, 54.905], [-0.54, -1.46])
    # input: IN -> Rin -> Q1 B, with Rpd to GND
    line(ax, [15.27, 17.81], [34, 34])
    line(ax, [17.81, 23.46], [34, 34])
    line(ax, [28.54, 32], [34, 34])
    line(ax, [32, 36.19], [34, 34])
    line(ax, [32, 32], [34, 26.54])
    line(ax, [32, 32], [21.46, 16.54])

    vcc(ax, 41.905, 49.46)
    zigzag_v(ax, 41.905, 46.54, 41.46)
    label(ax, 41.905, 44, "Rc1", "3.3 kΩ", dx=-11.5)
    vcc(ax, 67.905, 49.46)
    zigzag_v(ax, 67.905, 46.54, 41.46)
    label(ax, 67.905, 44, "Rc2", "2.2 kΩ", dx=2.2)
    zigzag_h(ax, 37.81, 49.46, 54.54)
    label(ax, 52, 37.81, "R1", "2.2 kΩ", dx=-1.5, dy=3.4)
    zigzag_v(ax, 58, 28.54, 23.46)
    label(ax, 58, 26, "R2", "4.7 kΩ", dx=-11.5)
    gnd(ax, 58, 16.54)

    npn(ax, 40, 34); label(ax, 44.6, 34, "Q1", "2N3904", dx=0, dy=0.4)
    npn_no_b(ax, 66, 34)
    label(ax, 70.6, 34, "Q2", "2N3904", dx=0, dy=-10)
    zigzag_v(ax, 54.905, 4.54, -0.54)
    label(ax, 54.905, 2, "Re", "1.0 kΩ", dx=-11.5)
    gnd(ax, 54.905, -1.46)
    ax.text(50, 11.6, "Ve", fontsize=10, style="italic", ha="center")

    port(ax, 14, 34, "IN")
    zigzag_h(ax, 34, 23.46, 28.54)
    label(ax, 26, 34, "Rin", "4.7 kΩ", dx=-1.5, dy=3.4)
    zigzag_v(ax, 32, 26.54, 21.46)
    label(ax, 32, 24, "Rpd", "100 kΩ", dx=2.2)
    gnd(ax, 32, 16.54)

    port(ax, 84, 41.46, "Y")

    npn(ax, 92.35, 24); label(ax, 96.95, 24, "Q3", "2N3904", dx=0, dy=0.4)
    zigzag_h(ax, 24, 79.46, 84.54)
    label(ax, 82, 24, "Rb3", "10 kΩ", dx=-1.5, dy=3.4)
    zigzag_v(ax, 94.255, 36.54, 31.46)
    label(ax, 94.255, 34, "Rled", "470 Ω", dx=2.2)
    led(ax, 94.255, 41)
    label(ax, 94.255, 41, "D1", "LED (red)", dx=4.9)
    vcc(ax, 94.255, 47.46)
    gnd(ax, 94.255, 16.54)

    dot(ax, 41.905, 37.81); dot(ax, 58, 37.81)
    dot(ax, 67.905, 41.46); dot(ax, 76, 41.46)
    dot(ax, 32, 34); dot(ax, 54.905, 10)

    ax.text(8, -8.2, "Q3 buffers the output — the LED is an indicator, not a load on Q2's collector.",
            fontsize=9.5, style="italic")
    ax.text(8, -11.2, "Y is HIGH when IN is HIGH: thresholds ≈ 2.1 V rising (VT+) and ≈ 1.3 V falling (VT−).",
            fontsize=9.5, style="italic")
    ax.set_title("Emitter-coupled Schmitt trigger (non-inverting)",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(8, 108); ax.set_ylim(-12.5, 57)
    fig.tight_layout()
    save(fig, "ch02-schmitt-trigger")


if __name__ == "__main__":
    schmitt()
