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


# ---------------- BJT symbols: NPN and PNP ----------------
def draw_bjt(ax, pnp=False):
    """Standard BJT symbol. Base bar vertical; collector lead up-left,
    base lead left, emitter lead down-left with the arrow on it."""
    ax.set_xlim(-1.35, 0.55)
    ax.set_ylim(-1.35, 1.35)
    # base bar
    ax.plot([0, 0], [-0.55, 0.55], color=EDGE, lw=LW + 0.4)
    # collector lead (top of bar, up-left) and base lead (centre, left)
    ax.plot([0, -0.8], [0.55, 1.05], color=EDGE, lw=LW)
    ax.plot([0, -0.8], [0, 0], color=EDGE, lw=LW)
    # emitter lead (bottom of bar, down-left)
    ax.plot([0, -0.8], [-0.55, -1.05], color=EDGE, lw=LW)
    # arrow on the emitter: NPN points away from the bar (down-left),
    # PNP points toward the bar (up-right). Points lie exactly on the
    # emitter lead: (0,-0.55) + t*(-0.8,-0.5).
    if pnp:
        arrow(ax, (-0.56, -0.90), (-0.28, -0.725))
    else:
        arrow(ax, (-0.28, -0.725), (-0.56, -0.90))
    # terminal labels
    ax.text(-0.95, 1.05, "C", ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(-0.95, 0, "B", ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(-0.95, -1.05, "E", ha="center", va="center",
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
    """Simplified three-terminal MOSFET symbol, as on discrete datasheets.
    Gate bar set apart from the channel (the gap is the oxide); arrow on
    the source lead points in for NMOS, out for PMOS."""
    ax.set_xlim(-1.35, 0.6)
    ax.set_ylim(-1.4, 1.4)
    # gate bar (left) and its lead
    ax.plot([0, 0], [-0.55, 0.55], color=EDGE, lw=LW + 0.4)
    ax.plot([-0.85, 0], [0, 0], color=EDGE, lw=LW)
    # channel bar (right), in three segments
    for y0, y1 in [(-0.55, -0.22), (-0.11, 0.11), (0.22, 0.55)]:
        ax.plot([0.38, 0.38], [y0, y1], color=EDGE, lw=LW + 0.4)
    # drain lead (up) and source lead (down)
    ax.plot([0.38, 0.38], [0.55, 1.05], color=EDGE, lw=LW)
    ax.plot([0.38, 0.38], [-0.55, -1.05], color=EDGE, lw=LW)
    # arrow on the source lead: NMOS in (up, toward channel),
    # PMOS out (down, away from channel)
    if pmos:
        arrow(ax, (0.38, -0.68), (0.38, -0.95))
    else:
        arrow(ax, (0.38, -0.95), (0.38, -0.68))
    ax.text(-1.0, 0, "G", ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(0.38, 1.2, "D", ha="center", va="center",
            fontsize=13, fontweight="bold")
    ax.text(0.38, -1.2, "S", ha="center", va="center",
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
