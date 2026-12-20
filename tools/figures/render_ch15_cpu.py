#!/usr/bin/env python3
"""Render Chapter 15 (CPU architecture) figures.

Diagrams, not schematics: datapath block diagram, fetch-decode-execute
cycle, RISC-V instruction format strip, stack diagram. No .kicad_sch
sources: nothing here is a circuit to build.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch15-cpu-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def box(ax, x, y, w, h, label, sub="", fs=10, fc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15",
                                facecolor=fc, edgecolor="black", lw=1.4))
    ax.text(x + w / 2, y + h / 2 + (1.2 if sub else 0), label,
            ha="center", va="center", fontsize=fs, fontweight="bold")
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.7, sub, ha="center",
                va="center", fontsize=8.5)


def arrow(ax, p1, p2, label="", rad=0.0, fs=8.5, lx=0, ly=1.2):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="->",
                                 mutation_scale=13, lw=1.4, color="black",
                                 connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text((p1[0] + p2[0]) / 2 + lx, (p1[1] + p2[1]) / 2 + ly,
                label, ha="center", fontsize=fs)


def datapath():
    fig, ax = plt.subplots(figsize=(8.5, 5.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 64); ax.axis("off")
    ax.set_title("A CPU is a datapath plus control",
                 fontweight="bold", fontsize=12)
    box(ax, 2, 24, 18, 16, "Memory", "instructions\n+ data")
    box(ax, 30, 46, 16, 10, "PC", "program counter")
    box(ax, 30, 32, 16, 10, "IR", "instruction reg.")
    box(ax, 30, 8, 16, 14, "Control", "decode +\nsequencing", fc="#eeeeee")
    box(ax, 56, 36, 18, 14, "Register file", "workbench regs")
    box(ax, 56, 14, 18, 12, "ALU", "Chapter 8, grown up")
    box(ax, 82, 36, 16, 14, "Flags", "zero, carry,\nsign, overflow")
    arrow(ax, (20, 36), (30, 37), "fetch")
    arrow(ax, (30, 50), (20, 41), "address", rad=0.18, lx=-3, ly=2)
    arrow(ax, (38, 32), (38, 22.5), "opcode", lx=4.5, ly=0)
    arrow(ax, (46, 15), (56, 18), "operation", ly=1.6)
    arrow(ax, (68, 36), (68, 26.5), "operands", lx=7, ly=0)
    arrow(ax, (74, 22), (82, 40), "result flags", rad=-0.2, lx=3)
    arrow(ax, (58, 26), (58, 36), "write\nback", lx=4, ly=0)
    arrow(ax, (56, 15), (20, 27), "load / store\n(data)", rad=0.12, lx=-6, ly=-4)
    arrow(ax, (46, 12), (34, 45.5), "PC+4 or\nbranch target", rad=-0.25, lx=-7, ly=0)
    ax.text(50, 2.5, "Generic datapath. RISC-V omits the flags box; "
            "the ATmega has flags and fewer registers.",
            ha="center", fontsize=9)
    save(fig, "datapath")


def cycle():
    fig, ax = plt.subplots(figsize=(8.5, 3.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 40); ax.axis("off")
    ax.set_title("The instruction cycle: fetch, decode, execute, repeat",
                 fontweight="bold", fontsize=12)
    steps = [("FETCH", "memory[PC] → IR\nPC ← PC + 4"),
             ("DECODE", "opcode →\ncontrol signals"),
             ("EXECUTE", "ALU / memory /\nbranch"),
             ("WRITE BACK", "result →\nregister file")]
    for i, (t, s) in enumerate(steps):
        box(ax, 3 + i * 24.5, 14, 20, 14, t, s, fs=10)
        if i < 3:
            arrow(ax, (23.5 + i * 24.5, 21), (26.5 + i * 24.5, 21))
    ax.plot([86, 86, 13], [14, 8, 8], color="black", lw=1.4)
    arrow(ax, (13, 8), (13, 13.5), "")
    ax.text(50, 3.5, "…and again, billions of times a second. "
            "A branch is just execute writing a new PC.",
            ha="center", fontsize=9)
    save(fig, "instruction-cycle")


def formats():
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 54); ax.axis("off")
    ax.set_title("RV32I instruction formats: same 32 bits, few shapes",
                 fontweight="bold", fontsize=12)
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
    shades = ["#dddddd", "#f2f2f2", "#e8e8e8", "#fafafa", "#e2e2e2",
              "#cccccc"]
    for r, (label, fields) in enumerate(rows):
        y = 40 - r * 10
        ax.text(1, y + 3, label, fontsize=9, fontweight="bold",
                family="monospace", va="center")
        x = 30
        total = sum(w for _, w in fields)
        for i, (name, w) in enumerate(fields):
            ww = w * 68 / total
            ax.add_patch(Rectangle((x, y), ww, 6.5, facecolor=shades[i],
                                   edgecolor="black", lw=1.1))
            ax.text(x + ww / 2, y + 3.25, name, ha="center",
                    va="center", fontsize=7.5)
            x += ww
    ax.text(30, 47.5, "31", fontsize=8, ha="center")
    ax.text(64, 47.5, "bit position", fontsize=8, ha="center")
    ax.text(98, 47.5, "0", fontsize=8, ha="center")
    ax.text(50, 1.5, "Four of the six formats. Register fields keep their "
            "positions where present — decode stays simple.",
            ha="center", fontsize=9)
    save(fig, "riscv-formats")


def stack():
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")
    ax.set_title("The stack: subroutines remember where they came from",
                 fontweight="bold", fontsize=12)
    cells = [("return address", "#cccccc"), ("saved registers", "#e8e8e8"),
             ("local variables", "#f2f2f2"), ("return address", "#cccccc"),
             ("saved registers", "#e8e8e8"), ("local variables", "#f2f2f2"), ("…free…", "white")]
    for i, (label, fc) in enumerate(cells):
        y = 42 - i * 7
        ax.add_patch(Rectangle((34, y), 32, 6.5, facecolor=fc,
                               edgecolor="black", lw=1.2))
        ax.text(50, y + 3.25, label, ha="center", va="center", fontsize=9)
    ax.text(50, 50.5, "high addresses", ha="center", fontsize=8.5)
    ax.text(50, 4.5, "low addresses — stack grows down", ha="center", fontsize=8.5)
    arrow(ax, (80, 10), (67, 10), "")
    ax.text(81, 10, "SP →\ntop of stack", fontsize=9, va="center")
    ax.text(17, 38, "main() called\nmeasure()", ha="center", fontsize=9)
    ax.text(17, 17, "measure() called\nread_sensor()", ha="center",
            fontsize=9)
    ax.text(50, 1.5, "CALL pushes the return address; RET pops it back "
            "into the PC. Nesting is just more pushes.",
            ha="center", fontsize=9)
    save(fig, "stack")


if __name__ == "__main__":
    datapath()
    cycle()
    formats()
    stack()
