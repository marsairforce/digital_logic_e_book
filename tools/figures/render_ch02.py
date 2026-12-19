#!/usr/bin/env python3
"""Render Chapter 2 figures: discrete RTL NAND and CMOS NAND."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
from render_ch01 import line, zigzag_v, zigzag_h, gnd, vcc, led, npn, nmos, label, LW

OUT = str(Path(__file__).resolve().parents[2] / "images")


def pmos(ax, x, y):
    line(ax, [x - 3.81, x - 0.635], [y, y])
    line(ax, [x - 0.635, x - 0.635], [y - 2.54, y + 2.54])
    line(ax, [x + 0.635, x + 0.635], [y - 2.54, y + 2.54])
    line(ax, [x + 0.635, x + 1.905], [y + 1.905, y + 3.81])
    line(ax, [x + 0.635, x + 1.905], [y - 1.905, y - 3.81])
    # body arrow OUT, away from channel (NMOS in, PMOS out)
    ax.add_patch(Polygon([[x + 1.25, y + 2.82], [x + 0.617, y + 2.272],
                          [x + 0.983, y + 2.028]], closed=True,
                         facecolor="black", zorder=4))
    ax.text(x - 4.6, y + 3.4, "G", fontsize=9, ha="center")
    ax.text(x + 3.6, y + 4.3, "S", fontsize=9, ha="center")
    ax.text(x + 3.6, y - 4.9, "D", fontsize=9, ha="center")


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
    npn(ax, 60, 34); label(ax, 64.6, 34, "Q1", "2N3904", dx=0, dy=0.4)
    npn(ax, 60, 20); label(ax, 64.6, 20, "Q2", "2N3904", dx=0, dy=0.4)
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
    # B wiring
    line(ax, [23.81, 42], [26, 26]); line(ax, [42, 42], [26, 40])
    line(ax, [42, 60.19], [40, 40])
    line(ax, [30, 30], [26, 10]); line(ax, [30, 50.19], [10, 10])

    pmos(ax, 44, 40); ax.text(48.5, 36.4, "Q1", fontsize=10.5, fontweight="bold")
    pmos(ax, 64, 40); ax.text(68.5, 36.4, "Q2", fontsize=10.5, fontweight="bold")
    nmos(ax, 54, 24); label(ax, 61.5, 24, "Q3", "NMOS", dx=0, dy=0.4)
    nmos(ax, 54, 10); label(ax, 61.5, 10, "Q4", "NMOS", dx=0, dy=0.4)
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
