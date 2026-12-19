#!/usr/bin/env python3
"""Render the Chapter 7 timing-diagram figures.

Three figures, all drawn with matplotlib (no KiCad needed), saved
as SVG + PNG into the book's images/ directory, following the
convention of render_ch08_555.py (save() writes both formats).

Values used (none invented):
  Fig. 2 (D flip-flop): setup/hold windows are the Nexperia
  74HC74-Q100 Rev. 5 minimums, 15 ns setup and 3 ns hold at
  4.5 V, already in the chapter's "Timing without tears" table.
  t_PLH is typically 17 ns, maximum 44 ns, same source.
  Fig. 3 (4040 ripple): CP-to-Q0 14 ns typical, 8 ns typical per
  stage at 5 V, CL = 15 pF, Nexperia 74HC4040 Rev. 8 Table 7;
  CP-to-Q11 is the chapter's derived 14 + 11 x 8 = 102 ns.
  The 4040 clocks on the HIGH-to-LOW transition (chapter text).

All three figures are schematic in time, not to scale: the
nanosecond windows and steps are drawn wide enough to read.
Each caption says so.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from render_ch01 import line, LW
from render_ch03 import save

OUT = str(Path(__file__).resolve().parents[2] / "images")

FS_LABEL = 12      # lane names
FS_TEXT = 10.5     # annotations
FS_SMALL = 10      # small labels


def trace(ax, pts, y_lo, y_hi):
    """Draw a waveform from (x, level) breakpoints, level in 0..1,
    with linear ramps between breakpoints (ramps are the sloped
    edges). pts must start and end with the level held."""
    xs, ys = [], []
    for (x0, l0), (x1, l1) in zip(pts, pts[1:]):
        if l0 == l1:
            xs += [x0, x1]
            ys += [y_lo + l0 * (y_hi - y_lo)] * 2
        else:
            # ramp over the interval
            xs += [x0, x1]
            ys += [y_lo + l0 * (y_hi - y_lo),
                   y_lo + l1 * (y_hi - y_lo)]
    ax.plot(xs, ys, color="black", lw=LW, solid_capstyle="round",
            zorder=3)


def x_cross(ax, x0, x1, y_lo, y_hi):
    """An X crossing (datasheet 'changes here') between x0 and x1."""
    line(ax, [x0, x1], [y_hi, y_lo])
    line(ax, [x0, x1], [y_lo, y_hi])


def hatch_band(ax, x0, x1, y0, y1):
    """Hatched band: value unknown / don't care."""
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                           fill=False, hatch="////",
                           edgecolor="0.45", lw=0, zorder=1))


def grey_band(ax, x0, x1, y0, y1):
    """Light-grey band: a marked time window."""
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                           facecolor="0.88", edgecolor="none",
                           zorder=1))


def vdash(ax, x, y0, y1):
    ax.plot([x, x], [y0, y1], color="0.45", lw=1.0,
            linestyle=(0, (3, 2)), zorder=1)


def arrow(ax, x1, y1, x2, y2, text="", rad=0.0, tpos=None):
    """Curved or straight arrow from (x1, y1) to (x2, y2)."""
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color="black",
                                lw=1.6,
                                connectionstyle=f"arc3,rad={rad}"),
                zorder=4)
    if text:
        tx, ty = tpos if tpos else ((x1 + x2) / 2, (y1 + y2) / 2)
        ax.text(tx, ty, text, fontsize=FS_TEXT, ha="center",
                va="center", zorder=5,
                bbox=dict(facecolor="white", edgecolor="none",
                          pad=1.5))


def dim_arrow(ax, x0, x1, y, text):
    """Double-headed dimension arrow at height y."""
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="<->", color="black",
                                lw=1.3), zorder=4)
    ax.text((x0 + x1) / 2, y + 0.35, text, fontsize=FS_TEXT,
            ha="center", va="bottom", zorder=5,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))


def lane_labels(ax, labels):
    for y, name in labels:
        ax.text(-2.5, y, name, fontsize=FS_LABEL, ha="right",
                va="center", fontweight="bold")


