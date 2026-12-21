#!/usr/bin/env python3
"""Render Chapter 3 cookbook figures (SVG+PNG) from the shared panel
spec in build_ch03_cookbook.py, so figures and .kicad_sch sources
cannot drift apart. Two panels (a/b) side by side per figure (2c/4c single-panel), drawn
in the Chapter 1 style: black line symbols, ref/value labels, junction
dots where wires join.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
from build_ch03_cookbook import PANELS, t_junctions

OUT = str(Path(__file__).resolve().parents[2] / "images")
LW = 1.6


def rot(pt, angle):
    x, y = pt
    r = math.radians(angle)
    return (x * math.cos(r) - y * math.sin(r),
            x * math.sin(r) + y * math.cos(r))


def line(ax, pts, comp=None, **kw):
    if comp is not None:
        pts = [(comp["x"] + rot(p, comp["angle"])[0],
                comp["y"] + rot(p, comp["angle"])[1]) for p in pts]
    xs, ys = zip(*pts)
    kw.setdefault("lw", LW)
    ax.plot(xs, ys, color="black", solid_capstyle="round",
            zorder=2, **kw)


def poly(ax, pts, comp, fill="white"):
    pts = [(comp["x"] + rot(p, comp["angle"])[0],
            comp["y"] + rot(p, comp["angle"])[1]) for p in pts]
    ax.add_patch(Polygon(pts, closed=True, facecolor=fill,
                         edgecolor="black", lw=LW, zorder=3))


def zigzag(ax, comp):
    # resistor body between local (0, 1.27) and (0, -1.27), leads to pins
    pts = [(0, 2.54), (0, 1.27), (0.635, 0.635), (-0.635, 0.0),
           (0.635, -0.635), (0, -1.27), (0, -2.54)]
    line(ax, pts, comp)


def diode_body(ax, comp, zener=False, led=False):
    line(ax, [(0, 2.54 if not led else 3.81), (0, 1.27)], comp)
    poly(ax, [(-1.27, 1.27), (1.27, 1.27), (0, -1.27)], comp)
    if zener:
        line(ax, [(-1.27, -0.635), (-1.27, -1.27), (1.27, -1.27),
                  (1.27, -1.905)], comp)
    else:
        line(ax, [(-1.27, -1.27), (1.27, -1.27)], comp)
    line(ax, [(0, -1.27), (0, -2.54 if not led else -3.81)], comp)
    if led:
        for dx, dy in ((1.9, 1.5), (2.7, 0.9)):
            p1 = (comp["x"] + dx, comp["y"] + dy)
            p2 = (comp["x"] + dx + 0.9, comp["y"] + dy + 0.9)
            line(ax, [p1, p2])
            ax.annotate("", xy=(p2[0] + 0.25, p2[1] + 0.25),
                        xytext=(p2[0] - 0.15, p2[1] - 0.15),
                        arrowprops=dict(arrowstyle="->", lw=1.1))


def bjt(ax, comp, pnp=False):
    line(ax, [(0, -2.54), (0, 2.54)], comp)            # base bar
    line(ax, [(-3.81, 0), (0, 0)], comp)               # base lead
    line(ax, [(0, 1.905), (1.905, 3.81)], comp)        # top lead
    line(ax, [(0, -1.905), (1.905, -3.81)], comp)      # bottom lead
    if pnp:   # emitter on top, slim arrow toward base, on the lead axis
        poly(ax, [(0.5, 2.405), (1.264, 3.763), (1.858, 3.169)], comp,
             fill="black")
    else:     # emitter at bottom, slim arrow away, tip at the pin
        poly(ax, [(1.905, -3.81), (0.547, -3.046), (1.141, -2.452)],
             comp, fill="black")


def fet(ax, comp, pmos=False):
    line(ax, [(-3.81, 0), (-0.635, 0)], comp)          # gate lead
    line(ax, [(-0.635, -2.54), (-0.635, 2.54)], comp)  # gate plate
    line(ax, [(0.635, -2.54), (0.635, 2.54)], comp)    # channel bar
    line(ax, [(0.635, 1.905), (1.905, 3.81)], comp)    # top lead
    line(ax, [(0.635, -1.905), (1.905, -3.81)], comp)  # bottom lead
    if pmos:  # source on top, body arrow OUT away from channel
        poly(ax, [(1.25, 2.82), (0.617, 2.272), (0.983, 2.028)], comp,
             fill="black")
    else:     # source at bottom, slim arrow toward channel
        poly(ax, [(0.85, -2.22), (1.961, -3.164), (1.294, -3.609)],
             comp, fill="black")


def _circle(ax, comp):
    cx, cy = rot((0.25, 0), comp["angle"])
    ax.add_patch(Circle((comp["x"] + cx, comp["y"] + cy), 4.55,
                        facecolor="white", edgecolor="black", lw=LW,
                        zorder=2))


def bjt_circled(ax, comp, pnp=False):
    """Circled BJT in the Chapter 1 symbol-figure style (see
    npn_circled() in render_ch01.py): base lead left of the bar,
    collector/emitter legs on the opposite side, emitter arrow
    OUT for NPN, IN toward the base for PNP. Same external pin
    coordinates as bjt(), so panel wiring is unchanged; the KiCad
    sources keep the simplified symbol."""
    _circle(ax, comp)
    line(ax, [(0, -2.54), (0, 2.54)], comp, lw=LW + 0.7)   # base bar
    line(ax, [(-4.7, 0), (0, 0)], comp)                    # base lead
    line(ax, [(0, 1.905), (1.905, 3.81)], comp)            # top leg
    line(ax, [(0, -1.905), (1.905, -3.81)], comp)          # bottom leg
    # pin-column stubs out of the circle (its white face would
    # otherwise occlude the load-chain wires inside it)
    line(ax, [(1.905, 3.81), (1.905, 5.0)], comp)
    line(ax, [(1.905, -5.0), (1.905, -3.81)], comp)
    if pnp:   # emitter on top, arrow toward base
        poly(ax, [(0.5, 2.405), (1.264, 3.763), (1.858, 3.169)], comp,
             fill="black")
    else:     # emitter at bottom, arrow away, tip at the pin
        poly(ax, [(1.905, -3.81), (0.547, -3.046), (1.141, -2.452)],
             comp, fill="black")


def fet_circled(ax, comp, pmos=False, depletion=False):
    """Circled MOSFET matching mosfet_circled() in render_ch02.py:
    segmented channel (solid for depletion-mode), gate left,
    drain/source column right, body arrow IN for NMOS, OUT for
    PMOS, body diode omitted. Same external pin coordinates as
    fet(); KiCad sources keep the simplified symbol."""
    _circle(ax, comp)
    gx, cx, px = -1.0, 0.45, 1.905   # gate plate, channel, D/S column
    line(ax, [(gx, -2.5), (gx, 2.5)], comp, lw=LW + 0.7)   # gate plate
    line(ax, [(-4.7, 0), (gx, 0)], comp)                   # gate lead
    segments = [(-2.55, 2.55)] if depletion else \
        [(1.25, 2.55), (-0.65, 0.65), (-2.55, -1.25)]
    for y0, y1 in segments:
        line(ax, [(cx, y0), (cx, y1)], comp, lw=LW + 0.7)
    line(ax, [(cx, 1.9), (px, 1.9)], comp)    # stub to top terminal
    line(ax, [(cx, -1.9), (px, -1.9)], comp)  # stub to bottom terminal
    # D/S terminals reaching out of the circle; the source side runs
    # to the body line at y=0, the drain side stops at its stub
    if pmos:                # source up, drain down
        line(ax, [(px, 0), (px, 5.0)], comp)
        line(ax, [(px, -5.0), (px, -1.9)], comp)
    else:                   # drain up, source down
        line(ax, [(px, 1.9), (px, 5.0)], comp)
        line(ax, [(px, -5.0), (px, 0)], comp)
    line(ax, [(cx, 0), (px, 0)], comp)        # body connection
    if pmos:                # arrow OUT, away from the channel
        tip, base = px - 0.1, cx + 0.55
    else:                   # arrow IN, toward the channel
        tip, base = cx + 0.3, px - 0.35
    poly(ax, [(tip, 0), (base, 0.55), (base, -0.55)], comp,
         fill="black")


def draw_comp(ax, comp, circled=False):
    kind, x, y = comp["kind"], comp["x"], comp["y"]
    if kind == "R":
        zigzag(ax, comp)
    elif kind == "LED":
        diode_body(ax, comp, led=True)
    elif kind == "DIODE":
        diode_body(ax, comp)
    elif kind == "ZENER":
        diode_body(ax, comp, zener=True)
    elif kind == "NPN":
        bjt_circled(ax, comp) if circled else bjt(ax, comp)
    elif kind == "PNP":
        bjt_circled(ax, comp, pnp=True) if circled else bjt(ax, comp, pnp=True)
    elif kind == "NMOS":
        fet_circled(ax, comp) if circled else fet(ax, comp)
    elif kind == "DMOS":
        fet_circled(ax, comp, depletion=True) if circled else fet(ax, comp)
    elif kind == "PMOS":
        fet_circled(ax, comp, pmos=True) if circled else fet(ax, comp, pmos=True)
    elif kind == "C":
        line(ax, [(0, 2.54), (0, 0.635)], comp)
        line(ax, [(-1.905, 0.635), (1.905, 0.635)], comp)
        line(ax, [(-1.905, -0.635), (1.905, -0.635)], comp)
        line(ax, [(0, -0.635), (0, -2.54)], comp)
    elif kind == "LOAD":
        line(ax, [(0, 5.08), (0, 3.81)], comp)
        line(ax, [(0, -3.81), (0, -5.08)], comp)
        # box widens for long values ("current source" overflowed
        # the fixed 10.16 width on both sides)
        bw = max(10.16, 1.05 * len(comp["value"]))
        ax.add_patch(Rectangle((x - bw / 2, y - 3.81), bw, 7.62,
                               facecolor="white", edgecolor="black",
                               lw=LW, zorder=3))
    elif kind == "OPAMP":
        poly(ax, [(-3.81, 3.81), (-3.81, -3.81), (3.81, 0)], comp)
        line(ax, [(-5.08, 2.54), (-3.81, 2.54)], comp)
        line(ax, [(-5.08, -2.54), (-3.81, -2.54)], comp)
        line(ax, [(3.81, 0), (6.35, 0)], comp)
        ax.text(x - 2.8, y + 2.54, "−", fontsize=13, ha="center",
                va="center", zorder=4)
        ax.text(x - 2.8, y - 2.54, "+", fontsize=11, ha="center",
                va="center", zorder=4)
    elif kind == "INV":
        poly(ax, [(-3.81, 2.54), (-3.81, -2.54), (3.81, 0)], comp)
        line(ax, [(-5.08, 0), (-3.81, 0)], comp)
        ax.add_patch(Circle((x + 4.445, y), 0.635, facecolor="white",
                            edgecolor="black", lw=LW, zorder=3))
        line(ax, [(x + 5.08, y), (x + 6.35, y)])
    elif kind == "L":
        pts = [(0, 2.54)]
        for i in range(4):
            cy = 1.905 - i * 1.27
            for j in range(1, 13):
                a = math.pi / 2 - j * math.pi / 12
                pts.append((0.635 * math.cos(a), cy + 0.635 * math.sin(a)))
        pts.append((0, -2.54))
        line(ax, pts, comp)
    elif kind == "XFMR":
        # Matches kigen.transformer_def: pins (+/-5.08, +/-3.81),
        # coil spines x = +/-2.54, core lines x = +/-0.635, dots top.
        line(ax, [(-0.635, 3.81), (-0.635, -3.81)], comp)
        line(ax, [(0.635, 3.81), (0.635, -3.81)], comp)
        for side in (-1, 1):
            line(ax, [(side * 5.08, 3.81), (side * 2.54, 3.81)], comp)
            line(ax, [(side * 5.08, -3.81), (side * 2.54, -3.81)], comp)
            pts = [(side * 2.54, 3.81)]
            for i in range(4):
                cy = 2.8575 - i * 1.905
                for j in range(1, 25):
                    a = j * math.pi / 24
                    pts.append((side * (2.54 - 0.635 * math.sin(a)),
                                cy + 0.9525 * math.cos(a)))
            pts.append((side * 2.54, -3.81))
            line(ax, pts, comp)
            dot = comp["x"] + rot((side * 3.81, 2.54), comp["angle"])[0]
            doty = comp["y"] + rot((side * 3.81, 2.54), comp["angle"])[1]
            ax.add_patch(Circle((dot, doty), 0.32, facecolor="black",
                                zorder=4))
    elif kind == "XTAL":
        line(ax, [(0, 2.54), (0, 0.635)], comp)
        line(ax, [(-1.905, 0.635), (1.905, 0.635)], comp)
        line(ax, [(-1.27, 0), (1.27, 0)], comp)
        line(ax, [(-1.905, -0.635), (1.905, -0.635)], comp)
        line(ax, [(0, -0.635), (0, -2.54)], comp)
    elif kind in ("IN", "OUT"):
        ax.add_patch(Circle((x, y), 1.27, facecolor="white",
                            edgecolor="black", lw=LW, zorder=3))
        if kind == "IN":
            line(ax, [(x + 1.27, y), (x + 3.81, y)])
        else:
            line(ax, [(x - 3.81, y), (x - 1.27, y)])
    elif kind == "LM386":
        # IC box 25.4 x 20.32, pin tips x +/-15.24,
        # y offsets 7.62/2.54/-2.54/-7.62 (matches kigen ic_box_def).
        ax.add_patch(Rectangle((x - 12.7, y - 10.16), 25.4, 20.32,
                               facecolor="white", edgecolor="black",
                               lw=LW, zorder=3))
        left = [("1", "GAIN"), ("2", "−IN"), ("3", "+IN"), ("4", "GND")]
        right = [("8", "GAIN"), ("7", "BYPASS"), ("6", "VS"),
                 ("5", "OUT")]
        for i, (num, name) in enumerate(left):
            py = y + 7.62 - i * 5.08
            line(ax, [(x - 15.24, py), (x - 12.7, py)])
            ax.text(x - 12.0, py, f"{num} {name}", fontsize=8.5,
                    ha="left", va="center", zorder=4)
        for i, (num, name) in enumerate(right):
            py = y + 7.62 - i * 5.08
            line(ax, [(x + 12.7, py), (x + 15.24, py)])
            ax.text(x + 12.0, py, f"{name} {num}", fontsize=8.5,
                    ha="right", va="center", zorder=4)
    elif kind == "VCC" and comp["angle"] == 180:
        # Negative rail: arrow pointing down, pin tip above centre.
        line(ax, [(x, y + 2.54), (x, y + 0.54)])
        line(ax, [(x - 0.9, y + 1.34), (x, y + 0.54), (x + 0.9, y + 1.34)])
    elif kind == "VCC":
        line(ax, [(x, y - 2.54), (x, y - 0.54)])
        line(ax, [(x - 0.9, y - 1.34), (x, y - 0.54), (x + 0.9, y - 1.34)])
    elif kind == "GND":
        line(ax, [(x, y + 2.54), (x, y)])
        for i, half in enumerate((1.905, 1.27, 0.635)):
            yy = y - i * 0.635
            line(ax, [(x - half, yy), (x + half, yy)])
    # labels
    lx, ly = x + comp["ldx"], y + comp["ldy"]
    if kind == "LOAD":
        ax.text(x, y - 0.9, comp["value"], fontsize=8.2, ha="center",
                va="center", fontweight="bold", zorder=4)
        ax.text(x, y + 2.4, comp["ref"], fontsize=8.5, ha="center",
                va="center", style="italic", zorder=4)
    elif kind in ("IN", "OUT", "VCC", "GND"):
        ha = "left" if kind == "GND" else "center"
        ax.text(lx, ly, comp["value"], fontsize=10.5, ha=ha,
                va="center", fontweight="bold")
    else:
        ha = "left" if comp["ldx"] >= 0 else "right"
        if comp["ldx"] == 0:
            ha = "center"
        ax.text(lx, ly + 1.05, comp["ref"], fontsize=10, ha=ha,
                va="center", fontweight="bold")
        ax.text(lx, ly - 1.15, comp["value"], fontsize=9.5, ha=ha,
                va="center")


def draw_panel(ax, panel, circled=False):
    ax.set_aspect("equal")
    ax.axis("off")
    for p1, p2 in panel["wires"]:
        line(ax, [p1, p2])
    for comp in panel["comps"]:
        draw_comp(ax, comp, circled=circled)
    for jx, jy in t_junctions(panel["wires"]):
        ax.add_patch(Circle((jx, jy), 0.42, facecolor="black", zorder=5))
    for tx, ty, s, ha in panel["texts"]:
        ax.text(tx, ty, s, fontsize=9, ha=ha, va="center", style="italic")
    ax.set_title(panel["title"], fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xlim(*panel["xlim"])
    ax.set_ylim(*panel["ylim"])


def main():
    figures = {}
    for panel in PANELS:
        figures.setdefault(panel["figure"], []).append(panel)
    for name, panels in figures.items():
        assert len(panels) in (1, 2), name
        widths = [p["xlim"][1] - p["xlim"][0] for p in panels]
        heights = [p["ylim"][1] - p["ylim"][0] for p in panels]
        # Single-panel figures (2c, 4c) get half width so their labels
        # render at the same size as the two-panel figures at book width.
        fig_w = 11.5 if len(panels) == 2 else 6.4
        fig, axes = plt.subplots(
            1, len(panels),
            figsize=(fig_w, fig_w * max(heights) / sum(widths)),
            gridspec_kw=dict(width_ratios=widths), squeeze=False)
        axes = axes[0]
        fig.patch.set_facecolor("white")
        for ax, panel in zip(axes, panels):
            # Cookbook figures use the circled transistor style
            # (KiCad sources keep simplified symbols).
            draw_panel(ax, panel, circled=True)
        fig.tight_layout()
        base = f"{OUT}/ch03-cookbook-{name}"
        fig.savefig(base + ".svg", bbox_inches="tight")
        fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
        plt.close(fig)
        print("wrote", base + ".svg/.png")


if __name__ == "__main__":
    main()
