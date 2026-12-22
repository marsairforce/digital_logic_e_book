#!/usr/bin/env python3
"""Appendix H figures: RISC-V computer on an FPGA.

House block style (blockstyle.py): rounded blocks, orthogonal
routing, bus colour code cyan address / green data / orange
control, labels naming buses so B&W print still reads.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import blockstyle as bs


def save(fig, name):
    fig.tight_layout(pad=0.2)
    fig.savefig(f"images/{name}.svg", bbox_inches="tight")
    fig.savefig(f"images/{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote images/{name}.svg/.png")


# --- 1. System block diagram -------------------------------------------
fig, ax = plt.subplots(figsize=(9.6, 5.2))
ax.set_xlim(0, 100)
ax.set_ylim(0, 54)
ax.set_aspect("equal")
ax.axis("off")

bs.block(ax, 2, 40, 24, 11, "RV32I SOFT CORE", "PicoRV32 class\nChapter 15 CPU, in fabric", fc=bs.ORANGE)
bs.block(ax, 2, 24, 24, 11, "BOOT ROM", "block RAM, in bitstream\nmonitor + loader", fc=bs.TAN)
bs.block(ax, 2, 8, 24, 11, "SDRAM 32 MB", "via SDRAM controller\nprogram + data + heap", fc=bs.PALE_BLUE)

# Bus spine: three coloured lines in a gutter.
for x, colour, lab in ((32, bs.ADDRESS, "address"), (35, bs.DATA, "data"),
                       (38, bs.CONTROL, "control")):
    bs.route(ax, [(x, 4), (x, 51)], color=colour, arrow=False, lw=3.0)
    ax.text(x, 52.6, lab, ha="center", va="center", fontsize=8, rotation=90,
            color=colour, fontweight="bold")
for y in (45.5, 29.5, 13.5):
    bs.route(ax, [(26, y), (44, y)], arrow=False)  # stub taps all 3 spines

bs.block(ax, 44, 42, 24, 9, "VGA TEXT", "80 x 30 characters\nfont + character RAM", fc=bs.LAVENDER)
bs.block(ax, 44, 31, 24, 9, "UART", "console first\nChapter 14 serial", fc=bs.BLUE)
bs.block(ax, 44, 20, 24, 9, "PS/2 KEYBOARD", "two wires, 5 V\nlevel-shifted", fc=bs.BLUE)
bs.block(ax, 44, 9, 24, 9, "SPI + microSD", "FatFs in software\nthe disk drive", fc=bs.PALE_BLUE)
bs.block(ax, 44, 0.5, 24, 7, "AUDIO PWM", "RC filter, Chapter 18", fc=bs.PEACH)
for y in (46.5, 35.5, 24.5, 13.5, 4):
    bs.route(ax, [(32, y), (44, y)], arrow=False)  # tap address+data+control

bs.block(ax, 76, 42, 22, 9, "MONITOR", "VGA cable\nresistor DAC", fc=bs.TAN)
bs.block(ax, 76, 31, 22, 9, "TERMINAL", "USB-serial adapter", fc=bs.TAN)
bs.block(ax, 76, 20, 22, 9, "KEYBOARD", "the home-computer feel", fc=bs.TAN)
bs.block(ax, 76, 9, 22, 9, "microSD CARD", "programs, files", fc=bs.TAN)
bs.block(ax, 76, 0.5, 22, 7, "SPEAKER", "small amp, Ch. 4", fc=bs.TAN)
for y in (46.5, 35.5, 13.5, 4):
    bs.route(ax, [(68, y), (76, y)])
bs.route(ax, [(76, 24.5), (68, 24.5)])  # keyboard is an input

save(fig, "app-h-riscv-system")

# --- 2. Memory map ------------------------------------------------------
fig, ax = plt.subplots(figsize=(9.6, 4.6))
ax.set_xlim(0, 100)
ax.set_ylim(0, 48)
ax.set_aspect("equal")
ax.axis("off")

rows = [
    ("0x0000_0000", "BOOT ROM 16 KB", "block RAM; reset lands here", bs.TAN),
    ("0x0001_0000", "FAST RAM 16 KB", "block RAM; stack, data", bs.PALE_BLUE),
    ("0x4000_0000", "PERIPHERALS", "UART, VGA, PS/2, SPI, audio, timer", bs.LAVENDER),
    ("0x8000_0000", "SDRAM 32 MB", "programs loaded from microSD", bs.BLUE),
]
y = 38
for addr, name, sub, fc in rows:
    ax.text(2, y + 4, addr, ha="left", va="center", fontsize=10,
            fontfamily="monospace", fontweight="bold", color=bs.INK)
    bs.block(ax, 26, y, 42, 8, name, sub, fc=fc)
    y -= 10
ax.text(72, 42, "memory-mapped I/O:\na peripheral is just\nan address the CPU\nreads and writes\n(Chapter 15)", ha="left",
        va="center", fontsize=9.5, color=bs.INK)
ax.text(72, 16, "addresses are a design\nchoice, not a standard:\nthe linker script and\nthe hardware must agree", ha="left",
        va="center", fontsize=9.5, color=bs.INK)
save(fig, "app-h-riscv-memory-map")

# --- 3. Staged roadmap ---------------------------------------------------
fig, ax = plt.subplots(figsize=(9.6, 2.8))
ax.set_xlim(0, 100)
ax.set_ylim(0, 38)
ax.set_aspect("equal")
ax.axis("off")

stages = [
    ("1 UART", "core + ROM\nhello, world", bs.PEACH),
    ("2 VGA TEXT", "80 x 30\nown screen", bs.LAVENDER),
    ("3 KEYBOARD", "PS/2 in\ntype at it", bs.BLUE),
    ("4 SDRAM", "controller\nrefresh, arbitrate", bs.PALE_BLUE),
    ("5 SD+MONITOR", "FatFs load\nREADY prompt", bs.TAN),
    ("6 SOUND+GFX", "PWM audio\npixels, sprites", bs.ORANGE),
]
x = 1
for name, sub, fc in stages:
    bs.block(ax, x, 16, 15, 14, name, sub, fs=9, fc=fc)
    if x > 1:
        bs.route(ax, [(x - 1.4, 23), (x, 23)])
    x += 16.4
ax.text(50, 8, "each stage is a working computer; stop anywhere and it still boots",
        ha="center", va="center", fontsize=10, color=bs.INK)
ax.text(50, 33.5, "build order: console before screen, screen before storage, storage before language",
        ha="center", va="center", fontsize=10, color=bs.INK)
save(fig, "app-h-riscv-roadmap")
