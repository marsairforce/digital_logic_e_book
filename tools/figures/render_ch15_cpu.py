#!/usr/bin/env python3
"""Render Chapter 15 (CPU architecture) figures.

Diagrams, not schematics: datapath block diagram, fetch-decode-execute
cycle, RISC-V instruction format strip, stack diagram. No .kicad_sch
sources: nothing here is a circuit to build.

House style (Travis, 2026-12-20) lives in blockstyle.py, shared with
the other chapters' block diagrams: rounded-corner coloured blocks,
orthogonal routing with rounded bends, bus colour code.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from blockstyle import (ADDRESS, BLUE, CONTROL, DATA, INK, LAVENDER,
                        LINE, ORANGE, PALE_BLUE, PEACH, TAN, block, route)

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch15-cpu-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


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


def family_tree():
    fig, ax = plt.subplots(figsize=(8.8, 6.4))
    ax.set_xlim(0, 102); ax.set_ylim(-4, 72); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("A short CPU family tree: how we got to RISC-V",
                 fontweight="bold", fontsize=12.5, pad=14)
    rows = [
        ("1944–45", "Harvard Mark I (tape) · von Neumann stored program",
         "two answers to: where does the program live?", LAVENDER),
        ("1971–74", "Intel 4004 · 8008 → 8080 · Motorola 6800",
         "the CPU shrinks onto one chip", BLUE),
        ("1975–76", "MOS 6502 · Zilog Z80",
         "cheap enough for home computers", PALE_BLUE),
        ("1978–79", "Intel 8086 (x86) · Motorola 68000",
         "16-bit era; compatibility becomes destiny", TAN),
        ("1980–87", "Berkeley RISC · Stanford MIPS · ARM · SPARC",
         "the RISC reaction: simple, fast, compiler-fed", ORANGE),
        ("1991–2001", "PowerPC · Itanium (recognition)",
         "complexity finds new homes", PEACH),
        ("2010", "RISC-V",
         "the open clean sheet this book builds with", LAVENDER),
    ]
    # Vertical spine in the left gutter; each era is a rounded block
    # tapped off it orthogonally. No line crosses a block.
    ax.plot([14, 14], [4, 66], color=LINE, lw=2.6,
            solid_capstyle="round", zorder=1)
    for i, (years, title, sub, fc) in enumerate(rows):
        y = 60 - i * 9.2
        ax.text(12.5, y + 3.4, years, ha="right", va="center",
                fontsize=9, fontweight="bold", color=INK)
        route(ax, [(14, y + 3.4), (19.4, y + 3.4)], color=LINE)
        block(ax, 20, y, 78, 6.8, title, sub, fs=9.5, fc=fc)
    ax.text(51, -2.2, "Dates mark each era's opening moves; every family here "
            "still has descendants or lessons in service.",
            ha="center", fontsize=9)
    save(fig, "family-tree")


if __name__ == "__main__":
    datapath()
    family_tree()
    cycle()
    formats()
    stack()
