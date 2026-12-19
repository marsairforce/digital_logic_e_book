#!/usr/bin/env python3
"""Schematic-symbol figures: Chapter 1 transistor symbols, Chapter 2 gate symbols.

All symbols are the standard distinctive shapes used on datasheets.
Drawn in black on white, matching the book's other matplotlib figures.
"""
from pathlib import Path as _Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, PathPatch
from matplotlib.path import Path

OUT = str(_Path(__file__).resolve().parents[2] / "images")
EDGE = "#222222"
LW = 1.8


def new_fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.svg", bbox_inches="tight")
    fig.savefig(f"{OUT}/{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print(name, "done")


def arrow(ax, p_from, p_to):
    ax.annotate("", xy=p_to, xytext=p_from,
                arrowprops=dict(arrowstyle="-|>", mutation_scale=15,
                                color=EDGE, lw=LW))


def arrowhead(ax, tip, direction, length=0.34, half_width=0.085):
    """Slim filled arrowhead with its axis on `direction` (a unit-ish
    vector pointing the way the arrow points), tip at `tip`."""
    import math
    dx, dy = direction
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    px, py = -dy, dx  # perpendicular
    base = (tip[0] - length * dx, tip[1] - length * dy)
    verts = [tip,
             (base[0] + half_width * px, base[1] + half_width * py),
             (base[0] - half_width * px, base[1] - half_width * py)]
    ax.add_patch(plt.Polygon(verts, closed=True,
                             facecolor=EDGE, edgecolor=EDGE, lw=1.0))


def enclosure(ax, centre=(0.05, 0), r=0.98):
    """The classic circle around a discrete transistor symbol."""
    ax.add_patch(Circle(centre, r, facecolor="none",
                        edgecolor=EDGE, lw=LW))


# ---------------- BJT symbols: NPN and PNP ----------------
def draw_bjt(ax, pnp=False):
    """Classic discrete BJT symbol, as in KiCad's Device:Q_NPN_CBE:
    base lead on the left of the base bar, collector and emitter legs
    on the opposite (right) side, circle around the device. Same
    geometry as the kigen NPN/PNP symbols used in the schematics."""
    ax.set_xlim(-1.55, 1.35)
    ax.set_ylim(-1.45, 1.45)
    enclosure(ax)
    # base bar
    ax.plot([-0.15, -0.15], [-0.55, 0.55], color=EDGE, lw=LW + 0.6)
    # base lead (left)
    ax.plot([-1.15, -0.15], [0, 0], color=EDGE, lw=LW)
    # collector leg (right, up) and emitter leg (right, down)
    ax.plot([-0.15, 0.62], [0.40, 1.08], color=EDGE, lw=LW)
    ax.plot([-0.15, 0.62], [-0.40, -1.08], color=EDGE, lw=LW)
    # arrow on the emitter leg: NPN points out, away from the base;
    # PNP points in, toward the base. Axis on the leg direction
    # (0.77, -0.68); tip partway along the leg.
    if pnp:
        arrowhead(ax, (0.02, -0.55), (-0.77, 0.68))
    else:
        arrowhead(ax, (0.48, -0.96), (0.77, -0.68))
    # terminal labels
    ax.text(0.78, 1.18, "C", ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(-1.32, 0, "B", ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(0.78, -1.18, "E", ha="center", va="center",
            fontsize=13, fontweight="bold")


fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.4))
for ax in axes:
    ax.set_aspect("equal")
    ax.axis("off")
draw_bjt(axes[0], pnp=False)
draw_bjt(axes[1], pnp=True)
axes[0].set_title("NPN", fontsize=13, fontweight="bold", pad=8)
axes[1].set_title("PNP", fontsize=13, fontweight="bold", pad=8)
fig.suptitle("BJT schematic symbols — the arrow is on the emitter",
             fontsize=12, fontweight="bold", y=1.02)
save(fig, "ch01-bjt-symbols")

# ---------------- MOSFET symbols: NMOS and PMOS ----------------
def draw_mosfet(ax, pmos=False):
    """Simplified three-terminal MOSFET symbol, as on discrete
    datasheets, in the classic circled form. Gate plate set apart
    from the channel bar (the gap is the oxide); drain/source legs
    on the opposite side. Geometry and arrow convention mirror the
    kigen NMOS/PMOS symbols used in the book's schematics: NMOS
    drain up, source down; PMOS source up, drain down. Body-arrow
    convention: NMOS arrow points IN toward the channel, PMOS arrow
    points OUT away from it (P-to-N direction of the body junction).
    """
    ax.set_xlim(-1.55, 1.35)
    ax.set_ylim(-1.45, 1.45)
    enclosure(ax)
    # gate plate (left) and its lead
    ax.plot([-0.32, -0.32], [-0.55, 0.55], color=EDGE, lw=LW + 0.6)
    ax.plot([-1.15, -0.32], [0, 0], color=EDGE, lw=LW)
    # channel bar (right of the gate plate, across the oxide gap)
    ax.plot([0.02, 0.02], [-0.55, 0.55], color=EDGE, lw=LW + 0.6)
    # top and bottom legs
    ax.plot([0.02, 0.68], [0.40, 1.08], color=EDGE, lw=LW)
    ax.plot([0.02, 0.68], [-0.40, -1.08], color=EDGE, lw=LW)
    # Body arrow on the source leg: NMOS points in toward the
    # channel, PMOS points out away from it. NMOS source is the
    # bottom leg; PMOS source is the top leg.
    if pmos:
        arrowhead(ax, (0.54, 0.94), (0.66, 0.68))
        top, bottom = "S", "D"
    else:
        arrowhead(ax, (0.16, -0.54), (-0.66, 0.68))
        top, bottom = "D", "S"
    ax.text(-1.32, 0, "G", ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(0.84, 1.18, top, ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(0.84, -1.18, bottom, ha="center", va="center",
            fontsize=13, fontweight="bold")


fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.4))
for ax in axes:
    ax.set_aspect("equal")
    ax.axis("off")
draw_mosfet(axes[0], pmos=False)
draw_mosfet(axes[1], pmos=True)
axes[0].set_title("NMOS", fontsize=13, fontweight="bold", pad=8)
axes[1].set_title("PMOS", fontsize=13, fontweight="bold", pad=8)
fig.suptitle("MOSFET schematic symbols — simplified, three-terminal",
             fontsize=12, fontweight="bold", y=1.02)
save(fig, "ch01-mosfet-symbols")


# --------- MOSFET symbols, fuller form: body diode shown ---------
def draw_mosfet_full(ax, pmos=False):
    """Fuller discrete-MOSFET symbol: segmented channel (the breaks
    say enhancement-mode — no channel until the gate makes one),
    body connection drawn out and tied to the source, and the body
    diode explicit between source and drain on the right. NMOS:
    drain up, source down, diode anode at the source (bottom),
    conducts source -> drain. PMOS: source up, drain down, diode
    anode at the drain (bottom), conducts drain -> source. Either
    way the diode points up in this drawing; what matters is which
    terminal its anode sits on. Body arrow follows the book's
    convention: NMOS in toward the channel, PMOS out away from it.
    """
    ax.set_xlim(-1.75, 1.95)
    ax.set_ylim(-1.60, 1.60)
    enclosure(ax, centre=(0.15, 0), r=1.45)
    # gate plate and lead
    ax.plot([-0.32, -0.32], [-0.55, 0.55], color=EDGE, lw=LW + 0.6)
    ax.plot([-1.30, -0.32], [0, 0], color=EDGE, lw=LW)
    # segmented channel: three bars with gaps (enhancement-mode)
    for y0, y1 in [(0.30, 0.58), (-0.14, 0.14), (-0.58, -0.30)]:
        ax.plot([0.02, 0.02], [y0, y1], color=EDGE, lw=LW + 0.6)
    # drain/source legs out to rails at y = +/-1.08
    ax.plot([0.02, 0.70], [0.44, 1.08], color=EDGE, lw=LW)
    ax.plot([0.02, 0.70], [-0.44, -1.08], color=EDGE, lw=LW)
    ax.plot([0.70, 1.05], [1.08, 1.08], color=EDGE, lw=LW)
    ax.plot([0.70, 1.05], [-1.08, -1.08], color=EDGE, lw=LW)
    # body connection: out from the channel centre, then to the
    # source rail (bottom for NMOS, top for PMOS)
    src_y = 1.08 if pmos else -1.08
    ax.plot([0.02, 0.88], [0, 0], color=EDGE, lw=LW)
    ax.plot([0.88, 0.88], [0, src_y], color=EDGE, lw=LW)
    ax.plot([0.88], [src_y], marker="o", color=EDGE, markersize=5)
    if pmos:   # body arrow OUT, away from the channel
        arrowhead(ax, (0.62, 0), (1, 0), length=0.38, half_width=0.12)
        top, bottom = "S", "D"
    else:      # body arrow IN, toward the channel
        arrowhead(ax, (0.30, 0), (-1, 0), length=0.38, half_width=0.12)
        top, bottom = "D", "S"
    # body diode on the right, between the rails, pointing up:
    # triangle (anode, bottom) -> bar (cathode, top)
    ax.plot([1.05, 1.05], [-1.08, -0.10], color=EDGE, lw=LW)
    ax.plot([1.05, 1.05], [0.10, 1.08], color=EDGE, lw=LW)
    ax.add_patch(plt.Polygon([(0.965, -0.10), (1.135, -0.10),
                              (1.05, 0.07)], closed=True,
                             facecolor="white", edgecolor=EDGE, lw=LW))
    ax.plot([0.965, 1.135], [0.10, 0.10], color=EDGE, lw=LW + 0.6)
    ax.text(-1.48, 0, "G", ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(0.68, 1.28, top, ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(0.68, -1.28, bottom, ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(1.72, 0, "body\ndiode", ha="center", va="center",
            fontsize=9.5, style="italic")


fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.6))
for ax in axes:
    ax.set_aspect("equal")
    ax.axis("off")
draw_mosfet_full(axes[0], pmos=False)
draw_mosfet_full(axes[1], pmos=True)
axes[0].set_title("NMOS", fontsize=13, fontweight="bold", pad=8)
axes[1].set_title("PMOS", fontsize=13, fontweight="bold", pad=8)
fig.suptitle("MOSFET symbols — fuller form, body diode shown",
             fontsize=12, fontweight="bold", y=1.02)
save(fig, "ch01-mosfet-body-diode")

# ---------------- Logic gate symbols ----------------
def bubble(ax, x, y, r=0.09):
    ax.add_patch(Circle((x, y), r, facecolor="white",
                        edgecolor=EDGE, lw=LW))


def gate_and(ax):
    """D-shaped AND body, inputs left, output right."""
    verts = [(0, -0.5), (0.65, -0.5), (1.25, -0.5), (1.25, 0.5),
             (0.65, 0.5), (0, 0.5), (0, -0.5)]
    codes = [Path.MOVETO, Path.LINETO, Path.CURVE4, Path.CURVE4,
             Path.CURVE4, Path.LINETO, Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor="white",
                           edgecolor=EDGE, lw=LW))
    for y in (-0.28, 0.28):
        ax.plot([-0.5, 0], [y, y], color=EDGE, lw=LW)
    return 1.13  # output tip x


def gate_or(ax, extra=False):
    """OR body: concave back, pointed output. extra=True adds the
    second input curve that makes it an XOR."""
    verts = [(0.15, -0.55), (0.45, -0.35), (0.45, 0.35), (0.15, 0.55),
             (0.75, 0.55), (1.2, 0.3), (1.5, 0),
             (1.2, -0.3), (0.75, -0.55), (0.15, -0.55),
             (0.15, -0.55)]
    # one code per vertex: MOVETO + 3 cubics x 3 codes + CLOSEPOLY
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
             Path.CURVE4, Path.CURVE4, Path.CURVE4,
             Path.CURVE4, Path.CURVE4, Path.CURVE4,
             Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor="white",
                           edgecolor=EDGE, lw=LW))
    if extra:
        verts2 = [(-0.08, -0.55), (0.22, -0.35), (0.22, 0.35),
                  (-0.08, 0.55)]
        codes2 = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]
        ax.add_patch(PathPatch(Path(verts2, codes2), facecolor="none",
                               edgecolor=EDGE, lw=LW))
    for y in (-0.3, 0.3):
        ax.plot([-0.5, 0.32], [y, y], color=EDGE, lw=LW)
    return 1.5  # output tip x


