#!/usr/bin/env python3
"""Render the Preface periodic-table zoom: groups 13-15, periods 2-5."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = str(Path(__file__).resolve().parents[2] / "images")

# (symbol, atomic number, name, group, period)
ELEMENTS = [
    ("B", 5, "Boron", 13, 2), ("C", 6, "Carbon", 14, 2), ("N", 7, "Nitrogen", 15, 2),
    ("Al", 13, "Aluminium", 13, 3), ("Si", 14, "Silicon", 14, 3), ("P", 15, "Phosphorus", 15, 3),
    ("Ga", 31, "Gallium", 13, 4), ("Ge", 32, "Germanium", 14, 4), ("As", 33, "Arsenic", 15, 4),
    ("In", 49, "Indium", 13, 5), ("Sn", 50, "Tin", 14, 5), ("Sb", 51, "Antimony", 15, 5),
]
GROUPS = {13: ("Group 13", "3 valence e\u207b"), 14: ("Group 14", "4 valence e\u207b"), 15: ("Group 15", "5 valence e\u207b")}
HIGHLIGHT = {"Si": ("#1f77b4", "THE HOST"), "B": ("#d62728", "ACCEPTOR → P-TYPE"), "P": ("#2ca02c", "DONOR → N-TYPE")}

fig, ax = plt.subplots(figsize=(8.4, 5.6))
ax.set_aspect("equal"); ax.axis("off")
CW, CH = 2.2, 1.35
X0, Y0 = 1.6, 0.4

# group headers
for gi, g in enumerate((13, 14, 15)):
    cx = X0 + gi * CW + CW / 2
    ax.text(cx, Y0 + 4 * CH + 0.62, GROUPS[g][0],
            fontsize=12, ha="center", va="bottom", fontweight="bold")
    ax.text(cx, Y0 + 4 * CH + 0.28, GROUPS[g][1],
            fontsize=10, ha="center", va="bottom")
# period labels + cells
for sym, z, name, g, p in ELEMENTS:
    x = X0 + (g - 13) * CW
    y = Y0 + (5 - p) * CH
    color, tag = HIGHLIGHT.get(sym, (None, None))
    fc = "#eef4fb" if g == 14 else "#f7f7f7"
    if sym == "Si":
        fc = "#dbeafe"
    box = FancyBboxPatch((x, y), CW - 0.12, CH - 0.12,
                         boxstyle="round,pad=0.02,rounding_size=0.08",
                         facecolor=fc, edgecolor=color or "#888888",
                         linewidth=2.6 if color else 1.1, zorder=2)
    ax.add_patch(box)
    ax.text(x + 0.16, y + CH - 0.32, str(z), fontsize=8.5, va="top", zorder=3)
    ax.text(x + CW / 2 - 0.06, y + CH / 2 + 0.18, sym, fontsize=19,
            ha="center", va="center", fontweight="bold", zorder=3)
    ax.text(x + CW / 2 - 0.06, y + 0.34, name, fontsize=8.5, ha="center", zorder=3)
    if tag:
        ax.text(x + CW / 2 - 0.06, y + 0.10, tag, fontsize=7.5, ha="center",
                va="center", fontweight="bold", color=color, zorder=3)
for p in (2, 3, 4, 5):
    y = Y0 + (5 - p) * CH + CH / 2 - 0.06
    ax.text(X0 - 0.18, y, f"Period {p}", fontsize=10, ha="right", va="center")

ax.set_title("A zoom into the periodic table: groups 13–15",
             fontsize=14, fontweight="bold", pad=28)
ax.set_xlim(0, X0 + 3 * CW + 0.2)
ax.set_ylim(-0.4, Y0 + 4 * CH + 1.9)
fig.tight_layout()
for ext in ("svg", "png"):
    fig.savefig(f"{OUT}/preface-periodic-table.{ext}",
                dpi=220 if ext == "png" else None, bbox_inches="tight")
plt.close(fig)
print("periodic table done")
