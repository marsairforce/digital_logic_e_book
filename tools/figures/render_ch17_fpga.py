#!/usr/bin/env python3
"""Render Chapter 17 (FPGA bench board) figures.

Diagrams, not schematics: board block diagram, design flow, blink
waveform. No .kicad_sch sources: nothing here is a circuit to build;
the board is bought, the circuit is described.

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
from blockstyle import (ADDRESS, BLUE, CONTROL, DATA, INK, LAVENDER,
                        LINE, ORANGE, PALE_BLUE, PEACH, TAN, block, route)

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch17-fpga-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def board():
    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    ax.set_xlim(0, 112); ax.set_ylim(0, 64); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("The DE0-Nano board: what talks to what",
                 fontweight="bold", fontsize=12.5, pad=12)

    block(ax, 34, 22, 44, 20, "Cyclone IV EP4CE22 FPGA", "22,320 logic elements - your circuit",
          fc=ORANGE)
    block(ax, 2, 46, 30, 13, "mini-USB", "power + programming", fc=PALE_BLUE)
    block(ax, 2, 22, 30, 13, "USB-Blaster", "built-in programmer (no UART)", fc=BLUE)
    block(ax, 2, 2, 30, 13, "50 MHz oscillator", "CLOCK_50 - the heartbeat",
          fc=TAN)
    block(ax, 80, 46, 30, 13, "EPCS config flash", "bitstream lives here",
          fc=LAVENDER)
    block(ax, 80, 22, 30, 13, "LEDs, switches, buttons", "8 + 4 + 2, onboard",
          fc=PEACH)
    block(ax, 80, 2, 30, 13, "GPIO headers", "2x 40-pin, future peripherals",
          fc=PALE_BLUE)

    route(ax, [(17, 46), (17, 35)], color=LINE)
    route(ax, [(32, 28.5), (34, 28.5)], color=DATA)
    ax.text(33, 44.5, "program", ha="center", fontsize=8.5, color=INK)
    route(ax, [(32, 8.5), (56, 8.5), (56, 22)], "CLK", 44, 11,
          color=CONTROL)
    route(ax, [(95, 46), (95, 38), (78, 38)], "at power-up", 86.5, 41,
          color=ADDRESS)
    route(ax, [(78, 28.5), (80, 28.5)], color=DATA)
    route(ax, [(66, 22), (66, 8.5), (80, 8.5)], color=DATA)
    save(fig, "board")


def flow():
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    ax.set_xlim(0, 112); ax.set_ylim(0, 54); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("From Verilog to blinking LED: the design flow",
                 fontweight="bold", fontsize=12.5, pad=12)

    block(ax, 2, 32, 24, 14, "Verilog", "blink.v - you write", fc=PEACH)
    block(ax, 31, 32, 24, 14, "Quartus synthesis", "what", fc=BLUE)
    block(ax, 60, 32, 24, 14, "Quartus fitter", "place + route: where", fc=LAVENDER)
    block(ax, 89, 32, 21, 14, ".sof file", "compiled design", fc=TAN)
    block(ax, 89, 6, 21, 14, "Programmer", "USB-Blaster loads it", fc=ORANGE)
    block(ax, 60, 6, 24, 14, "constraints", "de0_nano.qsf pins", fc=PALE_BLUE)
    block(ax, 31, 6, 24, 14, "simulation", "iverilog testbench", fc=PALE_BLUE)
    block(ax, 2, 6, 24, 14, "the board", "LED blinks", fc=PEACH)

    route(ax, [(26, 39), (31, 39)], color=DATA)
    route(ax, [(55, 39), (60, 39)], "netlist", 57.5, 42, color=DATA)
    route(ax, [(84, 39), (89, 39)], color=DATA)
    route(ax, [(99.5, 32), (99.5, 20)], color=CONTROL)
    route(ax, [(72, 20), (72, 32)], "pins", 75.5, 26, color=CONTROL)
    route(ax, [(14, 32), (14, 26), (43, 26), (43, 20)],
          "check before building", 28.5, 28.5, color=LINE)
    route(ax, [(99.5, 6), (99.5, 2.5), (14, 2.5), (14, 6)], "USB", 57.5, 4.2, color=DATA)
    save(fig, "flow")


def blink():
    fig, ax = plt.subplots(figsize=(9.2, 4.2))
    # Counter counts 0..24,999,999 then toggles: shown compressed.
    t = [0, 0.5, 0.5, 1.0, 1.0, 1.5, 1.5, 2.0]
    led = [0, 0, 1, 1, 0, 0, 1, 1]
    ax.plot(t, led, color=DATA, lw=2.6, solid_joinstyle="round")
    ax.set_ylim(-0.35, 1.45)
    ax.set_xlim(0, 2.0)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["off", "on"])
    ax.set_xlabel("seconds (50 MHz clock, toggle every 25,000,000 cycles)")
    ax.set_title("Blink: half a second on, half a second off",
                 fontweight="bold", fontsize=12.5, pad=10)
    for x in (0.5, 1.0, 1.5):
        ax.axvline(x, color=LINE, lw=0.8, ls="--", alpha=0.55)
        ax.text(x, 1.28, "counter\nreaches\n24,999,999", ha="center",
                va="center", fontsize=8, color=INK)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "blink")


if __name__ == "__main__":
    board()
    flow()
    blink()
