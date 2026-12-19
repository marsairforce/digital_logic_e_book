#!/usr/bin/env python3
"""Render the Chapter 5 7-chip ALU figure: 74HC283 adder with B-invert
XORs, 74HC08/32/86 compute layer, two 74HC153 multiplexers selecting
the result, five LED branches.

Draws the same circuit/layout as build_ch05_alu.py (matplotlib, no
KiCad needed). Coordinates reuse the schematic sheet coordinates
(y up). Pin names + DIP pin numbers are printed inside the IC boxes,
next to the edge they belong to. Wires that cross do so without a
junction dot (KiCad convention: a crossing is not a connection);
junction dots mark true T-junctions, computed from shared endpoints.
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
from build_ch05_alu import (CHIPS, PORTS, PORT_X, LED_X, LED_BRANCHES,
                            POWER, lib_for, build_nets)

PITCH = 5.08


def box_dims(left, right, top, bottom):
    """Half-width / half-height, same formulas as kigen.ic_box_def."""
    n_side = max(len(left), len(right), 1)
    n_tb = max(len(top), len(bottom), 1)
    half_h = max(n_side * PITCH / 2, 2.54)
    half_w = max(n_tb * PITCH / 2, 25.4 / 2)
    return half_w, half_h


def ic_box(ax, cx, cy, left, right, top, bottom, ref, value):
    """IC box with pin stubs and name+pin-number labels inside."""
    hw, hh = box_dims(left, right, top, bottom)
    ax.add_patch(Polygon([[cx - hw, cy + hh], [cx + hw, cy + hh],
                          [cx + hw, cy - hh], [cx - hw, cy - hh]],
                         closed=True, fill=False, lw=LW, zorder=3))
    for i, (num, sig, _) in enumerate(left):
        y = cy + (len(left) - 1) * PITCH / 2 - i * PITCH
        line(ax, [cx - hw - 2.54, cx - hw], [y, y])
        ax.text(cx - hw + 1.0, y, f"{sig} · {num}", fontsize=8.5,
                va="center")
    for i, (num, sig, _) in enumerate(right):
        y = cy + (len(right) - 1) * PITCH / 2 - i * PITCH
        line(ax, [cx + hw, cx + hw + 2.54], [y, y])
        ax.text(cx + hw - 1.0, y, f"{sig} · {num}", fontsize=8.5,
                va="center", ha="right")
    for j, (num, sig, _) in enumerate(top):
        x = cx - (len(top) - 1) * PITCH / 2 + j * PITCH
        line(ax, [x, x], [cy + hh, cy + hh + 2.54])
        ax.text(x, cy + hh - 5.5, f"{sig} · {num}", fontsize=8,
                ha="center", va="center", rotation=90)
    for j, (num, sig, _) in enumerate(bottom):
        x = cx - (len(bottom) - 1) * PITCH / 2 + j * PITCH
        line(ax, [x, x], [cy - hh - 2.54, cy - hh])
        ax.text(x, cy - hh + 5.5, f"{sig} · {num}", fontsize=8,
                ha="center", va="center", rotation=90)
    ax.text(cx, cy + 1.3, ref, fontsize=10, ha="center", va="center",
            fontweight="bold")
    ax.text(cx, cy - 1.3, value, fontsize=8.5, ha="center", va="center")


def port_l(ax, x, y, name):
    """Input port: circle with the label to the left."""
    ax.add_patch(Circle((x, y), 1.27, fill=False, lw=LW, zorder=3))
    ax.text(x - 2.2, y, name, fontsize=11, ha="right", va="center",
            fontweight="bold")


def gnd_sym(ax, x, y_top):
    """Ground symbol without the GND text (used where symbols sit
    5.08 apart and their texts would overlap)."""
    line(ax, [x, x], [y_top, y_top - 2.54])
    y0 = y_top - 2.54
    for i, half in enumerate((1.905, 1.27, 0.635)):
        y = y0 - i * 0.635
        line(ax, [x - half, x + half], [y, y])


def vcc_sym(ax, x, y_pin):
    """+5 V arrow without the text label."""
    line(ax, [x, x], [y_pin, y_pin + 2.0])
    line(ax, [x - 0.9, x, x + 0.9], [y_pin + 1.2, y_pin + 2.0, y_pin + 1.2])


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


def alu():
    fig, ax = plt.subplots(figsize=(14.0, 12.0))
    ax.set_aspect("equal")
    ax.axis("off")

    # pin tips, same computation as build_libs in build_ch05_alu.py
    tips = {}
    for (ref, lib, value, cx, cy, left, right, top, bottom) in CHIPS:
        sym = lib_for(ref)
        tips[ref] = {num: (cx + dx, cy + dy)
                     for num, (dx, dy) in sym.pin_xy.items()}

    # nets: draw every polyline, collect endpoints for junction dots
    from collections import Counter
    ends = Counter()
    nets = build_nets(tips)
    for name, polys in nets.items():
        for poly in polys:
            for p1, p2 in zip(poly, poly[1:]):
                line(ax, [p1[0], p2[0]], [p1[1], p2[1]])
                ends[p1] += 1
                ends[p2] += 1
    # power wires count as segments too
    for (lib, ref, value, x, y, poly) in POWER:
        for p1, p2 in zip(poly, poly[1:]):
            line(ax, [p1[0], p2[0]], [p1[1], p2[1]])
            ends[p1] += 1
            ends[p2] += 1
    # LED branch wires (resistor->LED, LED->GND bus) and the GND bus
    ys = []
    for (net, y, rref, dref) in LED_BRANCHES:
        ys.append(y)
        line(ax, [209.54, 212.19], [y, y])
        line(ax, [219.81, LED_X], [y, y])
        ends[(219.81, y)] += 1
        ends[(LED_X, y)] += 1
    for y1, y2 in zip(ys, ys[1:]):
        line(ax, [LED_X, LED_X], [y1, y2])
        ends[(LED_X, y1)] += 1
        ends[(LED_X, y2)] += 1
    ends[(LED_X, ys[-1])] += 1
    # junction dots: a point that ends three or more segments
    for pt, n in ends.items():
        if n >= 3:
            dot(ax, pt[0], pt[1])

    # input ports
    for (ref, sig, y) in PORTS:
        port_l(ax, PORT_X, y, sig)
        line(ax, [PORT_X + 1.27, PORT_X + 3.81], [y, y])

    # LED branches: resistor + LED + labels
    for (net, y, rref, dref) in LED_BRANCHES:
        zigzag_h(ax, y, 204.46, 209.54)
        led_h(ax, 216.0, y)
        ax.text(207.0, y + 2.5, f"{rref} · 1 kΩ", fontsize=9,
                ha="center", va="center")
        ax.text(216.0, y + 2.5, dref, fontsize=9, ha="center",
                va="center")
        dot(ax, LED_X, y)

    # power symbols, drawn at the wire end (the symbol pin tip)
    for (lib, ref, value, x, y, poly) in POWER:
        px, py = poly[-1]
        bare = ref in ("#PWR11", "#PWR12", "#PWR13", "#PWR14", "#PWR15",
                       "#PWR16", "#PWR17", "#PWR18")
        if lib == "my:VCC":
            if bare:
                vcc_sym(ax, px, py)
            else:
                vcc_lbl(ax, px, py, "+5 V")
        else:
            if bare:
                gnd_sym(ax, px, py)
            else:
                gnd(ax, px, py)

    # IC boxes (drawn last so their outlines sit on top of any wire
    # that passes behind them - none should, but be safe)
    for (ref, lib, value, cx, cy, left, right, top, bottom) in CHIPS:
        ic_box(ax, cx, cy, left, right, top, bottom, ref, value)

    ax.text(4, -24.0,
            "S1 S0 = 00 ADD/SUB (SUB = 1 subtracts), 01 AND, 10 OR, 11 XOR. "
            "Each mux takes one bit from the adder, the AND, the OR and the XOR.",
            fontsize=9.5, style="italic")
    ax.set_title("The 7-chip ALU: adder, logic, and two multiplexers",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlim(-8, 236)
    ax.set_ylim(-28, 188)
    fig.tight_layout()
    save(fig, "ch05-alu-7chip")


if __name__ == "__main__":
    alu()
