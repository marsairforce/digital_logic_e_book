#!/usr/bin/env python3
"""Simplified cross-section sketches for Chapter 1: NPN BJT and NMOS."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

OUT = str(Path(__file__).resolve().parents[2] / "images")
N_COL, P_COL = "#dbeafe", "#fde2e2"
EDGE = "#444444"


def new_fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect("equal"); ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.svg", bbox_inches="tight")
    fig.savefig(f"{OUT}/{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print(name, "done")


# ---------------- NPN BJT: vertical sandwich ----------------
fig, ax = new_fig(8.0, 4.4)
ax.set_xlim(0, 10); ax.set_ylim(0, 6.4)
ax.set_title("NPN bipolar transistor — simplified cross-section (not to scale)",
             fontsize=13, fontweight="bold", pad=14)
# layers: emitter (top), base (thin), collector (bottom)
ax.add_patch(Rectangle((2, 4.6), 6, 1.1, facecolor=N_COL, edgecolor=EDGE, lw=1.4))
ax.add_patch(Rectangle((2, 4.0), 6, 0.6, facecolor=P_COL, edgecolor=EDGE, lw=1.4))
ax.add_patch(Rectangle((2, 1.8), 6, 2.2, facecolor=N_COL, edgecolor=EDGE, lw=1.4))
ax.text(5, 5.15, "Emitter — N", ha="center", va="center", fontsize=12, fontweight="bold")
ax.text(5, 4.30, "Base — P (thin)", ha="center", va="center", fontsize=11, fontweight="bold")
ax.text(5, 2.90, "Collector — N", ha="center", va="center", fontsize=12, fontweight="bold")
# terminals
ax.plot([5, 5], [5.7, 6.2], color=EDGE, lw=1.6)
ax.text(5, 6.32, "E", ha="center", fontsize=13, fontweight="bold")
ax.plot([2, 1.2], [4.3, 4.3], color=EDGE, lw=1.6)
ax.text(0.95, 4.3, "B", ha="center", va="center", fontsize=13, fontweight="bold")
ax.plot([5, 5], [1.8, 1.3], color=EDGE, lw=1.6)
ax.text(5, 1.05, "C", ha="center", fontsize=13, fontweight="bold")
# junction labels
ax.annotate("p-n junction", xy=(8.0, 4.6), xytext=(8.35, 5.0),
            fontsize=9.5, ha="left", va="center",
            arrowprops=dict(arrowstyle="->", color="#666666"))
ax.annotate("p-n junction", xy=(8.0, 4.0), xytext=(8.35, 3.55),
            fontsize=9.5, ha="left", va="center",
            arrowprops=dict(arrowstyle="->", color="#666666"))
ax.text(5, 0.35, "Two junctions back to back — the base is deliberately thin.",
        ha="center", fontsize=10, style="italic", color="#444444")
save(fig, "ch01-bjt-geometry")

# ---------------- NMOS: planar cross-section ----------------
fig, ax = new_fig(8.4, 4.8)
ax.set_xlim(0, 10); ax.set_ylim(0, 6.6)
ax.set_title("NMOS transistor — simplified cross-section (not to scale)",
             fontsize=13, fontweight="bold", pad=14)
# P body
ax.add_patch(Rectangle((1, 1.2), 8, 3.0, facecolor=P_COL, edgecolor=EDGE, lw=1.4))
ax.text(5, 1.55, "P body (substrate)", ha="center", fontsize=11, fontweight="bold")
# N source / drain wells
ax.add_patch(Rectangle((1.6, 3.1), 2.2, 1.1, facecolor=N_COL, edgecolor=EDGE, lw=1.4))
ax.add_patch(Rectangle((6.2, 3.1), 2.2, 1.1, facecolor=N_COL, edgecolor=EDGE, lw=1.4))
ax.text(2.7, 3.65, "Source — N", ha="center", va="center", fontsize=11, fontweight="bold")
ax.text(7.3, 3.65, "Drain — N", ha="center", va="center", fontsize=11, fontweight="bold")
# channel region (dashed, between the wells at the surface)
ax.add_patch(Rectangle((3.8, 3.1), 2.4, 1.1, facecolor="none",
                       edgecolor="#1f77b4", lw=1.6, linestyle=(0, (4, 3))))
ax.text(5, 3.65, "channel", ha="center", va="center", fontsize=10,
        color="#1f77b4", fontweight="bold")
# gate oxide (thin) and gate electrode
ax.add_patch(Rectangle((3.8, 4.2), 2.4, 0.18, facecolor="#fde68a", edgecolor=EDGE, lw=1.2))
ax.text(8.75, 4.29, "gate oxide", fontsize=9.5, va="center")
ax.add_patch(Rectangle((3.8, 4.38), 2.4, 0.7, facecolor="#9ca3af", edgecolor=EDGE, lw=1.4))
ax.text(5, 4.73, "Gate", ha="center", va="center", fontsize=11, fontweight="bold")
# terminals
ax.plot([2.7, 2.7], [4.2, 5.6], color=EDGE, lw=1.6)
ax.text(2.7, 5.85, "S", ha="center", fontsize=13, fontweight="bold")
ax.plot([7.3, 7.3], [4.2, 5.6], color=EDGE, lw=1.6)
ax.text(7.3, 5.85, "D", ha="center", fontsize=13, fontweight="bold")
ax.plot([5, 5], [5.08, 5.6], color=EDGE, lw=1.6)
ax.text(5, 5.85, "G", ha="center", fontsize=13, fontweight="bold")
ax.text(5, 0.55, "The gate touches nothing but oxide — that insulation is the point.",
        ha="center", fontsize=10, style="italic", color="#444444")
save(fig, "ch01-mosfet-geometry")
