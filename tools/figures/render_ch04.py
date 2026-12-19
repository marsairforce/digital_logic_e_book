#!/usr/bin/env python3
"""Render Chapter 4 figures: 74-family timeline, BSS138 I2C shifter,
SPI single-gate shifters.

The two schematic figures draw the same circuits/layout as
build_ch04.py (matplotlib, no KiCad needed). Coordinates reuse the
schematic sheet coordinates (y up). The timeline is a chart, not a
schematic, so it uses plain data coordinates.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from render_ch01 import line, zigzag_v, gnd, nmos, nmos_circled, label, LW
from render_ch03 import vcc_lbl, vcc_lbl_l, port, port_r, dot, save

OUT = str(Path(__file__).resolve().parents[2] / "images")


def buffer(ax, x, y):
    """3-state buffer triangle: input left, output right, OE bottom-left,
    VCC top, GND bottom. Pin tips at (x-3.81, y), (x+3.81, y),
    (x-1.27, y-3.81), (x, y+3.81), (x, y-3.81)."""
    ax.add_patch(Polygon([[x - 2.54, y + 2.54], [x - 2.54, y - 2.54],
                          [x + 2.54, y]], closed=True, fill=False,
                         lw=LW, zorder=3))
    line(ax, [x - 3.81, x - 2.54], [y, y])                 # input stub
    line(ax, [x + 2.54, x + 3.81], [y, y])                 # output stub
    line(ax, [x - 1.27, x - 1.27], [y - 1.905, y - 3.81])  # OE stub
    line(ax, [x, x], [y + 1.27, y + 3.81])                 # VCC stub
    line(ax, [x, x], [y - 1.27, y - 3.81])                 # GND stub
    ax.text(x - 4.6, y + 3.4, "A", fontsize=9, ha="center")
    ax.text(x + 4.6, y + 3.4, "Y", fontsize=9, ha="center")
    ax.text(x - 3.6, y - 4.6, "OE", fontsize=9, ha="center")


def timeline():
    fig, ax = plt.subplots(figsize=(13.5, 5.0))
    ax.axis("off")
    x0, x1 = 1964, 1998
    yb, yc = 1.0, -1.0          # bipolar line / CMOS line

    # decade gridlines (light) spanning the gap between the two era
    # lines, with year numbers under the CMOS line
    for yr in (1970, 1980, 1990):
        ax.plot([yr, yr], [-1.4, 1.4], color="#cccccc", lw=0.8, zorder=1)
        ax.text(yr, -3.55, str(yr), fontsize=10, ha="center",
                color="#666666")

    # the two era lines
    line(ax, [x0, x1], [yb, yb])
    line(ax, [x0, x1], [yc, yc])
    ax.text(1963.4, yb, "BIPOLAR", fontsize=11, ha="right",
            va="center", fontweight="bold")
    ax.text(1963.4, yc, "CMOS", fontsize=11, ha="right", va="center",
            fontweight="bold")

    def tick(x, y, up, name, year, level):
        """One tick: mark on the line, label at staggered height.
        level 0 = close to the line, 1 = further out. The marker is
        plotted in points (not data units) so it stays round."""
        off = 0.62 if level == 0 else 1.32
        s = 1 if up else -1
        line(ax, [x, x], [y, y + s * 0.32])
        ax.plot([x], [y], marker="o", markersize=5, color="black",
                zorder=5)
        ly = y + s * off
        ax.text(x, ly + s * 0.22, name, fontsize=10.5, ha="center",
                fontweight="bold")
        ax.text(x, ly - s * 0.22, year, fontsize=10, ha="center")

    # bipolar above the line: 1966, 1967 (paired H/L), 1969, 1971,
    # 1978, 1980, 1982
    tick(1966, yb, True, "74", "1966", 0)
    tick(1967, yb, True, "74H / 74L", "1967", 1)
    tick(1969, yb, True, "74S", "1969", 0)
    tick(1971, yb, True, "74LS", "1971", 1)
    tick(1978, yb, True, "74F", "1978", 0)
    tick(1980, yb, True, "74ALS", "1980", 1)
    tick(1982, yb, True, "74AS", "1982", 0)
    # CMOS below the line: 1982, 1983, 1985, 1992, 1993, 1995
    tick(1982, yc, False, "74HC†", "1982", 0)
    tick(1983, yc, False, "74HCT", "1983", 1)
    tick(1985, yc, False, "74AC†", "1985", 0)
    tick(1992, yc, False, "74VHC†", "1992", 1)
    tick(1993, yc, False, "74LVC", "1993", 0)
    # 1995: two stacked entries — AHC, and the AHCT/VHCT pair
    x = 1995
    line(ax, [x, x], [yc, yc - 0.32])
    ax.plot([x], [yc], marker="o", markersize=5, color="black", zorder=5)
    ax.text(x, -2.02, "74AHC", fontsize=10.5, ha="center",
            fontweight="bold")
    ax.text(x, -2.38, "1995", fontsize=10, ha="center")
    ax.text(x, -2.92, "74AHCT† / 74VHCT ?", fontsize=10.5, ha="center",
            fontweight="bold")
    ax.text(x, -3.28, "1995", fontsize=10, ha="center")

    ax.text(1964, -3.85, "† see the footnotes in the text      ? 74VHCT is c. 1995 — the least certain year on the line",
            fontsize=9.5, style="italic")
    ax.set_title("The 74 families, 1966–1995 — one tick per family",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(1961.5, 1999.5)
    ax.set_ylim(-3.9, 3.9)
    fig.tight_layout()
    save(fig, "ch04-timeline")


def bss138_i2c():
    # Coordinates mirror build_ch04.bss138_i2c(); see the layout
    # notes there (port/pull-up spread, output port stub).
    # wide, short figure: the old 8.2x6.4 canvas left the circuit
    # small in a sea of white with labels crowding the circle
    fig, ax = plt.subplots(figsize=(11.0, 4.9))
    ax.set_aspect("equal"); ax.axis("off")
    # gate -> 3.3 V
    line(ax, [46.19, 44.0], [40.0, 40.0])
    line(ax, [44.0, 44.0], [40.0, 47.46])
    # Buses run clear of Q1's circle (35.45..44.55): low bus at
    # y=34.7, high bus at y=45.3, source/drain dropping/rising to
    # them, so both junctions sit outside the circle instead of
    # the buses touching its bottom/top.
    # low-side bus (3.3 V side)
    line(ax, [19.81, 32.0], [34.7, 34.7])
    line(ax, [32.0, 51.905], [34.7, 34.7])
    line(ax, [51.905, 51.905], [36.19, 34.7])
    # low-side pull-up R2 -> 3.3 V
    line(ax, [32.0, 32.0], [38.73, 34.7])
    line(ax, [32.0, 32.0], [43.81, 46.81])
    # high-side bus (5 V side)
    line(ax, [51.905, 51.905], [43.81, 45.3])
    line(ax, [51.905, 78.0], [45.3, 45.3])
    line(ax, [78.0, 88.19], [45.3, 45.3])
    # high-side pull-up R1 -> 5 V
    line(ax, [78.0, 78.0], [46.35, 45.3])
    line(ax, [78.0, 78.0], [51.43, 54.43])

    vcc_lbl(ax, 44.0, 47.46, "+3.3 V")
    vcc_lbl_l(ax, 32.0, 46.81, "+3.3 V")
    vcc_lbl(ax, 78.0, 54.43, "+5 V")
    zigzag_v(ax, 32.0, 43.81, 38.73)
    label(ax, 32.0, 41.27, "R2", "10 kΩ", dx=2.2)
    zigzag_v(ax, 78.0, 51.43, 46.35)
    label(ax, 78.0, 48.89, "R1", "10 kΩ", dx=-11.5)
    nmos_circled(ax, 50.0, 40.0, pin_labels=False)
    # pin letters placed clear of the circle and the bus wires
    ax.text(42.3, 41.8, "G", fontsize=9, ha="center")
    ax.text(54.6, 43.2, "D", fontsize=9, ha="center")
    ax.text(54.6, 36.8, "S", fontsize=9, ha="center")
    label(ax, 58.0, 40.0, "Q1", "BSS138", dx=0, dy=0.4)
    dot(ax, 51.905, 34.7); dot(ax, 32.0, 34.7)
    dot(ax, 51.905, 45.3); dot(ax, 78.0, 45.3)
    port(ax, 16.0, 34.7, "SDA_3V3")
    line(ax, [17.27, 19.81], [34.7, 34.7])
    port_r(ax, 92.0, 45.3, "SDA_5V")
    ax.text(8, 29.5, "Q1 — gate to the low supply (3.3 V)      R1, R2 — 10 kΩ pull-ups (100 kHz); 3.3 kΩ / 4.7 kΩ for 400 kHz      SCL is an identical second channel",
            fontsize=9.5, style="italic")
    ax.set_title("One channel of the BSS138 bidirectional I2C level shifter",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(4, 102); ax.set_ylim(28, 60)
    fig.tight_layout()
    save(fig, "ch04-bss138-i2c")

def spi_shifters():
    fig, ax = plt.subplots(figsize=(11.6, 6.4))
    ax.set_aspect("equal"); ax.axis("off")
    # up channel: MOSI 3.3 V -> 5 V
    line(ax, [29.27, 36.19], [44.0, 44.0])
    line(ax, [43.81, 55.81], [44.0, 44.0])
    line(ax, [40.0, 40.0], [47.81, 49.46])
    line(ax, [40.0, 40.0], [40.19, 37.0])
    line(ax, [40.0, 40.0], [37.0, 34.54])
    line(ax, [38.73, 38.73], [40.19, 37.0])
    line(ax, [38.73, 40.0], [37.0, 37.0])
    # down channel: MISO 5 V -> 3.3 V
    line(ax, [89.27, 96.19], [44.0, 44.0])
    line(ax, [103.81, 115.81], [44.0, 44.0])
    line(ax, [100.0, 100.0], [47.81, 49.46])
    line(ax, [100.0, 100.0], [40.19, 37.0])
    line(ax, [100.0, 100.0], [37.0, 34.54])
    line(ax, [98.73, 98.73], [40.19, 37.0])
    line(ax, [98.73, 100.0], [37.0, 37.0])

    vcc_lbl(ax, 40.0, 49.46, "+5 V")
    vcc_lbl(ax, 100.0, 49.46, "+3.3 V")
    gnd(ax, 40.0, 34.54)
    gnd(ax, 100.0, 34.54)
    buffer(ax, 40.0, 44.0)
    label(ax, 40.0, 44.0, "U1", "SN74AHCT1G125", dx=7, dy=-5)
    buffer(ax, 100.0, 44.0)
    label(ax, 100.0, 44.0, "U2", "SN74LVC1G125", dx=7, dy=-5)
    dot(ax, 40.0, 37.0); dot(ax, 100.0, 37.0)
    port(ax, 28.0, 44.0, "MOSI_3V3")
    port(ax, 52.0, 44.0, "MOSI_5V")
    port(ax, 88.0, 44.0, "MISO_5V")
    port(ax, 112.0, 44.0, "MISO_3V3")
    ax.text(14, 26.0, "U1 — AHCT up-shift (SCLK and CS use the same circuit)      U2 — LVC down-shift      OE is active-LOW: both tied to GND",
            fontsize=9.5, style="italic")
    ax.set_title("Single-gate SPI shifters: AHCT up, LVC down",
                 fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(14, 126); ax.set_ylim(24, 60)
    fig.tight_layout()
    save(fig, "ch04-spi-shifters")


if __name__ == "__main__":
    timeline()
    bss138_i2c()
    spi_shifters()
