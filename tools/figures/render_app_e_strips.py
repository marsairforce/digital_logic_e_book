#!/usr/bin/env python3
"""True-scale top-down silhouette strips for Appendix E."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

OUT = str(Path(__file__).resolve().parents[2] / "images")
BODY, EDGE = "#e8eef5", "#333333"
LEAD = "#666666"


def draw_pkg(ax, x, y, L, W, kind="gull", label="", sub="", pins=0):
    """Draw one package top-down at (x, y) lower-left, L x W mm. Returns width used."""
    if kind == "circle":
        ax.add_patch(Circle((x + L / 2, y + W / 2), L / 2, facecolor=BODY,
                            edgecolor=EDGE, lw=1.2))
    elif kind == "cyl":
        ax.add_patch(FancyBboxPatch((x, y), L, W,
                     boxstyle=f"round,pad=0,rounding_size={W/2}",
                     facecolor=BODY, edgecolor=EDGE, lw=1.2))
        ax.plot([x + 0.35, x + 0.35], [y, y + W], color=EDGE, lw=0.8)
        ax.plot([x + L - 0.35, x + L - 0.35], [y, y + W], color=EDGE, lw=0.8)
    else:
        ax.add_patch(Rectangle((x, y), L, W, facecolor=BODY, edgecolor=EDGE, lw=1.2))
    def ticks(n, y0, y1):
        if n <= 0:
            return
        for i in range(n):
            lx = x + (i + 0.5) * L / n
            ax.plot([lx, lx], [y0, y1], color=LEAD, lw=1.0)
    if kind == "gull":
        per = pins // 2
        ticks(per, y - 0.7, y)
        ticks(per, y + W, y + W + 0.7)
    elif kind == "gull3":
        # 3-pin SOT: 2 leads on one side, 1 on the other
        ticks(2, y - 0.7, y)
        ticks(1, y + W, y + W + 0.7)
    elif kind == "tab":
        ticks(pins - 1, y - 0.7, y)
        ax.add_patch(Rectangle((x + L * 0.3, y + W), L * 0.4, 1.2,
                     facecolor=BODY, edgecolor=EDGE, lw=1.0))
    elif kind == "axial":
        ax.plot([x - 2.5, x], [y + W / 2, y + W / 2], color=LEAD, lw=1.2)
        ax.plot([x + L, x + L + 2.5], [y + W / 2, y + W / 2], color=LEAD, lw=1.2)
    elif kind == "ends":
        ax.plot([x - 0.9, x], [y + W / 2, y + W / 2], color=LEAD, lw=1.2)
        ax.plot([x + L, x + L + 0.9], [y + W / 2, y + W / 2], color=LEAD, lw=1.2)
    elif kind == "dip":
        per = pins // 2
        ticks(per, y - 0.8, y)
        ticks(per, y + W, y + W + 0.8)
    elif kind == "row3":
        ticks(3, y - 0.8, y)
    ax.text(x + L / 2, y - 0.9, label, ha="center", va="top", fontsize=9,
            fontweight="bold")
    if sub:
        ax.text(x + L / 2, y - 2.3, sub, ha="center", va="top", fontsize=7.5,
                color="#555555")
    return L


def strip(name, title, rows, scale_mm=2.0, gap=3.0):
    fig, ax = plt.subplots(figsize=(11, 2.6 * len(rows) + 0.8))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    heights = [max(p[2] for p in row) + 5.5 for row in rows]
    total = sum(heights)
    y_top = total
    total_w = 0
    for row, row_h in zip(rows, heights):
        max_w = max(p[2] for p in row)
        body_y = y_top - 1.2 - max_w  # shared bottom line for the row
        x = 1.0
        for (label, L, W, kind, sub, *rest) in row:
            pins = rest[0] if rest else 0
            draw_pkg(ax, x, body_y, L, W, kind, label, sub, pins)
            x += L + gap
        total_w = max(total_w, x)
        y_top -= row_h
    ax.plot([1.0, 1.0 + scale_mm], [-1.2, -1.2], color="black", lw=2)
    ax.text(1.0 + scale_mm / 2, -2.2, f"{scale_mm:g} mm", ha="center",
            va="top", fontsize=8.5)
    ax.set_xlim(0, total_w + 1)
    ax.set_ylim(-3.5, total + 1)
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.svg", bbox_inches="tight")
    fig.savefig(f"{OUT}/{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(name, "done")


strip("app-e-transistors-smd",
      "Transistor packages — small surface-mount (true relative scale)",
      [[("DFN2020-6", 2.0, 2.0, "none", "2.0 × 2.0"),
        ("SOT-563", 1.6, 1.2, "gull", "1.6 × 1.2", 6),
        ("SOT-353/363", 2.0, 1.25, "gull", "2.0 × 1.25", 6),
        ("SOT-323", 2.0, 1.25, "gull3", "2.0 × 1.25"),
        ("SOT-23", 2.9, 1.3, "gull3", "2.9 × 1.3"),
        ("SOT-23-5/6", 2.9, 1.5, "gull", "2.9 × 1.5", 6)],
       [("SOT-89", 4.5, 2.5, "tab", "4.5 × 2.5", 3),
        ("SOT-223", 6.5, 3.5, "tab", "6.5 × 3.5", 4)]])

strip("app-e-transistors-power",
      "Transistor packages — power and through-hole (true relative scale)",
      [[("TO-92", 4.8, 4.8, "row3", "≈4.8 × 4.8"),
        ("TO-18", 4.7, 4.7, "circle", "Ø ≈4.7"),
        ("DPAK", 6.6, 6.1, "tab", "6.6 × 6.1", 4),
        ("TO-220", 10.2, 4.5, "tab", "10.2 × 4.5", 4)],
       [("TO-39", 9.4, 9.4, "circle", "Ø ≈9.4"),
        ("D2PAK", 10.35, 8.8, "tab", "10.4 × 8.8", 4),
        ("TO-247", 15.9, 21.0, "tab", "15.9 × 21.0", 4),
        ("TO-3", 39.5, 26.2, "none", "39.5 × 26.2")]], scale_mm=5.0)

strip("app-e-diodes",
      "Diode packages (true relative scale)",
      [[("SOD-523", 1.2, 0.8, "ends", "1.2 × 0.8"),
        ("SOD-323", 1.7, 1.25, "ends", "1.7 × 1.25"),
        ("SOD-123", 2.68, 1.6, "ends", "2.7 × 1.6"),
        ("SOD-123W", 2.6, 1.7, "ends", "2.6 × 1.7"),
        ("SOD-80", 3.5, 1.5, "cyl", "3.5 × Ø1.5"),
        ("SMA", 4.25, 2.67, "ends", "4.3 × 2.7"),
        ("SMB", 4.3, 3.6, "ends", "4.3 × 3.6"),
        ("SMC", 6.9, 5.9, "ends", "6.9 × 5.9")],
       [("DO-35", 3.7, 1.9, "axial", "3.7 × Ø1.9"),
        ("DO-41", 4.6, 2.4, "axial", "4.6 × Ø2.4"),
        ("DO-15", 6.7, 3.1, "axial", "6.7 × Ø3.1")]])

strip("app-e-passives",
      "Two-terminal SMD passives (true relative scale)",
      [[("01005", 0.4, 0.2, "none", "0.4 × 0.2"),
        ("0201", 0.6, 0.3, "none", "0.6 × 0.3"),
        ("0402", 1.0, 0.5, "none", "1.0 × 0.5"),
        ("0603", 1.6, 0.8, "none", "1.6 × 0.8"),
        ("0805", 2.0, 1.25, "none", "2.0 × 1.25"),
        ("1206", 3.1, 1.6, "none", "3.1 × 1.6"),
        ("1210", 3.1, 2.6, "none", "3.1 × 2.6"),
        ("2010", 5.0, 2.5, "none", "5.0 × 2.5"),
        ("2512", 6.35, 3.1, "none", "6.4 × 3.1")],
       [("MELF 0102", 2.2, 1.1, "cyl", "2.2 × Ø1.1"),
        ("MELF 0207", 5.8, 2.2, "cyl", "5.8 × Ø2.2")]], scale_mm=1.0)

strip("app-e-ics",
      "IC packages (true relative scale)",
      [[("DIP-8", 9.81, 6.35, "dip", "9.8 × 6.4", 8),
        ("DIP-14/16", 19.3, 6.35, "dip", "19.3 × 6.4", 14),
        ("SOIC-8", 4.9, 3.9, "gull", "4.9 × 3.9", 8),
        ("SOIC-16", 9.9, 3.9, "gull", "9.9 × 3.9", 16)],
       [("SOIC-16W", 10.3, 7.5, "gull", "10.3 × 7.5", 16),
        ("TSSOP-16", 5.0, 4.4, "gull", "5.0 × 4.4", 16),
        ("TSSOP-28", 9.7, 4.4, "gull", "9.7 × 4.4", 28)]], scale_mm=5.0)
