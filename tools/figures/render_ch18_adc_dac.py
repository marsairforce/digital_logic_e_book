#!/usr/bin/env python3
"""Render Chapter 18 (ADC/DAC) figures.

House style: blockstyle for block diagrams; schematics drawn clean
orthogonal with real symbols (op-amp triangle, resistor zigzag);
plots for sampling/aliasing. KiCad sources in build_ch18_adc_dac.py
describe the same bench circuits.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon
from blockstyle import (ADDRESS, BLUE, CONTROL, DATA, INK, LAVENDER,
                        LINE, ORANGE, PALE_BLUE, PEACH, TAN, block, route)

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch18-adc-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def wire(ax, pts):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=LINE, lw=1.8,
            solid_capstyle="round", solid_joinstyle="round", zorder=2)


def dot(ax, x, y):
    ax.plot([x], [y], "o", color=LINE, ms=4.5, zorder=4)


def resistor(ax, x, y, horiz=True, label="", lx=0, ly=0, length=8):
    """Zigzag resistor centred (x,y)."""
    t = np.linspace(-length/2, length/2, 9)
    off = np.array([0, 0, 1.1, -1.1, 1.1, -1.1, 1.1, 0, 0])
    if horiz:
        ax.plot(x + t, y + off, color=LINE, lw=1.8, zorder=3)
    else:
        ax.plot(x + off, y + t, color=LINE, lw=1.8, zorder=3)
    if label:
        ax.text(x + lx, y + ly, label, ha="center", va="center",
                fontsize=9, color=INK)


def opamp(ax, x, y, label=""):
    """Triangle centre (x,y): - top-left, + bottom-left, out right."""
    ax.add_patch(Polygon([(x - 5, y + 5), (x - 5, y - 5), (x + 6, y)],
                         closed=True, facecolor="white",
                         edgecolor=LINE, lw=1.8, zorder=3))
    ax.text(x - 3.4, y + 2.6, "−", fontsize=13, ha="center", va="center")
    ax.text(x - 3.4, y - 2.6, "+", fontsize=11, ha="center", va="center")
    wire(ax, [(x - 9, y + 2.6), (x - 5, y + 2.6)])
    wire(ax, [(x - 9, y - 2.6), (x - 5, y - 2.6)])
    wire(ax, [(x + 6, y), (x + 10, y)])
    if label:
        ax.text(x, y - 7.5, label, ha="center", fontsize=9, color=INK)


def ground(ax, x, y):
    wire(ax, [(x, y), (x, y - 2)])
    for i, w in enumerate((3.2, 2.1, 1.0)):
        ax.plot([x - w / 2, x + w / 2], [y - 2 - i * 0.9] * 2,
                color=LINE, lw=1.8)


def capacitor(ax, x, y, horiz=True, label="", lx=0, ly=0):
    if horiz:
        wire(ax, [(x - 6, y), (x - 0.7, y)]); wire(ax, [(x + 0.7, y), (x + 6, y)])
        ax.plot([x - 0.7, x - 0.7], [y - 2.6, y + 2.6], color=LINE, lw=1.8)
        ax.plot([x + 0.7, x + 0.7], [y - 2.6, y + 2.6], color=LINE, lw=1.8)
    else:
        wire(ax, [(x, y - 4), (x, y - 0.7)]); wire(ax, [(x, y + 0.7), (x, y + 4)])
        ax.plot([x - 2.6, x + 2.6], [y - 0.7, y - 0.7], color=LINE, lw=1.8)
        ax.plot([x - 2.6, x + 2.6], [y + 0.7, y + 0.7], color=LINE, lw=1.8)
    if label:
        ax.text(x + lx, y + ly, label, ha="center", va="center", fontsize=9)


def panel(ax, title):
    ax.set_xlim(0, 56); ax.set_ylim(0, 40); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title(title, fontweight="bold", fontsize=11.5, pad=8)


def opamp_configs():
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.6))
    # Buffer
    ax = axes[0][0]; panel(ax, "Buffer (follower): gain = 1")
    opamp(ax, 30, 22, "MCP6002")
    wire(ax, [(4, 19.4), (21, 19.4)])
    ax.text(4, 23, "IN", fontsize=10, fontweight="bold")
    wire(ax, [(40, 22), (48, 22), (48, 34), (14, 34), (14, 24.6),
              (21, 24.6)])
    ax.text(50, 22, "OUT", fontsize=10, fontweight="bold", va="center")
    ax.text(28, 6, "high Z in, low Z out:\nthe ADC's best friend",
            ha="center", fontsize=9)
    # Non-inverting
    ax = axes[0][1]; panel(ax, "Non-inverting amp: gain = 1 + Rf/R1")
    opamp(ax, 34, 24)
    wire(ax, [(4, 21.4), (25, 21.4)])
    ax.text(4, 25, "IN", fontsize=10, fontweight="bold")
    wire(ax, [(44, 24), (50, 24)])
    ax.text(51, 24, "OUT", fontsize=10, fontweight="bold", va="center")
    wire(ax, [(44, 24), (44, 35), (18, 35)])
    resistor(ax, 24, 35, True, "Rf", 0, 3)
    wire(ax, [(20, 35), (18, 35), (18, 26.6), (25, 26.6)])
    wire(ax, [(18, 26.6), (18, 16)])
    resistor(ax, 18, 12, False, "R1", -4.5, 0)
    wire(ax, [(18, 8), (18, 6)])
    ground(ax, 18, 6)
    dot(ax, 44, 24); dot(ax, 18, 26.6)
    # Inverting
    ax = axes[1][0]; panel(ax, "Inverting amp: gain = −Rf/Rin")
    opamp(ax, 36, 22)
    wire(ax, [(4, 24.6), (12, 24.6)])
    ax.text(4, 28.5, "IN", fontsize=10, fontweight="bold")
    resistor(ax, 16, 24.6, True, "Rin", 0, 3.2)
    wire(ax, [(20, 24.6), (27, 24.6)])
    wire(ax, [(18, 19.4), (27, 19.4)])
    ground(ax, 18, 19.4)
    wire(ax, [(46, 22), (50, 22)])
    ax.text(51, 22, "OUT", fontsize=10, fontweight="bold", va="center")
    wire(ax, [(46, 22), (46, 34), (30, 34)])
    resistor(ax, 26, 34, True, "Rf", 0, 3)
    wire(ax, [(22, 34), (20, 34), (20, 24.6)])
    dot(ax, 46, 22); dot(ax, 20, 24.6)
    ax.text(28, 6, "− input is a virtual earth:\ncurrent in = current through Rf",
            ha="center", fontsize=9)
    # Comparator with hysteresis
    ax = axes[1][1]; panel(ax, "Comparator + hysteresis (Schmitt)")
    opamp(ax, 34, 22, "MCP6002 (or a real comparator)")
    wire(ax, [(4, 24.6), (25, 24.6)])
    ax.text(4, 28.5, "IN", fontsize=10, fontweight="bold")
    wire(ax, [(44, 22), (50, 22)])
    ax.text(51, 22, "OUT", fontsize=10, fontweight="bold", va="center")
    wire(ax, [(44, 22), (44, 10), (30, 10)])
    resistor(ax, 26, 10, True, "Rhys", 0, -3.4)
    wire(ax, [(22, 10), (16, 10), (16, 19.4), (25, 19.4)])
    # reference divider: +5 V - 10k - midpoint(+) - 10k - GND
    ax.text(16, 37.5, "+5 V", fontsize=9, fontweight="bold", ha="center")
    wire(ax, [(16, 36), (16, 31)])
    resistor(ax, 16, 27, False, "10k", -4.5, 0)
    wire(ax, [(16, 23), (16, 19.4)])
    wire(ax, [(16, 19.4), (10, 19.4), (10, 15)])
    resistor(ax, 10, 11, False, "10k", -4.5, 0)
    wire(ax, [(10, 7), (10, 5)])
    ground(ax, 10, 5)
    dot(ax, 44, 22); dot(ax, 16, 19.4)
    ax.text(28, 34, "no feedback to − : output slams rail to rail;\na little positive feedback stops chatter",
            ha="center", fontsize=9)
    fig.tight_layout()
    save(fig, "opamp-configs")


def sampling():
    fig, axes = plt.subplots(2, 1, figsize=(10.4, 6.4), sharex=True)
    t = np.linspace(0, 2, 2000)
    sig = np.sin(2 * np.pi * 3 * t)
    ax = axes[0]
    ax.plot(t, sig, color=LINE, lw=2, label="3 Hz signal")
    ts = np.arange(0, 2.001, 0.05)
    ax.plot(ts, np.sin(2 * np.pi * 3 * ts), "o", color=DATA, ms=6,
            label="sampled at 20 Hz — faithful")
    ax.set_title("Sampling: fast enough, and too slow (aliasing)",
                 fontweight="bold", fontsize=12.5)
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(alpha=0.3); ax.set_ylabel("volts (illustrative)")
    ax = axes[1]
    ax.plot(t, sig, color=LINE, lw=2, label="same 3 Hz signal")
    ts2 = np.arange(0, 2.001, 0.25)
    ax.plot(ts2, np.sin(2 * np.pi * 3 * ts2), "o", color=CONTROL, ms=7,
            label="sampled at 4 Hz")
    ax.plot(t, np.sin(2 * np.pi * 1 * t + np.pi), "--", color=CONTROL,
            lw=1.8, label="what the samples claim: 1 Hz — an alias")
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(alpha=0.3); ax.set_xlabel("seconds"); ax.set_ylabel("volts")
    fig.tight_layout()
    save(fig, "sampling-aliasing")


def architectures():
    fig, ax = plt.subplots(figsize=(10.4, 6.2))
    ax.set_xlim(0, 116); ax.set_ylim(0, 68); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("Four ADC architectures: speed traded against resolution",
                 fontweight="bold", fontsize=12.5, pad=12)
    rows = [
        ("Flash", "2^N - 1 comparators at once", "fastest, hungry", ORANGE),
        ("SAR", "binary search, N steps", "MCU default", BLUE),
        ("Sigma-delta", "oversample, shape noise, average", "slow, very precise", LAVENDER),
        ("Dual-slope", "charge up, time down", "multimeter classic", PEACH),
    ]
    for i, (name, how, note, fc) in enumerate(rows):
        y = 52 - i * 14
        block(ax, 2, y, 26, 11, name, "", fc=fc)
        block(ax, 40, y, 38, 11, how, "", fc=PALE_BLUE, fs=10)
        block(ax, 88, y, 26, 11, note, "", fc=TAN, fs=9.5)
        route(ax, [(28, y + 5.5), (40, y + 5.5)], color=DATA)
        route(ax, [(78, y + 5.5), (88, y + 5.5)], color=CONTROL)
    ax.text(58, 2.5, "analog in (green)  →  decision  →  number out",
            ha="center", fontsize=9, color=INK)
    save(fig, "adc-architectures")


def r2r():
    fig, ax = plt.subplots(figsize=(10.4, 5.6))
    ax.set_xlim(0, 126); ax.set_ylim(0, 60); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("4-bit R-2R ladder DAC: two resistor values, binary weights",
                 fontweight="bold", fontsize=12.5, pad=12)
    # horizontal spine y=40, nodes x=20,44,68,92 ; series R between, 2R legs down to bits
    nodes = [20, 44, 68, 92]
    bits = ["D0 (LSB)", "D1", "D2", "D3 (MSB)"]
    for i, x in enumerate(nodes):
        wire(ax, [(x, 40), (x, 30)])
        resistor(ax, x, 25, False, "2R", 4.5, 0)
        wire(ax, [(x, 20), (x, 14)])
        ax.text(x, 9, bits[i], ha="center", fontsize=10,
                fontweight="bold")
        ax.text(x, 4.5, "0 or 5 V", ha="center", fontsize=8.5)
        dot(ax, x, 40)
    for i in range(3):
        resistor(ax, (nodes[i] + nodes[i + 1]) / 2, 40, True, "R", 0, 3.4, length=24)
    # termination 2R to ground at left
    wire(ax, [(20, 40), (8, 40), (8, 30)])
    resistor(ax, 8, 25, False, "2R", -4.5, 0)
    wire(ax, [(8, 20), (8, 14)])
    ground(ax, 8, 14)
    # output buffer
    opamp(ax, 106, 40)
    wire(ax, [(92, 40), (96, 40), (96, 37.4), (99, 37.4)])
    wire(ax, [(116, 40), (116, 47), (96, 47), (96, 42.6), (97, 42.6)])
    dot(ax, 116, 40)
    ax.text(118, 50.5, "OUT", fontsize=10, fontweight="bold", ha="center")
    ax.text(106, 31, "buffer", ha="center", fontsize=9)
    ax.text(58, 53, "each bit contributes half the weight of its right neighbour; "
            "output = 5 V × code/16",
            ha="center", fontsize=10, color=INK)
    save(fig, "r2r-ladder")


def tia_filters():
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.6))
    # Transimpedance
    ax = axes[0][0]; panel(ax, "Transimpedance amp: current in, volts out")
    opamp(ax, 36, 20, "Vout = Iphoto x Rf")
    # photodiode vertical into - node: cathode up to node, anode to GND (photovoltaic)
    wire(ax, [(16, 22.6), (27, 22.6)])
    wire(ax, [(16, 22.6), (16, 18)])
    ax.plot([12.5, 19.5], [18, 18], color=LINE, lw=1.8)
    ax.add_patch(Polygon([(12.5, 12), (19.5, 12), (16, 18)], closed=True,
                         facecolor="white", edgecolor=LINE, lw=1.8))
    wire(ax, [(16, 12), (16, 8)])
    ground(ax, 16, 8)
    ax.annotate("", xy=(13, 16), xytext=(8, 21),
                arrowprops=dict(arrowstyle="->", color=CONTROL, lw=1.8))
    ax.text(6, 23, "light", fontsize=9, color=CONTROL)
    ax.text(16, 26.5, "photodiode", ha="center", fontsize=9)
    wire(ax, [(23, 17.4), (27, 17.4)])
    ground(ax, 23, 17.4)
    wire(ax, [(46, 20), (50, 20)])
    ax.text(51, 20, "OUT", fontsize=10, fontweight="bold", va="center")
    wire(ax, [(46, 20), (46, 32), (34, 32)])
    resistor(ax, 29, 32, True, "Rf", 0, -3.4)
    wire(ax, [(25, 32), (16, 32), (16, 22.6)])
    wire(ax, [(46, 20), (46, 36), (34, 36)])
    capacitor(ax, 29, 36, True, "Cf", 0, 3.4)
    wire(ax, [(25, 36), (16, 36), (16, 32)])
    dot(ax, 46, 20); dot(ax, 16, 22.6)
    # Active low-pass (inverting)
    ax = axes[0][1]; panel(ax, "Active low-pass: gain rolls off above fc")
    opamp(ax, 36, 20)
    wire(ax, [(4, 22.6), (10, 22.6)]); ax.text(4, 26.5, "IN", fontsize=10, fontweight="bold")
    resistor(ax, 16, 22.6, True, "Rin", 0, 3.2)
    wire(ax, [(16, 22.6), (27, 22.6)])
    wire(ax, [(18, 17.4), (27, 17.4)]); ground(ax, 18, 17.4)
    wire(ax, [(46, 20), (50, 20)]); ax.text(51, 20, "OUT", fontsize=10, fontweight="bold", va="center")
    wire(ax, [(46, 20), (46, 30), (34, 30)])
    resistor(ax, 29, 30, True, "Rf", 0, -3.4)
    wire(ax, [(25, 30), (20, 30), (20, 22.6)])
    wire(ax, [(46, 20), (46, 35), (34, 35)])
    capacitor(ax, 29, 35, True, "Cf", 0, 3.4)
    wire(ax, [(25, 35), (20, 35), (20, 30)])
    dot(ax, 46, 20); dot(ax, 20, 22.6)
    ax.text(28, 7, "fc = 1/(2 pi Rf Cf)\nanti-alias / reconstruction", ha="center", fontsize=9)
    # Active high-pass
    ax = axes[1][0]; panel(ax, "Active high-pass: blocks DC, passes AC")
    opamp(ax, 36, 22)
    wire(ax, [(4, 24.6), (8, 24.6)]); ax.text(4, 28.5, "IN", fontsize=10, fontweight="bold")
    capacitor(ax, 14, 24.6, True, "Cin", 0, 4)
    resistor(ax, 24, 24.6, True, "Rin", 0, 3.2, length=8)
    wire(ax, [(28, 24.6), (27, 24.6)])
    wire(ax, [(18, 19.4), (27, 19.4)]); ground(ax, 18, 19.4)
    wire(ax, [(46, 22), (50, 22)]); ax.text(51, 22, "OUT", fontsize=10, fontweight="bold", va="center")
    wire(ax, [(46, 22), (46, 34), (32, 34)])
    resistor(ax, 32, 34, True, "Rf", 0, 3.2)
    wire(ax, [(36, 34), (46, 34)])
    wire(ax, [(28, 34), (27, 34), (27, 24.6)])
    dot(ax, 46, 22); dot(ax, 27, 24.6)
    ax.text(28, 8, "fc = 1/(2 pi Rin Cin)\nhum/drift removal, AC coupling", ha="center", fontsize=9)
    # Twin-T notch (passive network + buffer)
    ax = axes[1][1]; panel(ax, "Twin-T notch + buffer (60 Hz hum killer)")
    ax.text(3, 30, "IN", fontsize=10, fontweight="bold")
    # upper T: R R with C to gnd; lower T: C C with R/2 to gnd
    wire(ax, [(8, 28), (12, 28)])
    resistor(ax, 16, 28, True, "R", 0, 3)
    wire(ax, [(20, 28), (26, 28)])
    resistor(ax, 30, 28, True, "R", 0, 3)
    wire(ax, [(34, 28), (40, 28), (40, 19.4), (43, 19.4)])
    wire(ax, [(23, 28), (23, 24)])
    capacitor(ax, 23, 20, False, "2C", 4.5, 0)
    wire(ax, [(23, 16), (23, 14)]); ground(ax, 23, 14)
    wire(ax, [(8, 28), (8, 18), (12, 18)])
    capacitor(ax, 16, 18, True, "C", 0, 3.6)
    wire(ax, [(20, 18), (26, 18)])
    capacitor(ax, 30, 18, True, "C", 0, 3.6)
    wire(ax, [(34, 18), (40, 18), (40, 19.4)])
    wire(ax, [(23, 18), (23, 14)])
    resistor(ax, 23, 10, False, "R/2", 4.5, 0)
    wire(ax, [(23, 6), (23, 4)]); ground(ax, 23, 4)
    opamp(ax, 52, 22)
    ax.set_xlim(0, 66)
    wire(ax, [(62, 22), (64, 22)])
    ax.text(63, 26, "OUT", fontsize=10, fontweight="bold", ha="center")
    wire(ax, [(62, 22), (62, 34), (44, 34), (44, 24.6), (43, 24.6)]); dot(ax, 44, 24.6)
    dot(ax, 40, 19.4)
    dot(ax, 23, 28); dot(ax, 23, 18); dot(ax, 62, 22)
    ax.text(28, 37.5, "f0 = 1/(2 pi R C)", ha="center", fontsize=9)
    fig.tight_layout()
    save(fig, "tia-filters")


if __name__ == "__main__":
    opamp_configs()
    tia_filters()
    sampling()
    architectures()
    r2r()
