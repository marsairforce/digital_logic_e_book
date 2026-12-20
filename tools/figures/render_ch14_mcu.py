#!/usr/bin/env python3
"""Render Chapter 14 (microcontrollers) figures.

Diagrams, not schematics: MCU block diagram, GPIO pin structure
(circled MOSFETs in the book's house style), PWM waveforms, and
I2C/SPI timing. No .kicad_sch sources: nothing here is a circuit
to build, the bench builds reuse parts/wiring from earlier chapters.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Circle, Polygon
from blockstyle import (BLUE, DATA, LAVENDER, LINE, ORANGE, PALE_BLUE,
                        PEACH, TAN, block, route)
from render_ch02 import mosfet_circled

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch14-mcu-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def box(ax, x, y, w, h, label, sub="", fs=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15",
                                facecolor="white", edgecolor="black", lw=1.4))
    ax.text(x + w / 2, y + h / 2 + (1.1 if sub else 0), label,
            ha="center", va="center", fontsize=fs, fontweight="bold")
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.5, sub, ha="center",
                va="center", fontsize=8.5)


def block_diagram():
    # Block diagram in the shared house style (blockstyle.py).
    # Bus colours carry meaning: the data bus is green per the
    # book's bus colour code (named in Chapter 15; the in-figure
    # label here already says "data bus"). The program bus stays
    # neutral: it carries instructions and their addresses, so it
    # is neither purely address nor purely data. Memories are the
    # warm fills, the CPU blue, peripherals lavender/pale blue.
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 62); ax.axis("off")
    ax.set_title("Inside a microcontroller: a whole computer on one chip",
                 fontweight="bold", fontsize=12)
    chip_bg = "#F7F4EE"
    ax.add_patch(FancyBboxPatch(
        (4, 6), 92, 48, boxstyle="round,pad=0,rounding_size=2.5",
        facecolor=chip_bg, edgecolor=LINE, lw=1.6))
    ax.text(50, 51, "ATmega328P", ha="center", fontsize=11,
            fontweight="bold")
    block(ax, 38, 34, 24, 12, "CPU", "8-bit AVR core", fc=BLUE)
    block(ax, 6, 34, 24, 12, "Flash 32 KiB", "your program", fc=ORANGE)
    block(ax, 70, 34, 24, 12, "SRAM 2 KiB", "variables", fc=PEACH)
    block(ax, 6, 18, 24, 12, "EEPROM 1 KiB", "settings that persist",
          fc=TAN)
    block(ax, 38, 18, 24, 12, "Timers / PWM", "Chapter 11 in silicon",
          fc=LAVENDER)
    block(ax, 70, 18, 24, 12, "ADC 10-bit", "analog in", fc=PALE_BLUE)
    block(ax, 6, 7.5, 40, 8, "GPIO ports", "pins you control",
          fc=PALE_BLUE)
    block(ax, 54, 7.5, 40, 8, "USART · SPI · I²C (TWI)", "serial buses",
          fc=LAVENDER)
    # Harvard: program bus CPU<->Flash only; data bus CPU<->rest.
    # Buses are bidirectional spines, so no arrowheads.
    route(ax, [(30, 40), (38, 40)], arrow=False)
    ax.text(34, 42.2, "program\nbus", ha="center", fontsize=8.5)
    route(ax, [(62, 40), (70, 40)], color=DATA, arrow=False)
    # data bus spine between the rows, stubs to every data-side block
    route(ax, [(18, 32), (82, 32)], color=DATA, arrow=False,
          label="data bus", lx=34, ly=32, label_bg=chip_bg)
    route(ax, [(18, 30), (18, 32)], color=DATA, lw=2.2, arrow=False)
    route(ax, [(50, 30), (50, 34)], color=DATA, lw=2.2, arrow=False)
    route(ax, [(82, 30), (82, 34)], color=DATA, lw=2.2, arrow=False)
    route(ax, [(26, 16.7), (74, 16.7)], color=DATA, arrow=False)
    route(ax, [(26, 15.5), (26, 18)], color=DATA, lw=2.2, arrow=False)
    route(ax, [(50, 16.7), (50, 18)], color=DATA, lw=2.2, arrow=False)
    route(ax, [(74, 15.5), (74, 18)], color=DATA, lw=2.2, arrow=False)
    ax.text(50, 2.5, "Harvard architecture: program and data memories "
            "are separate, on separate buses",
            ha="center", fontsize=9.5, style="italic")
    save(fig, "block-diagram")


def gpio_pin():
    fig, ax = plt.subplots(figsize=(8.5, 5.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 66); ax.axis("off")
    ax.set_aspect("equal")
    ax.set_title("One GPIO pin, from the inside", fontweight="bold",
                 fontsize=12)
    # rails
    ax.plot([18, 82], [58, 58], color="black", lw=1.6)
    ax.plot([18, 82], [8, 8], color="black", lw=1.6)
    ax.text(14, 58, "+5 V", ha="right", va="center", fontweight="bold")
    ax.text(14, 8, "GND", ha="right", va="center", fontweight="bold")
    # output totem: PMOS source up, NMOS drain up; pin column x=61.9
    mosfet_circled(ax, 60, 46, pmos=True)
    mosfet_circled(ax, 60, 20, pmos=False)
    ax.plot([61.9, 61.9], [50.9, 58], color="black", lw=1.4)
    ax.plot([61.9, 61.9], [8, 15.1], color="black", lw=1.4)
    ax.plot([61.9, 61.9], [24.9, 41.1], color="black", lw=1.4)
    # pin node out to the right
    ax.plot([61.9, 88], [33, 33], color="black", lw=1.6)
    ax.add_patch(Circle((61.9, 33), 0.7, facecolor="black", zorder=5))
    ax.add_patch(Circle((88, 33), 1.6, facecolor="white",
                        edgecolor="black", lw=1.6, zorder=5))
    ax.text(88, 37.5, "pin", ha="center", fontweight="bold")
    ax.text(88, 27.5, "to your\ncircuit", ha="center", fontsize=9)
    # gates driven from control logic
    ax.plot([38, 55.3], [46, 46], color="black", lw=1.2)
    ax.plot([38, 55.3], [20, 20], color="black", lw=1.2)
    box(ax, 8, 14, 30, 38, "control", "direction + data", fs=9.5)
    ax.text(40, 48.2, "P-gate drive", fontsize=8.5)
    ax.text(40, 15.8, "N-gate drive", fontsize=8.5)
    # input sense path back into control
    ax.plot([61.9, 45], [29, 29], color="black", lw=1.0, ls="--")
    ax.plot([45, 45], [29, 33], color="black", lw=1.0, ls="--")
    ax.plot([45, 38], [33, 33], color="black", lw=1.0, ls="--")
    ax.text(46, 30.3, "input sense", fontsize=8.5)
    # pull-up switch (simplified: resistor + switch annotation)
    ax.plot([74, 74], [58, 50], color="black", lw=1.2)
    ax.plot([74, 76.5], [50, 45.5], color="black", lw=1.4)  # switch
    ax.add_patch(Circle((74, 50), 0.55, facecolor="black", zorder=5))
    ax.add_patch(Circle((74, 44), 0.55, facecolor="black", zorder=5))
    # zigzag resistor
    xs = [74, 72.8, 75.2, 72.8, 75.2, 74]
    ys = [44, 42.5, 40.5, 38.5, 36.5, 35]
    ax.plot(xs, ys, color="black", lw=1.2)
    ax.plot([74, 74], [35, 33], color="black", lw=1.2)
    ax.add_patch(Circle((74, 33), 0.7, facecolor="black", zorder=5))
    ax.text(77.5, 44, "switchable\npull-up\n20–50 kΩ", fontsize=9,
            va="center")
    # protection diodes (annotation only, drawn small)
    ax.text(50, 62.5, "PMOS on: pin pulled to +5 V (source)    "
            "NMOS on: pin pulled to GND (sink)    both off: input",
            ha="center", fontsize=9.5, style="italic")
    ax.text(50, 2.5, "Protection diodes to both rails (not shown) are "
            "why pins must stay within −0.5 V … VCC + 0.5 V",
            ha="center", fontsize=9.5, style="italic")
    save(fig, "gpio-pin")


def pwm():
    fig, axes = plt.subplots(3, 1, figsize=(8.5, 4.6), sharex=True)
    fig.suptitle("PWM: duty cycle is the average voltage",
                 fontweight="bold", fontsize=12)
    t = np.linspace(0, 3, 3000)
    for ax, duty in zip(axes, (0.25, 0.5, 0.75)):
        y = ((t % 1.0) < duty).astype(float) * 5
        ax.plot(t, y, color="black", lw=1.6)
        ax.axhline(duty * 5, color="gray", lw=1.2, ls="--")
        ax.set_ylim(-0.6, 5.9); ax.set_yticks([0, 5])
        ax.set_ylabel("volts")
        ax.text(3.04, duty * 5, f"{int(duty*100)}% duty\n"
                f"average {duty*5:.2f} V", va="center", fontsize=9.5)
        ax.grid(alpha=0.25)
    axes[-1].set_xlabel("time (timer periods) — Arduino default: "
                        "490 Hz on D3/D9/D10/D11, 977 Hz on D5/D6")
    fig.tight_layout()
    save(fig, "pwm")


def _wave(ax, segments, y, label):
    """segments: list of (x0, x1, level) drawn as digital waveform."""
    xs, ys = [], []
    for x0, x1, lev in segments:
        xs += [x0, x1]; ys += [y + lev, y + lev]
    ax.plot(xs, ys, color="black", lw=1.6)
    ax.text(-0.4, y + 0.5, label, ha="right", va="center",
            fontweight="bold", fontsize=10)


def i2c_spi_timing():
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 5.2))
    fig.suptitle("Two serial buses, two personalities",
                 fontweight="bold", fontsize=12)
    # I2C: SDA/SCL, START, bits, ACK
    ax = axes[0]; ax.set_xlim(-3.2, 42); ax.set_ylim(-0.6, 4.6)
    ax.axis("off"); ax.set_title("I²C: two wires, open-drain, "
                                "everyone shares", loc="left", fontsize=10.5)
    # SCL: high, then 9 clocks, high
    scl = [(0, 2, 1)]
    x = 2
    for i in range(18):
        scl += [(x, x + 1, 0), (x + 1, x + 2, 1)]; x += 2
    scl += [(x, 41, 1)]
    _wave(ax, scl, 2.6, "SCL")
    # SDA: START (fall while SCL high), data, ACK low, STOP
    bits = [1, 0, 1, 0, 0, 1, 1, 0]  # address + R/W
    data = [0, 1, 1, 0, 0, 0, 0, 1]  # data byte
    sda = [(0, 1, 1), (1, 2, 0)]
    x = 2
    for b in bits:
        sda += [(x, x + 2, b)]; x += 2
    sda += [(x, x + 2, 0)]; x += 2          # ACK
    for b in data:
        sda += [(x, x + 2, b)]; x += 2
    sda += [(x, x + 2, 0), (x + 2, x + 3, 0), (x + 3, 41, 1)]
    _wave(ax, sda, 0.4, "SDA")
    ax.annotate("START", xy=(1, 1.4), xytext=(0.2, 4.15), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1.1))
    ax.annotate("ACK", xy=(19, 0.4), xytext=(17.6, 4.15), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1.1))
    ax.annotate("STOP", xy=(39, 1.4), xytext=(38.2, 4.15), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1.1))
    ax.text(20, -0.55, "address + R/W, then data — receiver pulls "
            "SDA low to acknowledge", ha="center", fontsize=9,
            style="italic")
    # SPI: CS, SCK, MOSI, MISO
    ax = axes[1]; ax.set_xlim(-3.2, 24); ax.set_ylim(-0.6, 9.4)
    ax.axis("off"); ax.set_title("SPI: four wires, push-pull, "
                                "one chip-select per device",
                                loc="left", fontsize=10.5)
    _wave(ax, [(0, 2, 1), (2, 20, 0), (20, 23, 1)], 7.8, "CS")
    sck = [(0, 3, 0)]; x = 3
    for i in range(8):
        sck += [(x, x + 1, 1), (x + 1, x + 2, 0)]; x += 2
    sck += [(x, 23, 0)]
    _wave(ax, sck, 5.6, "SCK")
    mosi = [(0, 2, 0)]; x = 2
    for b in [1, 0, 1, 1, 0, 0, 1, 0]:
        mosi += [(x, x + 2, b)]; x += 2
    mosi += [(x, 23, 0)]
    _wave(ax, mosi, 3.4, "MOSI")
    miso = [(0, 2, 0)]; x = 2
    for b in [0, 1, 0, 0, 1, 1, 0, 1]:
        miso += [(x, x + 2, b)]; x += 2
    miso += [(x, 23, 0)]
    _wave(ax, miso, 1.2, "MISO")
    ax.text(11.5, -0.55, "full duplex: a byte out and a byte in on "
            "the same eight clocks", ha="center", fontsize=9,
            style="italic")
    fig.tight_layout()
    save(fig, "i2c-spi-timing")


if __name__ == "__main__":
    block_diagram()
    gpio_pin()
    pwm()
    i2c_spi_timing()
