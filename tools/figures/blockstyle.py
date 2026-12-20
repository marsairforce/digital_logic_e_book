#!/usr/bin/env python3
"""Shared house style for block diagrams (not schematics or plots).

Travis, 2026-12-20: rounded-corner coloured blocks on a light
background, thick connecting lines routed orthogonally through the
gutters with rounded bends, never crossing over a box and no
freeform curvy arrows. Palette is muted orange/blue/lavender/tan so
it stays legible in print. Colour on a line only where it carries
meaning: the bus colour code is cyan address, green data, orange
control; plain signal arrows stay neutral.

Used by the block diagrams in Chapters 4, 5, 14 and 15. Schematics,
timing diagrams and plots keep their own styles and do not import
this module.
"""
import math

from matplotlib.patches import FancyBboxPatch, Polygon

# Muted, print-legible palette.
ORANGE = "#E9A86B"
PEACH = "#F2C49B"
BLUE = "#8FB3D9"
PALE_BLUE = "#BCD2EA"
LAVENDER = "#B9AAD6"
TAN = "#D9C29A"
LINE = "#3E4A5A"
# Bus colour code (Travis, 2026-12-20): cyan address, green data,
# orange control. Dark enough to read in print; labels name the
# buses so a black-and-white copy still works.
ADDRESS = "#00838F"
DATA = "#2E7D32"
CONTROL = "#E65100"
INK = "#1A1A1A"


def block(ax, x, y, w, h, label, sub="", fs=10.5, fc=BLUE, radius=2.2):
    """Rounded-corner coloured block; (x, y) is the lower-left corner."""
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=fc, edgecolor="none"))
    ax.text(x + w / 2, y + h / 2 + (1.35 if sub else 0), label,
            ha="center", va="center", fontsize=fs, fontweight="bold",
            color=INK)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.9, sub, ha="center",
                va="center", fontsize=8.5, color=INK)


def route(ax, points, label="", lx=None, ly=None, fs=8.5, color=LINE,
          lw=2.6, label_ha="center", rotation=0, arrow=True,
          label_bg="white"):
    """Orthogonal polyline with rounded bends and a triangular arrowhead.

    Points are axis-aligned waypoints; the caller routes them through
    gutters so the line never passes over a block. Pass arrow=False
    for a plain bus segment or tap with no direction of flow.
    """
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round",
            solid_joinstyle="round", zorder=2)
    if arrow:
        # Arrowhead at the final point, aligned with the last segment.
        (x1, y1), (x2, y2) = points[-2], points[-1]
        ang = math.atan2(y2 - y1, x2 - x1)
        size = 1.45  # plain, minimal arrowhead: many arrows, no noise
        tip = (x2, y2)
        left = (x2 - size * math.cos(ang - 0.42),
                y2 - size * math.sin(ang - 0.42))
        right = (x2 - size * math.cos(ang + 0.42),
                 y2 - size * math.sin(ang + 0.42))
        ax.add_patch(Polygon([tip, left, right], closed=True,
                             facecolor=color, edgecolor="none", zorder=3))
    if label:
        if lx is None:
            lx = (points[0][0] + points[-1][0]) / 2
        if ly is None:
            ly = (points[0][1] + points[-1][1]) / 2
        ax.text(lx, ly, label, ha=label_ha, va="center", fontsize=fs,
                color=INK, rotation=rotation,
                bbox=dict(facecolor=label_bg, edgecolor="none", pad=1.2),
                zorder=4)
