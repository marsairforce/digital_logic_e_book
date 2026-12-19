#!/usr/bin/env python3
"""Render Chapter 2 figures: discrete RTL NAND and CMOS NAND."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
from render_ch01 import (line, zigzag_v, zigzag_h, gnd, vcc, led, npn,
                        npn_circled, label, LW)

OUT = str(Path(__file__).resolve().parents[2] / "images")


def mosfet_circled(ax, x, y, pmos=False, depletion=False):
    """Circled, segmented-channel MOSFET in the fuller Chapter 1
    symbol style (body diode omitted: these are integrated devices
    inside the 74HC00, drawn as a teaching diagram). Same external
    pin coordinates as the simplified symbols -- gate pin at
    (x - 3.81, y), drain/source column at x + 1.905 -- so the
    surrounding wiring is unchanged. NMOS: drain up, source down,
    body arrow IN toward the channel. PMOS: source up, drain down,
    body arrow OUT away from it. depletion=True draws a solid
    channel bar (channel exists at zero gate voltage) instead of
    the segmented enhancement-mode channel."""
    px = x + 1.905          # drain/source column
    gx = x - 1.0            # gate plate
    cx = x + 0.45           # segmented channel
    ax.add_patch(Circle((x + 0.25, y), 4.55, facecolor="white",
                        edgecolor="black", lw=LW, zorder=2))
    # gate plate and lead (lead reaches past the circle to the wire)
    ax.plot([gx, gx], [y - 2.5, y + 2.5], color="black",
            lw=LW + 0.7, solid_capstyle="round", zorder=3)
    line(ax, [x - 4.7, gx], [y, y])
    # segmented channel: breaks say enhancement-mode; a solid bar
    # says depletion-mode (channel already there at Vgs = 0)
    segments = [(-2.55, 2.55)] if depletion else \
        [(1.25, 2.55), (-0.65, 0.65), (-2.55, -1.25)]
    for y0, y1 in segments:
        ax.plot([cx, cx], [y + y0, y + y1], color="black",
                lw=LW + 0.7, solid_capstyle="round", zorder=3)
    # channel stubs to the drain/source column
    line(ax, [cx, px], [y + 1.9, y + 1.9])
    line(ax, [cx, px], [y - 1.9, y - 1.9])
    # drain/source terminals: vertical, reaching out of the circle.
    # The source side runs to the body line at y; the drain side
    # stops at its stub, leaving the gap that keeps D and S apart.
    if pmos:                # source up, drain down
        line(ax, [px, px], [y, y + 5.0])
        line(ax, [px, px], [y - 5.0, y - 1.9])
        top, bottom = "S", "D"
    else:                   # drain up, source down
        line(ax, [px, px], [y + 1.9, y + 5.0])
        line(ax, [px, px], [y - 5.0, y])
        top, bottom = "D", "S"
    # body connection along the middle, arrow on it
    line(ax, [cx, px], [y, y])
    if pmos:                # arrow OUT, away from the channel
        tip, base = px - 0.1, cx + 0.55
    else:                   # arrow IN, toward the channel
        tip, base = cx + 0.3, px - 0.35
    ax.add_patch(Polygon([[tip, y], [base, y + 0.55], [base, y - 0.55]],
                         closed=True, facecolor="black", zorder=4))
    ax.text(x - 5.4, y + 1.7, "G", fontsize=9, ha="center")
    ax.text(px + 1.6, y + 4.5, top, fontsize=9, ha="center")
    ax.text(px + 1.6, y - 5.1, bottom, fontsize=9, ha="center")


def port(ax, x, y, name):
    ax.add_patch(Circle((x, y), 1.27, fill=False, lw=LW, zorder=3))
    ax.text(x, y + 3.3, name, fontsize=11, ha="center", fontweight="bold")


def rtl():
    fig, ax = plt.subplots(figsize=(7.2, 6.6))
    ax.set_aspect("equal"); ax.axis("off")
    # stack wires
    line(ax, [61.905, 61.905], [49.46, 46.54])
    line(ax, [61.905, 80], [41.46, 41.46])
    line(ax, [61.905, 61.905], [41.46, 37.81])
    line(ax, [61.905, 61.905], [30.19, 23.81])
    line(ax, [61.905, 61.905], [16.19, 12.54])
    # inputs
    line(ax, [25.81, 37.46], [34, 34]); line(ax, [42.54, 56.19], [34, 34])
    line(ax, [25.81, 37.46], [20, 20]); line(ax, [42.54, 56.19], [20, 20])
    # LED branch
    line(ax, [80, 80], [41.46, 36.54])
    line(ax, [80, 80], [31.46, 30.81])
    line(ax, [80, 80], [23.19, 12.54])

    vcc(ax, 61.905, 49.46)
    zigzag_v(ax, 61.905, 46.54, 41.46)
    label(ax, 61.905, 44, "R1", "4.7 kΩ", dx=-11.5)
    npn_circled(ax, 60, 34); label(ax, 65.8, 34, "Q1", "2N3904", dx=0, dy=0.4)
    npn_circled(ax, 60, 20); label(ax, 65.8, 20, "Q2", "2N3904", dx=0, dy=0.4)
    gnd(ax, 61.905, 12.54)
    ax.add_patch(Circle((61.905, 41.46), 0.42, facecolor="black", zorder=5))
    ax.text(66.5, 43.9, "Y (output)", fontsize=10, va="center", fontweight="bold")

    port(ax, 22, 34, "A"); line(ax, [23.27, 25.81], [34, 34])
    zigzag_h(ax, 34, 37.46, 42.54)
    label(ax, 40, 34, "R2", "47 kΩ", dx=-1.5, dy=3.4)
    port(ax, 22, 20, "B"); line(ax, [23.27, 25.81], [20, 20])
    zigzag_h(ax, 20, 37.46, 42.54)
    label(ax, 40, 20, "R3", "47 kΩ", dx=-1.5, dy=3.4)

    zigzag_v(ax, 80, 36.54, 31.46)
    label(ax, 80, 34, "R4", "330 Ω")
    led(ax, 80, 27)
    label(ax, 80, 27, "D1", "LED", dx=4.9)
    gnd(ax, 80, 12.54)
    ax.set_title("A NAND gate from two transistors (RTL style)",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(10, 97); ax.set_ylim(-4, 57)
    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(f"{OUT}/ch02-rtl-nand.{ext}",
                    dpi=220 if ext == "png" else None, bbox_inches="tight")
    plt.close(fig); print("rtl done")


def cmos():
    fig, ax = plt.subplots(figsize=(7.4, 6.4))
    ax.set_aspect("equal"); ax.axis("off")
    line(ax, [30, 30], [50.46, 48]); line(ax, [30, 70], [48, 48])
    ax.text(31.5, 49.6, "VDD (+5 V)", fontsize=10.5, fontweight="bold")
    for x in (45.905, 65.905):
        line(ax, [x, x], [43.81, 48]); line(ax, [x, x], [36.19, 32])
    line(ax, [40, 72.19], [32, 32])
    line(ax, [55.905, 55.905], [27.81, 32])
    line(ax, [55.905, 55.905], [20.19, 13.81])
    line(ax, [55.905, 55.905], [6.19, 2.54])
    # A wiring
    line(ax, [23.81, 40.19], [40, 40])
    line(ax, [36, 36], [40, 24]); line(ax, [36, 50.19], [24, 24])
    # B wiring: to Q4 gate below, and over the top to Q2 gate so
    # the wire does not run through Q1's circle (crossings without
    # a dot are not connections). The drop to Q2's gate is at
    # x=57.5, clear of Q2's circle (left edge 59.7), then straight
    # in along the gate lead; dropping at the gate pin x=60.19
    # would vanish inside the circle and leave the gate stub
    # dangling.
    line(ax, [23.81, 38], [26, 26]); line(ax, [38, 38], [26, 46.3])
    line(ax, [38, 57.5], [46.3, 46.3]); line(ax, [57.5, 57.5], [46.3, 40])
    line(ax, [57.5, 60.19], [40, 40])
    line(ax, [30, 30], [26, 10]); line(ax, [30, 50.19], [10, 10])
    for jx, jy in [(36, 40), (30, 26)]:     # A and B split points
        ax.add_patch(Circle((jx, jy), 0.42, facecolor="black", zorder=5))

    mosfet_circled(ax, 44, 40, pmos=True)
    ax.text(50.2, 40, "Q1", fontsize=10.5, fontweight="bold", va="center")
    mosfet_circled(ax, 64, 40, pmos=True)
    ax.text(70.2, 40, "Q2", fontsize=10.5, fontweight="bold", va="center")
    mosfet_circled(ax, 54, 24); label(ax, 60.4, 24, "Q3", "NMOS", dx=0, dy=0.4)
    mosfet_circled(ax, 54, 10); label(ax, 60.4, 10, "Q4", "NMOS", dx=0, dy=0.4)
    gnd(ax, 55.905, 2.54)
    port(ax, 20, 40, "A"); line(ax, [21.27, 23.81], [40, 40])
    port(ax, 20, 26, "B"); line(ax, [21.27, 23.81], [26, 26])
    line(ax, [72.19, 79.81], [32, 32])
    ax.add_patch(Circle((76, 32), 1.27, fill=False, lw=LW, zorder=3))
    ax.text(76, 35.3, "Y", fontsize=11, ha="center", fontweight="bold")
    ax.text(8, -5.8, "Q1, Q2 — PMOS, in parallel (top)      Q3, Q4 — NMOS, in series (bottom)", fontsize=9.5, style="italic")
    ax.set_title("The same NAND gate in CMOS (inside one gate of a 74HC00)",
                 fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xlim(8, 92); ax.set_ylim(-7, 56)
    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(f"{OUT}/ch02-cmos-nand.{ext}",
                    dpi=220 if ext == "png" else None, bbox_inches="tight")
    plt.close(fig); print("cmos done")


if __name__ == "__main__":
    rtl(); cmos()