def gate_not(ax):
    """Triangle with a bubble."""
    ax.add_patch(PathPatch(Path(
        [(0, -0.45), (0, 0.45), (0.95, 0), (0, -0.45)],
        [Path.MOVETO, Path.LINETO, Path.LINETO, Path.CLOSEPOLY]),
        facecolor="white", edgecolor=EDGE, lw=LW))
    ax.plot([-0.5, 0], [0, 0], color=EDGE, lw=LW)
    bubble(ax, 1.08, 0)
    ax.plot([1.17, 1.55], [0, 0], color=EDGE, lw=LW)
    return None


def draw_gate(ax, kind):
    """Draw one gate in its own axes; returns nothing. The label goes
    under the axes via set_xlabel."""
    ax.set_ylim(-0.85, 0.85)
    if kind == "NOT":
        ax.set_xlim(-0.7, 1.75)
        gate_not(ax)
    elif kind == "AND":
        ax.set_xlim(-0.7, 1.75)
        tip = gate_and(ax)
        ax.plot([tip, 1.6], [0, 0], color=EDGE, lw=LW)
    elif kind == "NAND":
        ax.set_xlim(-0.7, 1.95)
        tip = gate_and(ax)
        bubble(ax, tip + 0.12, 0)
        ax.plot([tip + 0.21, 1.8], [0, 0], color=EDGE, lw=LW)
    elif kind == "OR":
        ax.set_xlim(-0.7, 2.1)
        tip = gate_or(ax)
        ax.plot([tip, 1.9], [0, 0], color=EDGE, lw=LW)
    elif kind == "NOR":
        ax.set_xlim(-0.7, 2.25)
        tip = gate_or(ax)
        bubble(ax, tip + 0.12, 0)
        ax.plot([tip + 0.21, 2.1], [0, 0], color=EDGE, lw=LW)
    elif kind == "XOR":
        ax.set_xlim(-0.7, 2.1)
        tip = gate_or(ax, extra=True)
        ax.plot([tip, 1.9], [0, 0], color=EDGE, lw=LW)


fig, axes = plt.subplots(1, 6, figsize=(12.5, 2.9))
for ax, kind in zip(axes, ["NOT", "AND", "OR", "NAND", "NOR", "XOR"]):
    ax.set_aspect("equal")
    ax.axis("off")
    draw_gate(ax, kind)
    # xlabel is hidden by axis("off"), so label with axes-fraction text
    ax.text(0.5, -0.10, kind, transform=ax.transAxes, ha="center",
            va="top", fontsize=13, fontweight="bold")
fig.suptitle("Logic gate symbols (distinctive shapes)",
             fontsize=13, fontweight="bold", y=1.04)
fig.subplots_adjust(wspace=0.35)
save(fig, "ch02-gate-symbols")
