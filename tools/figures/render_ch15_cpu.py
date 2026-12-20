#!/usr/bin/env python3
"""Render Chapter 15 (CPU architecture) figures.

Diagrams, not schematics: datapath block diagram, fetch-decode-execute
cycle, RISC-V instruction format strip, stack diagram. No .kicad_sch
sources: nothing here is a circuit to build.

House style for this chapter (Travis, 2026-12-20): rounded-corner
coloured blocks on a light background, thick connecting lines routed
orthogonally through the gutters with rounded bends, never crossing
over a box and no freeform curvy arrows. Palette is muted
orange/blue/lavender/tan so it stays legible in print.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})

# Muted, print-legible palette.
ORANGE = "#E9A86B"
PEACH = "#F2C49B"
BLUE = "#8FB3D9"
PALE_BLUE = "#BCD2EA"
LAVENDER = "#B9AAD6"
TAN = "#D9C29A"
LINE = "#3E4A5A"
# Bus colour code (Travis, 2026-12-20): cyan address, green data,
# orange control. Dark enough to read in print; legend names them
# so a black-and-white copy still works.
ADDRESS = "#00838F"
DATA = "#2E7D32"
CONTROL = "#E65100"
INK = "#1A1A1A"


def save(fig, name):
    base = f"{OUT}/ch15-cpu-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def block(ax, x, y, w, h, label, sub="", fs=10.5, fc=BLUE, radius=2.2):
    """Rounded-corner coloured block; (x, y) is the lower-left corner."""
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=fc, edgecolor="none"))
    ax.text(x + w / 2, y + h / 2 + (1.35 if sub else 0), label,
            ha="center", va="center", fontsize=fs, fontweight="bold",
            color=INK)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.9, sub, ha="center",
                va="center", fontsize=8.5, color=INK)


def route(ax, points, label="", lx=None, ly=None, fs=8.5, color=LINE,
          lw=2.6, label_ha="center", rotation=0):
    """Orthogonal polyline with rounded bends and a triangular arrowhead.

    Points are axis-aligned waypoints; the caller routes them through
    gutters so the line never passes over a block.
    """
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round",
            solid_joinstyle="round", zorder=2)
    # Arrowhead at the final point, aligned with the last segment.
    (x1, y1), (x2, y2) = points[-2], points[-1]
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 1.45  # plain, minimal arrowhead: many arrows, no noise
    tip = (x2, y2)
    left = (x2 - size * math.cos(ang - 0.42),
            y2 - size * math.sin(ang - 0.42))
    right = (x2 - size * math.cos(ang + 0.42),
             y2 - size * math.sin(ang + 0.42))
    ax.add_patch(Polygon([tip, left, right], closed=True,
                         facecolor=color, edgecolor="none", zorder=3))
    if label:
        if lx is None:
            lx = (points[0][0] + points[-1][0]) / 2
        if ly is None:
            ly = (points[0][1] + points[-1][1]) / 2
        ax.text(lx, ly, label, ha=label_ha, va="center", fontsize=fs,
                color=INK, rotation=rotation,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2),
                zorder=4)


def datapath():
    fig, ax = plt.subplots(figsize=(8.8, 6.0))
    ax.set_xlim(0, 102); ax.set_ylim(-7, 68); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("A CPU is a datapath plus control",
                 fontweight="bold", fontsize=12.5, pad=14)

    # Blocks. Columns leave clear gutters: x 20-30, 46-58, 76-84;
    # rows leave lanes at y 22-34 and below y 8.
    block(ax, 2, 26, 18, 18, "Memory", "instructions\n+ data", fc=ORANGE)
    block(ax, 30, 48, 16, 11, "PC", "program counter", fc=BLUE)
    block(ax, 30, 34, 16, 11, "IR", "instruction reg.", fc=LAVENDER)
    block(ax, 30, 8, 16, 14, "Control", "decode +\nsequencing", fc=PEACH)
    block(ax, 58, 38, 18, 14, "Register file", "workbench regs", fc=BLUE)
    block(ax, 58, 16, 18, 14, "ALU", "Chapter 8, grown up", fc=ORANGE)
    block(ax, 84, 38, 16, 14, "Flags", "zero, carry,\nsign, overflow",
          fc=LAVENDER)

    # PC -> Memory address: over the top, down into Memory's top edge.
    route(ax, [(36, 59), (36, 63), (11, 63), (11, 44.6)],
          "address", lx=23.5, ly=63, color=ADDRESS)
    # Memory -> IR fetch: straight across the gutter.
    route(ax, [(20, 39.5), (29.4, 39.5)], "fetch", lx=25, ly=41.6,
          color=DATA)
    # IR -> Control opcode: straight down.
    route(ax, [(38, 34), (38, 22.6)], "opcode", lx=42.5, ly=28,
          color=CONTROL)
    # Control -> PC write path: right, up the x=52 gutter, into PC.
    route(ax, [(46, 11), (52, 11), (52, 53.5), (46.6, 53.5)],
          "PC + 4 or branch target", lx=50.1, ly=33, color=CONTROL,
          rotation=90)
    # Control -> ALU operation: under the ALU, up into its bottom edge,
    # so it never crosses the PC-write gutter line.
    route(ax, [(42, 8), (42, 5), (63, 5), (63, 15.4)],
          "operation", lx=52.5, ly=5, color=CONTROL)
    # Register file -> ALU operands / ALU -> register file write back:
    # two parallel verticals in the row gutter.
    route(ax, [(73, 38), (73, 30.6)], "operands", lx=74.9, ly=34,
          color=DATA, rotation=90)
    route(ax, [(60, 30), (60, 37.4)], "write back", lx=58.1, ly=34,
          color=DATA, rotation=90)
    # ALU -> Flags: right into the x=80 gutter, up, into Flags.
    route(ax, [(76, 23), (80, 23), (80, 45), (83.4, 45)],
          "result flags", lx=81.9, ly=34, color=DATA, rotation=90)
    # ALU -> Memory load/store: bottom lane, up into Memory's bottom.
    route(ax, [(70, 16), (70, 2.2), (11, 2.2), (11, 25.4)],
          "load / store", lx=40, ly=2.2, color=DATA)
    for i, (colour, name) in enumerate(
            [(ADDRESS, "address bus"), (DATA, "data bus"),
             (CONTROL, "control bus")]):
        x = 22 + i * 24
        ax.plot([x, x + 6], [-2.6, -2.6], color=colour, lw=2.6,
                solid_capstyle="round")
        ax.text(x + 7.5, -2.6, name, va="center", fontsize=8.5)
    ax.text(51, -6.2, "Generic datapath. RISC-V omits the flags box; "
            "the ATmega has flags and fewer registers.",
            ha="center", fontsize=9)
    save(fig, "datapath")


def cycle():
    fig, ax = plt.subplots(figsize=(8.8, 3.6))
    ax.set_xlim(0, 102); ax.set_ylim(0, 42); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("The instruction cycle: fetch, decode, execute, repeat",
                 fontweight="bold", fontsize=12.5, pad=12)
    steps = [("FETCH", "memory[PC] → IR\nPC ← PC + 4", BLUE),
             ("DECODE", "opcode →\ncontrol signals", LAVENDER),
             ("EXECUTE", "ALU / memory /\nbranch", ORANGE),
             ("WRITE BACK", "result →\nregister file", TAN)]
    for i, (t, s, fc) in enumerate(steps):
        x = 2 + i * 25.5
        block(ax, x, 16, 22, 15, t, s, fc=fc)
        if i < 3:
            route(ax, [(x + 22, 23.5), (x + 24.9, 23.5)], color=CONTROL)
    # Return path under the blocks, rounded bends.
    route(ax, [(89.5, 16), (89.5, 9), (13, 9), (13, 15.4)], color=CONTROL)
    ax.text(51, 3.5, "…and again, billions of times a second. "
            "A branch is just execute writing a new PC.",
            ha="center", fontsize=9)
    save(fig, "instruction-cycle")


def formats():
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    ax.set_xlim(0, 102); ax.set_ylim(0, 56); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("RV32I instruction formats: same 32 bits, few shapes",
                 fontweight="bold", fontsize=12.5, pad=12)
    rows = [
        ("R  add x5, x6, x7",
         [("funct7", 22), ("rs2", 13), ("rs1", 13), ("funct3", 10),
          ("rd", 13), ("opcode", 19)]),
        ("I  addi x5, x6, 100",
         [("immediate[11:0]", 32), ("rs1", 13), ("funct3", 10),
          ("rd", 13), ("opcode", 19)]),
        ("S  sw x5, 8(x6)",
         [("imm[11:5]", 18), ("rs2", 13), ("rs1", 13), ("funct3", 10),
          ("imm[4:0]", 14), ("opcode", 19)]),
        ("B  beq x5, x6, label",
         [("imm bits", 18), ("rs2", 13), ("rs1", 13), ("funct3", 10),
          ("imm bits", 14), ("opcode", 19)]),
    ]
    # Same field, same colour in every row: the regularity is the point.
    field_colour = {
        "funct7": TAN, "rs2": PALE_BLUE, "rs1": BLUE, "funct3": LAVENDER,
        "rd": PEACH, "opcode": ORANGE, "immediate[11:0]": TAN,
        "imm[11:5]": TAN, "imm[4:0]": TAN, "imm bits": TAN,
    }
    for r, (label, fields) in enumerate(rows):
        y = 41 - r * 10.5
        ax.text(1, y + 3.5, label, fontsize=9, fontweight="bold",
                family="monospace", va="center")
        x = 31
        total = sum(w for _, w in fields)
        for name, w in fields:
            ww = w * 69 / total
            ax.add_patch(FancyBboxPatch(
                (x + 0.25, y), ww - 0.5, 7,
                boxstyle="round,pad=0,rounding_size=1.1",
                facecolor=field_colour[name], edgecolor="none"))
            ax.text(x + ww / 2, y + 3.5, name, ha="center",
                    va="center", fontsize=7.5, color=INK)
            x += ww
    ax.text(31, 50.5, "31", fontsize=8, ha="center")
    ax.text(65.5, 50.5, "bit position", fontsize=8, ha="center")
    ax.text(100, 50.5, "0", fontsize=8, ha="center")
    ax.text(51, 2.5, "Four of the six formats. Register fields keep "
            "their positions where present — decode stays simple.",
            ha="center", fontsize=9)
    save(fig, "riscv-formats")


def stack():
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    ax.set_xlim(0, 102); ax.set_ylim(-4, 60); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("The stack: subroutines remember where they came from",
                 fontweight="bold", fontsize=12.5, pad=12)
    cells = [("return address", ORANGE), ("saved registers", PALE_BLUE),
             ("local variables", TAN), ("return address", ORANGE),
             ("saved registers", PALE_BLUE), ("local variables", TAN),
             ("…free…", "#EDEDED")]
    for i, (label, fc) in enumerate(cells):
        y = 45 - i * 6.8
        ax.add_patch(FancyBboxPatch(
            (36, y), 30, 6,
            boxstyle="round,pad=0,rounding_size=1.4",
            facecolor=fc, edgecolor="none"))
        ax.text(51, y + 3, label, ha="center", va="center",
                fontsize=9, color=INK)
    ax.text(51, 53.5, "high addresses", ha="center", fontsize=8.5)
    ax.text(51, 2.6, "low addresses — stack grows down",
            ha="center", fontsize=8.5)
    # Frame brackets on the left: rounded orthogonal elbows.
    for top, bottom, label in [(51, 31.4, "main() called\nmeasure()"),
                               (30.6, 11, "measure() called\nread_sensor()")]:
        mid = (top + bottom) / 2
        ax.plot([33, 30, 30, 33], [top, top, bottom, bottom],
                color=LINE, lw=2.6, solid_capstyle="round",
                solid_joinstyle="round")
        ax.text(27, mid, label, ha="right", va="center", fontsize=9)
    # SP pointer into the lowest occupied cell.
    route(ax, [(82, 14), (66.6, 14)], color=ADDRESS)
    ax.text(84, 14, "SP →\ntop of stack", fontsize=9, va="center")
    ax.text(51, -1.6, "CALL pushes the return address; RET pops it back "
            "into the PC. Nesting is just more pushes.",
            ha="center", fontsize=9)
    save(fig, "stack")


if __name__ == "__main__":
    datapath()
    cycle()
    formats()
    stack()
