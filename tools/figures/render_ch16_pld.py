#!/usr/bin/env python3
"""Render Chapter 16 (programmable logic) figures.

Diagrams, not schematics: floating-gate cell cross-section, PAL
AND-OR plane, FPGA LUT and routing fabric, evolution timeline.
No .kicad_sch sources: nothing here is a circuit to build.

House style (Travis, 2026-12-20) lives in blockstyle.py: rounded
coloured blocks, orthogonal routing with rounded bends, bus colour
code cyan address / green data / orange control.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
from blockstyle import (ADDRESS, BLUE, CONTROL, DATA, INK, LAVENDER,
                        LINE, ORANGE, PALE_BLUE, PEACH, TAN, block, route)

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch16-pld-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def layer(ax, x, y, w, h, fc, label, lx=None, fs=9):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
        facecolor=fc, edgecolor="none"))
    ax.text(lx if lx is not None else x + w / 2, y + h / 2, label,
            ha="center", va="center", fontsize=fs, fontweight="bold",
            color=INK)


def floating_gate():
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    ax.set_xlim(0, 104); ax.set_ylim(-4, 62); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("The floating gate: electrons on an island",
                 fontweight="bold", fontsize=12.5, pad=12)

    # Substrate and source/drain wells.
    layer(ax, 14, 6, 62, 12, PALE_BLUE, "p-type silicon substrate")
    layer(ax, 18, 18, 14, 8, BLUE, "source\nn+", fs=8.5)
    layer(ax, 58, 18, 14, 8, BLUE, "drain\nn+", fs=8.5)
    # Channel gap label between wells.
    ax.text(45, 22, "channel", ha="center", va="center", fontsize=8.5,
            style="italic", color=INK)
    # Tunnel oxide, floating gate, inter-gate oxide, control gate.
    layer(ax, 24, 26, 42, 4, TAN, "gate oxide", fs=8)
    layer(ax, 26, 30, 38, 8, ORANGE, "FLOATING GATE", lx=45)
    # label sits above electron row
    ax.texts[-1].set_y(36.2)
    layer(ax, 24, 38, 42, 4, TAN, "oxide", fs=8)
    layer(ax, 22, 42, 46, 8, LAVENDER, "CONTROL GATE")
    # Trapped electrons on the island.
    for ex in (31, 38, 45, 52, 59):
        ax.add_patch(Circle((ex, 32.3), 1.5, facecolor=INK,
                            edgecolor="none", zorder=5))
        ax.text(ex, 32.3, "−", ha="center", va="center", fontsize=9,
                color="white", fontweight="bold", zorder=6)
    # Leads: control gate up, source/drain down-out.
    route(ax, [(45, 56), (45, 50.6)], "word line\n(control gate)", lx=55, ly=53,
          color=CONTROL)
    route(ax, [(25, 18), (25, 12), (8, 12)], arrow=False, color=LINE)
    ax.text(8, 15, "source\n(ground side)", ha="center", fontsize=8.5, color=INK)
    route(ax, [(65, 18), (65, 12), (82, 12)], arrow=False, color=LINE)
    ax.text(82, 8.5, "bit line\n(to sense amp)", ha="center", fontsize=8.5, color=INK)
    # Annotations right side.
    ax.text(78, 46, "programming voltage:\nhot electrons jump\nfrom the channel\nonto the island",
            fontsize=9, va="center", color=INK)
    route(ax, [(60, 26), (60, 29.4)], color=CONTROL)
    ax.text(78, 28, "oxide is an insulator:\ncharge stays for years\nwith no power at all",
            fontsize=9, va="center", color=INK)
    ax.text(78, 16, "trapped charge raises\nthe threshold voltage:\nthe cell reads as 0",
            fontsize=9, va="center", color=INK)
    ax.text(45, 1.5, "a MOSFET whose gate has no wire — that is the whole trick",
            ha="center", fontsize=9.5, style="italic", color=INK)
    save(fig, "floating-gate")


def pal_plane():
    fig, ax = plt.subplots(figsize=(8.8, 5.6))
    ax.set_xlim(0, 104); ax.set_ylim(-4, 66); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("A PAL: programmable AND plane, fixed OR plane",
                 fontweight="bold", fontsize=12.5, pad=12)
    ax.text(52, 61, "majority function  M = A·B + B·C + A·C",
            ha="center", fontsize=10.5, style="italic", color=INK)

    inputs = ["A", "A′", "B", "B′", "C", "C′"]
    xs = [16, 23, 32, 39, 48, 55]
    terms = ["A·B", "B·C", "A·C"]
    ys = [46, 36, 26]
    # connections[term] = input indices kept (fuse intact)
    connections = [[0, 2], [2, 4], [0, 4]]
    # Input verticals.
    for x, name in zip(xs, inputs):
        ax.plot([x, x], [18, 54], color=DATA, lw=2.4,
                solid_capstyle="round", zorder=1)
        ax.text(x, 56.5, name, ha="center", fontsize=11,
                fontweight="bold", color=INK)
    ax.text(35.5, 13.5, "every input and its complement, as columns",
            ha="center", fontsize=8.5, style="italic", color=INK)
    # Product-term rows.
    for y, term, kept in zip(ys, terms, connections):
        ax.plot([10, 66], [y, y], color=LINE, lw=2.4,
                solid_capstyle="round", zorder=1)
        ax.text(8, y, term, ha="right", va="center", fontsize=10,
                fontweight="bold", color=INK)
        for x in xs:
            if xs.index(x) in kept:
                ax.plot([x], [y], marker="x", ms=11, mew=2.6,
                        color=CONTROL, zorder=4)
            else:
                ax.add_patch(Circle((x, y), 1.1, facecolor="white",
                                    edgecolor="#9AA5B1", lw=1.2, zorder=3))
    ax.text(35.5, 20.5, "× = fuse kept (connected)    ○ = fuse blown",
            ha="center", fontsize=8.5, color=INK)
    # Fixed OR gate block and output.
    for y in ys:
        route(ax, [(66, y), (74, y), (74, 36), (79.4, 36)],
              arrow=False, color=LINE)
    block(ax, 80, 29, 13, 14, "OR", "fixed", fc=ORANGE)
    route(ax, [(93, 36), (101, 36)], "M", lx=97, ly=39.5, color=DATA)
    ax.text(86.5, 21, "the OR plane\nis not\nprogrammable\nin a PAL",
            ha="center", fontsize=8.5, color=INK)
    ax.text(52, 4, "programming a PAL = choosing which × marks survive",
            ha="center", fontsize=9.5, style="italic", color=INK)
    save(fig, "pal-plane")


def fpga_fabric():
    fig, ax = plt.subplots(figsize=(8.8, 5.8))
    ax.set_xlim(0, 104); ax.set_ylim(-4, 68); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("An FPGA: lookup tables in a sea of routing",
                 fontweight="bold", fontsize=12.5, pad=12)

    # Fabric grid of logic blocks with routing channels between.
    for r in range(3):
        for c in range(3):
            x, y = 6 + c * 17, 12 + r * 17
            fc = ORANGE if (r, c) == (1, 1) else BLUE
            block(ax, x, y, 13, 13, "CLB", "LUT + flop", fs=9, fc=fc)
    # Routing channels: green data-ish wires in the gutters.
    for gx in (21, 38):
        ax.plot([gx, gx], [10, 61], color=DATA, lw=2.2,
                solid_capstyle="round", zorder=0)
    for gy in (27, 44):
        ax.plot([4, 55], [gy, gy], color=DATA, lw=2.2,
                solid_capstyle="round", zorder=0)
    ax.text(29.5, 63.5, "programmable routing channels",
            ha="center", fontsize=9, style="italic", color=INK)
    ax.text(29.5, 6.5, "configurable logic blocks (CLBs)",
            ha="center", fontsize=9, style="italic", color=INK)
    # Callout to expanded LUT.
    route(ax, [(36, 32), (37.5, 32), (37.5, 27), (58, 27)], color=CONTROL)
    ax.text(48, 23.8, "one LUT, opened up", ha="center", fontsize=8.5,
            color=INK)
    # Expanded LUT: SRAM cells + mux.
    block(ax, 60, 44, 40, 17, "16 SRAM cells", "the truth table itself",
          fc=PEACH)
    block(ax, 70, 24, 20, 12, "16-to-1\nmux", fs=9, fc=LAVENDER)
    route(ax, [(80, 44), (80, 36.6)], color=DATA)
    for i, name in enumerate(["A", "B", "C", "D"]):
        x = 64 + i * 10
        route(ax, [(x, 14), (x, 23.4)], name, lx=x - 2.2, ly=18,
              color=DATA)
    route(ax, [(90, 30), (100, 30)], "out", lx=95, ly=33.5, color=DATA)
    ax.text(80, 8.5, "inputs pick a cell; the cell's stored bit\n"
                     "is the output. Any 4-input function fits.",
            ha="center", fontsize=9, color=INK)
    save(fig, "fpga-fabric")


def timeline():
    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    ax.set_xlim(0, 108); ax.set_ylim(-4, 64); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("Programmable logic: deciding later and later",
                 fontweight="bold", fontsize=12.5, pad=12)
    # Spine.
    route(ax, [(4, 30), (104, 30)], arrow=True, color=LINE, lw=3)
    eras = [
        (9, "1970", "PROM", "blow fuses\nyourself", ORANGE, 40),
        (24, "1971", "EPROM", "floating gate\nUV erase", PEACH, 8),
        (39, "1978", "PAL", "sum of\nproducts", BLUE, 40),
        (54, "1984", "flash", "electrical\nblock erase", TAN, 8),
        (69, "1985", "GAL", "erasable\nPAL", LAVENDER, 40),
        (84, "1985", "FPGA", "LUT fabric\nSRAM config", BLUE, 8),
        (99, "1988", "CPLD", "macrocells\ninstant-on", PALE_BLUE, 40),
    ]
    for x, year, name, sub, fc, y in eras:
        block(ax, x - 7, y, 14, 14, name, sub, fs=9.5, fc=fc)
        top = y > 30
        route(ax, [(x, 40 if top else 22), (x, 30.6 if top else 29.4)],
              arrow=False, color=LINE, lw=2.2)
        ax.text(x + 3.4, 33.5 if top else 26.5, year, ha="center",
                fontsize=9, fontweight="bold", color=INK)
    ax.text(54, 1, "each generation moves the decision later: factory → bench → "
                   "field → every power-up",
            ha="center", fontsize=9.5, style="italic", color=INK)
    save(fig, "timeline")


if __name__ == "__main__":
    floating_gate()
    pal_plane()
    fpga_fabric()
    timeline()