def time_arrow(ax, x0, x1, y, text="time"):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="->", color="black",
                                lw=1.3), zorder=4)
    ax.text(x1 + 1.0, y, text, fontsize=FS_TEXT, ha="left",
            va="center")


def new_ax(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("auto")
    ax.axis("off")
    return fig, ax


# ----------------------------------------------------------------
# Figure 1: anatomy of a timing diagram
# ----------------------------------------------------------------
def anatomy():
    fig, ax = new_ax(10.5, 4.9, (-8, 80), (-1.2, 13.6))
    # lanes: CLK 9..11, D 5.5..7.5, Q 2..4
    trace(ax, [(0, 0), (10, 0), (11.5, 1), (22, 1), (23.5, 0),
               (34, 0), (35.5, 1), (46, 1), (47.5, 0),
               (58, 0), (59.5, 1), (68, 1), (69.5, 0), (74, 0)],
          9, 11)
    # D: HIGH, X crossing down at ~27, LOW, normal rise at ~51
    trace(ax, [(0, 1), (25.5, 1)], 5.5, 7.5)
    x_cross(ax, 25.5, 28.5, 5.5, 7.5)
    trace(ax, [(28.5, 0), (50, 0), (51.5, 1), (74, 1)], 5.5, 7.5)
    # Q: LOW, rises after CLK edge, falls after next edge, rises again
    trace(ax, [(0, 0), (12, 0), (13.5, 1), (36, 1), (37.5, 0),
               (60, 0), (61.5, 1), (74, 1)], 2, 4)
    # hatched "unknown" band at the start of Q
    hatch_band(ax, 0, 6, 1.7, 4.3)
    # 50% reference line across the CLK lane
    ax.plot([0, 74], [10, 10], color="0.55", lw=1.0,
            linestyle=(0, (4, 3)), zorder=1)
    ax.text(72, 10.45, "50% level", fontsize=FS_SMALL, ha="right",
            va="bottom", color="0.35")
    # causality arrow: CLK rising edge -> Q rising edge
    arrow(ax, 11.0, 10.5, 12.8, 4.2, r"$t_{PLH}$", rad=-0.3,
          tpos=(15.5, 8.4))
    # edge labels
    ax.annotate("rising edge", xy=(11, 11.3), xytext=(13, 12.9),
                fontsize=FS_TEXT, ha="left", va="center",
                arrowprops=dict(arrowstyle="->", color="black",
                                lw=1.2))
    ax.annotate("falling edge", xy=(23.5, 11.3), xytext=(26, 12.9),
                fontsize=FS_TEXT, ha="left", va="center",
                arrowprops=dict(arrowstyle="->", color="black",
                                lw=1.2))
    # HIGH / LOW labels
    ax.text(-3.5, 11, "HIGH", fontsize=FS_SMALL, ha="right",
            va="center", color="0.35")
    ax.text(-3.5, 9, "LOW", fontsize=FS_SMALL, ha="right",
            va="center", color="0.35")
    # X label
    ax.text(30.5, 6.6, "X: changes here", fontsize=FS_SMALL,
            ha="left", va="center")
    # hatch label
    ax.text(0, 4.75, "shaded: unknown", fontsize=FS_SMALL, ha="left",
            va="bottom")
    lane_labels(ax, [(10, "CLK"), (6.5, "D"), (3, "Q")])
    time_arrow(ax, 0, 76, -0.6, "time")
    save(fig, "ch07-timing-anatomy")


# ----------------------------------------------------------------
# Figure 2: D flip-flop setup and hold
# ----------------------------------------------------------------
def dff():
    fig, ax = new_ax(10.5, 5.1, (-8, 64), (-1.2, 14.2))
    # lanes: CLK 9..11, D 5.5..7.5, Q 2..4
    trace(ax, [(0, 0), (8, 0), (9.5, 1), (16, 1), (17.5, 0),
               (32, 0), (33.5, 1), (40, 1), (41.5, 0), (58, 0)],
          9, 11)
    trace(ax, [(0, 1), (24, 1), (25.5, 0), (58, 0)], 5.5, 7.5)
    trace(ax, [(0, 0), (11, 0), (12.5, 1), (35, 1), (36.5, 0),
               (58, 0)], 2, 4)
    # setup window (x 4..8) and hold window (x 8..8.8) on the D lane.
    # The hold band is drawn at true scale against the setup band:
    # 3 ns against 15 ns, so it is a fifth as wide and too narrow
    # for its own dimension arrow; two dashed boundaries and a
    # label mark it instead.
    grey_band(ax, 4, 8, 5.5, 7.5)
    grey_band(ax, 8, 8.8, 5.5, 7.5)
    vdash(ax, 4, 5.5, 9.4)
    vdash(ax, 8, 5.5, 9.4)
    vdash(ax, 8.8, 5.5, 9.4)
    dim_arrow(ax, 4, 8, 9.4, "")
    ax.text(3.5, 9.4, r"$t_{su}$ = 15 ns", fontsize=FS_TEXT,
            ha="right", va="center", zorder=5,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax.text(10.5, 9.4, r"$t_h$ = 3 ns", fontsize=FS_TEXT,
            ha="left", va="center", zorder=5,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    # active-edge marker
    ax.annotate("active edge", xy=(8.75, 11.3), xytext=(12, 12.9),
                fontsize=FS_TEXT, ha="left", va="center",
                arrowprops=dict(arrowstyle="->", color="black",
                                lw=1.2))
    # propagation-delay arrows
    arrow(ax, 9.5, 10.2, 12.2, 4.6, r"$t_{PLH}$", rad=-0.3,
          tpos=(15.5, 8.4))
    arrow(ax, 33.5, 10.2, 36.2, 4.6, r"$t_{PHL}$", rad=-0.3,
          tpos=(38.5, 7.4))
    # D changes mid-cycle, far from any edge
    ax.text(25.5, 8.3, "D changes here,\nmid-cycle", fontsize=FS_SMALL,
            ha="center", va="bottom")
    lane_labels(ax, [(10, "CLK"), (6.5, "D"), (3, "Q")])
    time_arrow(ax, 0, 60, -0.6, "time")
    save(fig, "ch07-timing-dff")


# ----------------------------------------------------------------
# Figure 3: 4040 ripple as a staircase (ns scale)
# ----------------------------------------------------------------
def ripple():
    fig, ax = new_ax(10.5, 5.0, (-8, 96), (-1.6, 14.6))
    # lanes: CP 10..12, Q0 7..9, Q1 4..6, Q2 1..3
    # count starts at 3 (Q0=1, Q1=1, Q2=0); CP falls at 10 and 60
    trace(ax, [(0, 1), (10, 1), (11.5, 0), (35, 0), (36.5, 1),
               (60, 1), (61.5, 0), (85, 0), (86.5, 1), (92, 1)],
          10, 12)
    trace(ax, [(0, 1), (24, 1), (25.5, 0), (74, 0), (75.5, 1),
               (92, 1)], 7, 9)
    trace(ax, [(0, 1), (32, 1), (33.5, 0), (92, 0)], 4, 6)
    trace(ax, [(0, 0), (40, 0), (41.5, 1), (92, 1)], 1, 3)
    # vertical dashed alignment lines at the four events
    for x in (10, 24, 32, 40):
        vdash(ax, x, 1, 12)
    vdash(ax, 60, 1, 12)
    vdash(ax, 74, 7, 12)
    # delay dimension arrows
    dim_arrow(ax, 10, 24, 13.0, "14 ns")
    dim_arrow(ax, 24, 32, 9.6, "8 ns")
    dim_arrow(ax, 32, 40, 6.6, "8 ns")
    dim_arrow(ax, 10, 40, -0.9, "30 ns, clock edge to Q2")
    # count labels
    ax.text(5, 14.0, "count 3", fontsize=FS_TEXT, ha="center",
            va="center")
    ax.text(50, 14.0, "count 4", fontsize=FS_TEXT, ha="center",
            va="center")
    ax.text(83, 14.0, "count 5", fontsize=FS_TEXT, ha="center",
            va="center")
    lane_labels(ax, [(11, "CP"), (8, "Q0"), (5, "Q1"), (2, "Q2")])
    save(fig, "ch07-timing-ripple")


if __name__ == "__main__":
    anatomy()
    dff()
    ripple()
