#!/usr/bin/env python3
"""Chapter 20 figures: PCB design and virtue.

House style via blockstyle.py: rounded blocks, orthogonal routing,
bus colours (cyan address, green data, orange control).
Diagrams only; no KiCad sources.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle

import blockstyle as bs

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "images")
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"),
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name)


def canvas(w=10, h=5.6):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def stackup():
    fig, ax = canvas()
    layers = [
        ("L1  signal + components", bs.BLUE, "microstrip lives here"),
        ("L2  GND plane", bs.TAN, "unbroken — the return path"),
        ("L3  power plane", bs.PEACH, "VCC pour, split with care"),
        ("L4  signal", bs.LAVENDER, "second routing layer"),
    ]
    y = 44
    for label, fc, sub in layers:
        bs.block(ax, 8, y, 56, 8, label, sub, fc=fc)
        y -= 10.5
    # dielectric gaps labelled
    for gy in (42.6, 32.1, 21.6):
        ax.plot([66, 70], [gy, gy], color=bs.LINE, lw=1.2)
    ax.text(71, 32, "dielectric\n(prepreg/core)\nthickness sets\nimpedance",
            fontsize=9, va="center", color=bs.INK)
    ax.text(36, 54, "Four-layer stackup: every signal layer hugs a plane",
            ha="center", fontsize=11, fontweight="bold", color=bs.INK)
    ax.text(36, 4.5, "Two-layer boards: pour ground on the bottom, route signals on top,\n"
                     "and stitch the pours together with vias.",
            ha="center", fontsize=9, color=bs.INK)
    save(fig, "ch20-pcb-stackup")


def serpentine():
    fig, ax = canvas()
    ax.text(50, 53, "Length matching: the squiggles are delay, made visible",
            ha="center", fontsize=11, fontweight="bold", color=bs.INK)
    bs.block(ax, 4, 18, 16, 20, "Driver", "", fc=bs.BLUE)
    bs.block(ax, 80, 18, 16, 20, "Receiver", "", fc=bs.LAVENDER)
    # reference: long route around package, drawn straight for clarity
    bs.route(ax, [(20, 35), (80, 35)], color=bs.DATA, lw=3)
    ax.text(50, 38.5, "longest trace: 75 mm of copper  \u2248 450 ps (the reference)",
            ha="center", fontsize=9.5, color=bs.INK)
    # short trace serpentined up to match
    pts = [(20, 28), (28, 28)]
    x = 28
    for i in range(4):
        pts += [(x, 17), (x + 4, 17), (x + 4, 28), (x + 9, 28)]
        x += 9
    pts.append((80, 28))
    bs.route(ax, pts, color=bs.ADDRESS, lw=3)
    ax.text(50, 11, "short span serpentined from 40 mm to 75 mm: arrivals match\n"
                   "extra length = extra delay, tuned to the longest trace",
            ha="center", fontsize=9.5, color=bs.INK)
    ax.text(50, 45, "FR-4 surface trace \u2248 6 ps per mm \u2014 10 mm of mismatch is 60 ps of skew",
            ha="center", fontsize=9.5, style="italic", color=bs.INK)
    save(fig, "ch20-pcb-serpentine")


def diffpair():
    fig, ax = canvas()
    ax.text(50, 53, "A differential pair is routed as one object",
            ha="center", fontsize=11, fontweight="bold", color=bs.INK)
    bs.block(ax, 4, 20, 16, 16, "Driver", "D+ / D\u2212", fc=bs.BLUE)
    bs.block(ax, 80, 14, 16, 16, "Receiver", "subtracts", fc=bs.LAVENDER)
    # parallel diagonal jog: gap constant through the bend
    ax.plot([20, 42, 54, 80], [32, 32, 26, 26], color=bs.DATA, lw=3,
            solid_capstyle="round", solid_joinstyle="round")
    ax.plot([20, 42, 54, 80], [27, 27, 21, 21], color=bs.CONTROL, lw=3,
            solid_capstyle="round", solid_joinstyle="round")
    for y, c in ((26, bs.DATA), (21, bs.CONTROL)):
        ax.annotate("", xy=(80, y), xytext=(77.5, y),
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=2.4))
    ax.text(66, 28.5, "D+", fontsize=10, fontweight="bold", color=bs.DATA)
    ax.text(66, 16.5, "D\u2212", fontsize=10, fontweight="bold", color=bs.CONTROL)
    ax.annotate("", xy=(62, 26), xytext=(62, 21),
                arrowprops=dict(arrowstyle="<->", color=bs.LINE, lw=1.4))
    ax.text(60, 23.5, "spacing held constant, even at bends", fontsize=9,
            va="center", ha="right", color=bs.INK)
    ax.text(50, 8, "Same length, same bends, no vias if you can help it,\n"
                   "never split around an obstacle \u2014 the pair travels together or not at all.",
            ha="center", fontsize=9.5, color=bs.INK)
    save(fig, "ch20-pcb-diffpair")


def decoupling():
    fig, ax = canvas(10, 6.2)
    ax.set_ylim(0, 62)
    ax.text(50, 58, "Decoupling is loop discipline",
            ha="center", fontsize=11, fontweight="bold", color=bs.INK)
    # GOOD panel
    ax.text(25, 52, "GOOD: small loop", ha="center", fontsize=10,
            fontweight="bold", color=bs.DATA)
    bs.block(ax, 8, 34, 18, 12, "IC", "VCC  GND", fc=bs.BLUE, fs=10)
    bs.block(ax, 30, 38, 12, 8, "100 nF", "", fc=bs.PEACH, fs=9)
    bs.route(ax, [(26, 43), (30, 43)], color=bs.CONTROL, lw=2.6, arrow=False)
    bs.route(ax, [(36, 38), (36, 30)], color=bs.LINE, lw=2.6, arrow=False)
    bs.route(ax, [(17, 34), (17, 30), (36, 30)], color=bs.LINE, lw=2.6,
             arrow=False)
    for vx, vy in ((33, 38), (39, 38)):
        ax.add_patch(Circle((vx, vy), 0.9, facecolor=bs.LINE, edgecolor="none", zorder=5))
    ax.text(25, 24, "cap at the pins, vias at the pads\nloop ≈ 1 nH — the tank can pour",
            ha="center", fontsize=9, color=bs.INK)
    # BAD panel
    ax.text(75, 52, "BAD: scenic route", ha="center", fontsize=10,
            fontweight="bold", color=bs.CONTROL)
    bs.block(ax, 58, 34, 18, 12, "IC", "VCC  GND", fc=bs.BLUE, fs=10)
    bs.block(ax, 86, 38, 12, 8, "100 nF", "", fc=bs.PEACH, fs=9)
    bs.route(ax, [(76, 43), (86, 43)], color=bs.CONTROL, lw=2.6, arrow=False)
    bs.route(ax, [(92, 38), (92, 18), (67, 18), (67, 34)], color=bs.LINE,
             lw=2.6, arrow=False)
    ax.text(75, 12, "cap far away, return detours\nloop ≈ 10 nH — same cap, no help",
            ha="center", fontsize=9, color=bs.INK)
    ax.text(50, 6, "V = L · di/dt:  10 nH and a 100 mA/ns edge is a 1 V dip.\n"
                   "Placement beats value.",
            ha="center", fontsize=9.5, style="italic", color=bs.INK)
    save(fig, "ch20-pcb-decoupling")


def reading():
    fig, ax = canvas(10, 6.4)
    ax.set_ylim(0, 64)
    ax.text(50, 60, "Reading a real board",
            ha="center", fontsize=11, fontweight="bold", color=bs.INK)
    # board outline
    ax.add_patch(FancyBboxPatch((6, 8), 88, 46,
                                boxstyle="round,pad=0,rounding_size=2",
                                facecolor="#EDF3E8", edgecolor=bs.LINE, lw=1.6))
    # big chip
    bs.block(ax, 38, 30, 24, 16, "SoC", "", fc=bs.BLUE)
    # memory with serpentines
    bs.block(ax, 70, 34, 18, 12, "DDR", "", fc=bs.LAVENDER, fs=10)
    for i in range(3):
        y = 43 - i * 3.4
        pts = [(62, y), (64.5, y), (64.5, y - 1.6), (66.5, y - 1.6),
               (66.5, y), (70, y)]
        bs.route(ax, pts, color=bs.DATA, lw=2, arrow=False)
    ax.text(66, 27, "serpentines:\nlength-matched\nmemory bus", fontsize=8.5,
            ha="center", color=bs.INK)
    # diff pairs to connector
    bs.block(ax, 8, 38, 14, 9, "USB-C", "", fc=bs.TAN, fs=10)
    bs.route(ax, [(38, 42), (30, 42), (30, 44), (22, 44)], color=bs.DATA, lw=2.4)
    bs.route(ax, [(38, 39), (27, 39), (27, 41), (22, 41)], color=bs.CONTROL, lw=2.4)
    ax.text(29, 48.5, "diff pair", fontsize=8.5, ha="center", color=bs.INK)
    ax.text(15, 50.5, "fuse + TVS at entry", fontsize=8.5, ha="center", color=bs.INK)
    # isolation frontier with opto straddling
    ax.plot([10, 34], [20, 20], color=bs.CONTROL, lw=2.4, linestyle=(0, (4, 3)))
    bs.block(ax, 18, 17.5, 9, 5, "OPTO", "", fc=bs.PEACH, fs=7.5)
    ax.text(22, 13.5, "isolation frontier:\nonly the opto crosses", fontsize=8.5,
            ha="center", color=bs.INK)
    # star ground
    ax.add_patch(Circle((50, 18), 1.6, facecolor=bs.LINE, edgecolor="none"))
    for dx, dy in ((-10, 4), (10, 4), (-8, -5), (8, -5)):
        ax.plot([50, 50 + dx], [18, 18 + dy], color=bs.LINE, lw=1.8)
    ax.text(50, 10.5, "star ground point", fontsize=8.5, ha="center",
            color=bs.INK)
    # test points
    for tx in (76, 82, 88):
        ax.add_patch(Circle((tx, 16), 1.3, facecolor="white",
                            edgecolor=bs.LINE, lw=1.4))
    ax.text(82, 11.5, "test points", fontsize=8.5, ha="center", color=bs.INK)
    # crystal keepout
    bs.block(ax, 12, 26, 12, 7, "XTAL", "", fc=bs.PEACH, fs=9)
    ax.add_patch(Rectangle((10, 24), 16, 11, fill=False,
                           edgecolor=bs.CONTROL, lw=1.4, linestyle=(0, (4, 3))))
    ax.text(18, 36.8, "crystal keep-out", fontsize=8.5, ha="center", color=bs.INK)
    save(fig, "ch20-pcb-reading")


if __name__ == "__main__":
    stackup()
    serpentine()
    diffpair()
    decoupling()
    reading()
