#!/usr/bin/env python3
"""Render clean SVG+PNG figures for the Chapter 1 LED driver schematics.

Draws the same circuits/layout as build_ch01.py (matplotlib, no KiCad
needed). Coordinates reuse the schematic sheet coordinates (y up).
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

OUT = str(Path(__file__).resolve().parents[2] / "images")
LW = 1.6


def line(ax, xs, ys):
    ax.plot(xs, ys, color="black", lw=LW, solid_capstyle="round", zorder=2)


def zigzag_v(ax, x, y1, y2):
    """Vertical resistor between y1 (top) and y2 (bottom)."""
    span = y1 - y2
    lead = span * 0.18
    body = span - 2 * lead
    pts = [(x, y1), (x, y1 - lead)]
    n = 6
    for i in range(1, n):
        pts.append((x + (0.9 if i % 2 else -0.9), y1 - lead - body * i / n))
    pts += [(x, y2 + lead), (x, y2)]
    xs, ys = zip(*pts)
    line(ax, xs, ys)


def zigzag_h(ax, y, x1, x2):
    span = x2 - x1
    lead = span * 0.18
    body = span - 2 * lead
    pts = [(x1, y), (x1 + lead, y)]
    n = 6
    for i in range(1, n):
        pts.append((x1 + lead + body * i / n, y + (0.9 if i % 2 else -0.9)))
    pts += [(x2 - lead, y), (x2, y)]
    xs, ys = zip(*pts)
    line(ax, xs, ys)


def gnd(ax, x, y_top):
    """Ground symbol: pin arrives at y_top, bars below it."""
    line(ax, [x, x], [y_top, y_top - 2.54])
    y0 = y_top - 2.54
    for i, half in enumerate((1.905, 1.27, 0.635)):
        y = y0 - i * 0.635
        line(ax, [x - half, x + half], [y, y])
    ax.text(x + 2.6, y0 - 0.6, "GND", fontsize=10, va="center")


def vcc(ax, x, y_pin):
    line(ax, [x, x], [y_pin, y_pin + 2.0])
    line(ax, [x - 0.9, x, x + 0.9], [y_pin + 1.2, y_pin + 2.0, y_pin + 1.2])
    ax.text(x + 2.2, y_pin + 1.4, "+5 V", fontsize=11, va="center",
            fontweight="bold")


def led(ax, x, y):
    """Vertical LED, anode top (pin y+3.81), cathode bottom (y-3.81)."""
    line(ax, [x, x], [y + 3.81, y + 1.27])
    ax.add_patch(Polygon([[x - 1.27, y + 1.27], [x + 1.27, y + 1.27],
                          [x, y - 1.27]], closed=True, fill=False,
                         lw=LW, zorder=3))
    line(ax, [x - 1.27, x + 1.27], [y - 1.27, y - 1.27])
    line(ax, [x, x], [y - 1.27, y - 3.81])
    for dx, dy in ((1.9, 1.5), (2.7, 0.9)):
        line(ax, [x + dx, x + dx + 0.9], [y + dy, y + dy + 0.9])
        ax.annotate("", xy=(x + dx + 1.15, y + dy + 1.15),
                    xytext=(x + dx + 0.75, y + dy + 0.75),
                    arrowprops=dict(arrowstyle="->", lw=1.1))


def npn(ax, x, y, pin_labels=True):
    line(ax, [x, x], [y - 2.54, y + 2.54])                    # base bar
    line(ax, [x - 3.81, x], [y, y])                           # base lead
    line(ax, [x, x + 1.905], [y + 1.905, y + 3.81])           # collector
    line(ax, [x, x + 1.905], [y - 1.905, y - 3.81])           # emitter
    ax.add_patch(Polygon([[x + 1.905, y - 3.81], [x + 0.547, y - 3.046],
                          [x + 1.141, y - 2.452]], closed=True,
                         facecolor="black", zorder=4))
    if pin_labels:
        ax.text(x - 4.6, y + 3.4, "B", fontsize=9, ha="center")
        ax.text(x + 3.4, y + 4.3, "C", fontsize=9, ha="center")
        ax.text(x + 3.4, y - 4.9, "E", fontsize=9, ha="center")


def nmos(ax, x, y):
    line(ax, [x - 3.81, x - 0.635], [y, y])                   # gate lead
    line(ax, [x - 0.635, x - 0.635], [y - 2.54, y + 2.54])   # gate plate
    line(ax, [x + 0.635, x + 0.635], [y - 2.54, y + 2.54])   # channel
    line(ax, [x + 0.635, x + 1.905], [y + 1.905, y + 3.81])  # drain
    line(ax, [x + 0.635, x + 1.905], [y - 1.905, y - 3.81])  # source
    ax.add_patch(Polygon([[x + 0.85, y - 2.22], [x + 1.961, y - 3.164],
                          [x + 1.294, y - 3.609]], closed=True,
                         facecolor="black", zorder=4))
    ax.text(x - 4.6, y + 3.4, "G", fontsize=9, ha="center")
    ax.text(x + 3.4, y + 4.3, "D", fontsize=9, ha="center")
    ax.text(x + 3.4, y - 4.9, "S", fontsize=9, ha="center")


def npn_circled(ax, x, y, pin_labels=True):
    """Circled NPN in the Chapter 1 symbol-figure style, for the
    bench-build teaching figures. Same external pin coordinates as
    npn() -- base pin at (x - 3.81, y), collector/emitter column at
    x + 1.905 -- so the surrounding wiring is unchanged. Base lead
    on the left of the base bar, C/E legs on the opposite side,
    emitter arrow pointing OUT, away from the base."""
    px = x + 1.905
    ax.add_patch(Circle((x + 0.25, y), 4.55, facecolor="white",
                        edgecolor="black", lw=LW, zorder=2))
    ax.plot([x, x], [y - 2.54, y + 2.54], color="black",
            lw=LW + 0.7, solid_capstyle="round", zorder=3)  # base bar
    line(ax, [x - 4.7, x], [y, y])                          # base lead
    line(ax, [x, px], [y + 1.905, y + 3.81])                # collector
    line(ax, [x, px], [y - 1.905, y - 3.81])                # emitter
    # pin-column stubs out of the circle (the white circle face
    # would otherwise occlude the load-chain wires inside it)
    line(ax, [px, px], [y + 3.81, y + 5.0])
    line(ax, [px, px], [y - 5.0, y - 3.81])
    ax.add_patch(Polygon([[px, y - 3.81], [x + 0.547, y - 3.046],
                          [x + 1.141, y - 2.452]], closed=True,
                         facecolor="black", zorder=4))
    if pin_labels:
        ax.text(x - 5.4, y + 1.7, "B", fontsize=9, ha="center")
        ax.text(px + 1.6, y + 4.5, "C", fontsize=9, ha="center")
        ax.text(px + 1.6, y - 5.1, "E", fontsize=9, ha="center")


def nmos_circled(ax, x, y, pin_labels=True):
    """Circled, segmented-channel NMOS matching mosfet_circled() in
    render_ch02.py (body diode omitted, as in the CMOS/NMOS NOT
    figures). Same external pin coordinates as nmos(): gate pin at
    (x - 3.81, y), drain/source column at x + 1.905, drain up,
    source down, body arrow IN toward the channel."""
    px = x + 1.905          # drain/source column
    gx = x - 1.0            # gate plate
    cx = x + 0.45           # segmented channel
    ax.add_patch(Circle((x + 0.25, y), 4.55, facecolor="white",
                        edgecolor="black", lw=LW, zorder=2))
    ax.plot([gx, gx], [y - 2.5, y + 2.5], color="black",
            lw=LW + 0.7, solid_capstyle="round", zorder=3)
    line(ax, [x - 4.7, gx], [y, y])
    for y0, y1 in [(1.25, 2.55), (-0.65, 0.65), (-2.55, -1.25)]:
        ax.plot([cx, cx], [y + y0, y + y1], color="black",
                lw=LW + 0.7, solid_capstyle="round", zorder=3)
    line(ax, [cx, px], [y + 1.9, y + 1.9])      # channel stub to drain
    line(ax, [cx, px], [y - 1.9, y - 1.9])      # channel stub to source
    line(ax, [px, px], [y + 1.9, y + 5.0])      # drain, out of circle
    line(ax, [px, px], [y - 5.0, y])            # source, out of circle
    line(ax, [cx, px], [y, y])                  # body connection
    ax.add_patch(Polygon([[cx + 0.3, y], [px - 0.35, y + 0.55],
                          [px - 0.35, y - 0.55]], closed=True,
                         facecolor="black", zorder=4))
    if pin_labels:
        ax.text(x - 5.4, y + 1.7, "G", fontsize=9, ha="center")
        ax.text(px + 1.6, y + 4.5, "D", fontsize=9, ha="center")
        ax.text(px + 1.6, y - 5.1, "S", fontsize=9, ha="center")


def label(ax, x, y, ref, val, dx=2.2, dy=0.0):
    ax.text(x + dx, y + dy + 0.9, ref, fontsize=10.5, va="center",
            fontweight="bold")
    ax.text(x + dx, y + dy - 1.15, val, fontsize=10, va="center")


def build(kind):
    fig, ax = plt.subplots(figsize=(6.4, 6.8))
    ax.set_aspect("equal")
    ax.axis("off")
    mos = kind == "nmos"

    # main chain wires
    line(ax, [52.705, 52.705], [42.46, 38.81])
    line(ax, [52.705, 52.705], [31.19, 27.54])
    line(ax, [52.705, 52.705], [22.46, 18.81])
    line(ax, [52.705, 52.705], [11.19, 7.54])
    # control chain wires
    line(ax, [24.13, 32.46], [15, 15])
    if mos:
        line(ax, [37.54, 46.99], [15, 15])
        ax.add_patch(Circle((41, 15), 0.42, facecolor="black", zorder=5))
        line(ax, [41, 41], [15, 9.54])
        line(ax, [41, 41], [4.46, -0.46])
    else:
        line(ax, [37.54, 46.99], [15, 15])

    vcc(ax, 52.705, 42.46)
    led(ax, 52.705, 35.0)
    label(ax, 52.705, 35.0, "D1", "LED (red)", dx=4.9)
    zigzag_v(ax, 52.705, 27.54, 22.46)
    label(ax, 52.705, 25.0, "R1", "150 Ω")
    # Bench-build teaching figures: Q1 in the circled symbol style
    # of the Chapter 1 symbol figures (KiCad source keeps the
    # simplified symbol; see build_ch01.py).
    if mos:
        nmos_circled(ax, 50.8, 15.0)
        label(ax, 57.4, 15.0, "Q1", "2N7002", dx=0, dy=0.4)
    else:
        npn_circled(ax, 50.8, 15.0)
        label(ax, 57.4, 15.0, "Q1", "MMBT3904", dx=0, dy=0.4)
    gnd(ax, 52.705, 7.54)

    # control input
    ax.add_patch(Circle((20.32, 15), 1.27, fill=False, lw=LW, zorder=3))
    line(ax, [21.59, 24.13], [15, 15])
    ax.text(20.32, 18.3, "CTRL", fontsize=10.5, ha="center",
            fontweight="bold")
    ax.text(20.32, 11.2, "from logic /\nmicrocontroller",
            fontsize=8.5, ha="center", va="top", style="italic")
    zigzag_h(ax, 15.0, 32.46, 37.54)
    if mos:
        label(ax, 35.0, 15.0, "R2", "100 Ω", dx=-1.5, dy=3.4)
        zigzag_v(ax, 41.0, 9.54, 4.46)
        label(ax, 41.0, 7.0, "R3", "100 kΩ", dx=2.2, dy=0)
        gnd(ax, 41.0, -0.46)
        title = "MOSFET LED driver (low-side switch)"
    else:
        label(ax, 35.0, 15.0, "R2", "2.2 kΩ", dx=-1.5, dy=3.4)
        title = "BJT LED driver (low-side switch)"
    ax.set_title(title, fontsize=13, fontweight="bold", pad=14)
    ax.set_xlim(8, 68)
    ax.set_ylim(-9, 52)
    fig.tight_layout()
    base = f"{OUT}/ch01-{'mosfet' if mos else 'bjt'}-led-driver"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


if __name__ == "__main__":
    build("npn")
    build("nmos")
