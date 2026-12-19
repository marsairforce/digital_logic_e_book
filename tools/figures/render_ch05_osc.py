#!/usr/bin/env python3
"""Render Chapter 5 (oscillators) figures.

Schematic figures draw the shared panel spec from build_ch05_osc.py.
Chart figures: feedback loop diagram, startup envelope with
astable waveforms.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle
from build_ch05_osc import PANELS
from render_ch03_cookbook import draw_panel

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch05-osc-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def schematics():
    figures = {}
    for panel in PANELS:
        figures.setdefault(panel["figure"], []).append(panel)
    for name, panels in figures.items():
        if len(panels) == 4:  # LC gallery, 2 x 2
            fig, axes = plt.subplots(2, 2, figsize=(11.5, 10.5))
            fig.patch.set_facecolor("white")
            for ax, panel in zip(axes.flat, panels):
                draw_panel(ax, panel, circled=True)
            fig.tight_layout()
            save(fig, name)
            continue
        widths = [p["xlim"][1] - p["xlim"][0] for p in panels]
        heights = [p["ylim"][1] - p["ylim"][0] for p in panels]
        fig_w = 11.5 if sum(widths) > 120 else 8.5
        fig, axes = plt.subplots(
            1, len(panels),
            figsize=(fig_w, fig_w * max(heights) / sum(widths)),
            gridspec_kw=dict(width_ratios=widths), squeeze=False)
        fig.patch.set_facecolor("white")
        for ax, panel in zip(axes[0], panels):
            draw_panel(ax, panel, circled=True)
        fig.tight_layout()
        save(fig, name)


def feedback_loop():
    fig, ax = plt.subplots(figsize=(11.5, 3.4))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 30)
    ax.axis("off")
    # amplifier box
    ax.add_patch(Rectangle((38, 14), 24, 11, facecolor="white",
                           edgecolor="black", lw=1.6))
    ax.text(50, 19.5, "amplifier\n(gain A)", ha="center", va="center",
            fontsize=10.5)
    # feedback network box
    ax.add_patch(Rectangle((38, 1), 24, 8, facecolor="white",
                           edgecolor="black", lw=1.6))
    ax.text(50, 5, "feedback network\n(fraction B, phase shift)",
            ha="center", va="center", fontsize=10)
    # summing junction
    circ = plt.Circle((26, 19.5), 3.2, facecolor="white",
                      edgecolor="black", lw=1.6, zorder=3)
    ax.add_patch(circ)
    ax.text(26, 19.5, "+", ha="center", va="center", fontsize=14,
            zorder=4)
    ax.text(26, 26, "summing\njunction", ha="center", fontsize=9,
            style="italic")
    # wires
    def arrow(p1, p2):
        ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="->",
                                     mutation_scale=15, lw=1.6,
                                     color="black"))
    arrow((8, 19.5), (22.8, 19.5))
    ax.text(8, 22, "input\n(may be just noise)", fontsize=9,
            style="italic")
    arrow((29.2, 19.5), (38, 19.5))
    arrow((62, 19.5), (92, 19.5))
    ax.text(92, 22, "output", fontsize=10, ha="center")
    # output down into feedback, feedback back to summing junction
    ax.plot([78, 78, 62], [19.5, 5, 5], color="black", lw=1.6)
    ax.plot([38, 26, 26], [5, 5, 16.3], color="black", lw=1.6)
    arrow((26, 12), (26, 16.3))
    ax.text(58, 28, "loop gain A×B:  > 1 to start,  = 1 to sustain,  "
            "phase 0° (or 360°) around the loop",
            ha="center", fontsize=11, fontweight="bold")
    fig.tight_layout()
    save(fig, "feedback-loop")


def startup():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    t = np.linspace(0, 60, 3000)
    env = 1.0 / (1.0 + np.exp(-(t - 22) / 4.5))
    y = env * np.sin(2 * np.pi * t / 6)
    ax1.plot(t, y, color="black", lw=1.2)
    ax1.plot(t, env, color="black", lw=1.0, ls="--")
    ax1.plot(t, -env, color="black", lw=1.0, ls="--")
    ax1.annotate("noise", (2, 0.08), (6, 0.55),
                 arrowprops=dict(arrowstyle="->", lw=1.1), fontsize=9.5)
    ax1.annotate("loop gain > 1:\ngrows every cycle", (20, 0.5),
                 (24, 0.78), arrowprops=dict(arrowstyle="->", lw=1.1),
                 fontsize=9.5)
    ax1.annotate("limiting: loop gain\nfalls to exactly 1", (44, 0.95),
                 (38, 1.18), arrowprops=dict(arrowstyle="->", lw=1.1),
                 fontsize=9.5)
    ax1.set_xlabel("time (cycles, roughly)")
    ax1.set_ylabel("output amplitude")
    ax1.set_title("Oscillator startup from noise", fontweight="bold")
    ax1.set_ylim(-1.45, 1.45)
    ax1.grid(color="0.85", lw=0.6)

    # astable collector waveforms, complementary square waves
    tt = np.linspace(0, 2, 2000)
    q1 = (np.mod(tt, 1.0) < 0.5).astype(float)
    q2 = 1 - q1
    ax2.plot(tt, q1 + 1.25, color="black", lw=1.5)
    ax2.plot(tt, q2, color="black", lw=1.5)
    ax2.text(0.02, 2.32, "Q1 collector (D1)", fontsize=9.5)
    ax2.text(0.02, 1.07, "Q2 collector (D2)", fontsize=9.5)
    ax2.annotate("", (0, -0.28), (1, -0.28),
                 arrowprops=dict(arrowstyle="<->", lw=1.1))
    ax2.text(0.5, -0.48, "period T = 0.693 (R3C1 + R4C2)",
             ha="center", fontsize=9.5)
    ax2.set_xlabel("time")
    ax2.set_yticks([])
    ax2.set_ylim(-0.65, 2.6)
    ax2.set_title("Astable: the two collectors take turns",
                  fontweight="bold")
    for s in ("top", "right", "left"):
        ax2.spines[s].set_visible(False)
    fig.tight_layout()
    save(fig, "startup-astable")


def main():
    schematics()
    feedback_loop()
    startup()


if __name__ == "__main__":
    main()
