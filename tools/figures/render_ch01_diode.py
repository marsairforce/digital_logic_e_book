#!/usr/bin/env python3
"""Chapter 1 diode figures: p-n junction bias panels and the I-V curve.

Rewritten 2026-12-19: the originals were one-off matplotlib scripts
that did not survive; these regenerate equivalent figures. The I-V
curve is illustrative, not a datasheet trace: the log panel is the
Shockley exponential at ~60 mV/decade, and the linear panel adds
series-resistance flattening at high current and a reverse-breakdown
knee near -5.2 V so the whole shape fits on one axes.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

OUT = str(Path(__file__).resolve().parents[2] / "images")
RED, BLUE = "#b91c1c", "#1d4ed8"
P_COL, N_COL, EDGE = "#fde2e2", "#dbeafe", "#444444"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.svg", bbox_inches="tight")
    fig.savefig(f"{OUT}/{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def pn_junction():
    panels = [
        ("No bias", 0.55, "depletion region\nat rest", None),
        ("Forward bias", 0.18, "barrier lowered\ncurrent flows", "fwd"),
        ("Reverse bias", 0.85, "barrier raised\nonly leakage", "rev"),
    ]
    holes = [(0.25, 0.95), (0.62, 0.68), (0.95, 1.02), (0.38, 0.38),
             (0.92, 0.30)]
    electrons = [(0.25, 0.95), (0.62, 0.68), (0.95, 1.02), (0.38, 0.38),
                 (0.92, 0.30)]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    for ax, (title, dep_w, caption, bias) in zip(axes, panels):
        ax.set_xlim(-0.15, 3.35)
        ax.set_ylim(-0.55, 2.75)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=10)
        p_w = 1.25
        n_x = p_w + dep_w
        n_w = 3.2 - n_x
        ax.add_patch(Rectangle((0, 0), p_w, 1.9, facecolor=P_COL,
                               edgecolor=EDGE, lw=1.4))
        ax.add_patch(Rectangle((p_w, 0), dep_w, 1.9, facecolor="white",
                               edgecolor=EDGE, lw=1.4, hatch="///"))
        ax.add_patch(Rectangle((n_x, 0), n_w, 1.9, facecolor=N_COL,
                               edgecolor=EDGE, lw=1.4))
        ax.text(p_w / 2, 1.68, "P", fontsize=17, fontweight="bold",
                ha="center", va="center")
        ax.text(n_x + n_w / 2, 1.68, "N", fontsize=17,
                fontweight="bold", ha="center", va="center")
        ax.text(p_w / 2, 1.32, "holes +", fontsize=10, ha="center")
        ax.text(n_x + n_w / 2, 1.32, "electrons −", fontsize=10,
                ha="center")
        for x, y in holes:
            ax.text(x, y, "+", fontsize=15, color=RED, ha="center",
                    va="center")
        for x, y in electrons:
            ax.text(n_x + x * n_w / 1.25, y, "−", fontsize=15,
                    color=BLUE, ha="center", va="center")
        ax.text(1.6, -0.38, caption, fontsize=10.5, ha="center",
                va="center")
        if bias == "fwd":
            ax.text(0.15, 2.42, "+", fontsize=16, color=RED,
                    fontweight="bold", ha="center")
            ax.text(3.05, 2.42, "−", fontsize=16, color=BLUE,
                    fontweight="bold", ha="center")
            ax.annotate("", xy=(1.35, 2.18), xytext=(0.15, 2.18),
                        arrowprops=dict(arrowstyle="->", color=RED,
                                        lw=1.8))
            ax.annotate("", xy=(1.85, 2.18), xytext=(3.05, 2.18),
                        arrowprops=dict(arrowstyle="->", color=BLUE,
                                        lw=1.8))
        elif bias == "rev":
            ax.text(0.15, 2.42, "−", fontsize=16, color=BLUE,
                    fontweight="bold", ha="center")
            ax.text(3.05, 2.42, "+", fontsize=16, color=RED,
                    fontweight="bold", ha="center")
    save(fig, "ch01-pn-junction")


def diode_iv():
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(11, 4.3),
        gridspec_kw=dict(width_ratios=[1.55, 1]))
    # Linear panel: logistic forward knee (series R flattens the top)
    # plus a reverse-breakdown knee; illustrative, not measured.
    v = np.linspace(-6, 1.0, 1400)
    i_fwd = 60.0 / (1.0 + np.exp(-(v - 0.805) / 0.032))
    i_rev = -8.0 / (1.0 + np.exp((v + 5.18) / 0.045))
    i = i_fwd + i_rev
    ax.plot(v[v < 0], i[v < 0], color=BLUE, lw=2.4)
    ax.plot(v[v >= 0], i[v >= 0], color=RED, lw=2.4)
    ax.axhline(0, color="#444444", lw=0.9)
    ax.axvline(0, color="#444444", lw=0.9)
    ax.set_xlim(-6, 1.05)
    ax.set_ylim(-12, 58)
    ax.set_xlabel("Diode voltage  V (volts)")
    ax.set_ylabel("Diode current  I (mA)")
    ax.set_title("The whole curve (illustrative silicon diode)",
                 fontweight="bold")
    ax.grid(alpha=0.25)
    ax.annotate("forward knee\n≈0.6–0.7 V", xy=(0.74, 12),
                xytext=(-1.9, 40), ha="center",
                arrowprops=dict(arrowstyle="->", lw=1.0))
    ax.annotate("leakage\n(almost nothing)", xy=(-2.6, 0.6),
                xytext=(-3.4, 18), ha="center",
                arrowprops=dict(arrowstyle="->", lw=1.0))
    ax.annotate("reverse\nbreakdown", xy=(-5.25, -6),
                xytext=(-4.35, -9.5), ha="center",
                arrowprops=dict(arrowstyle="->", lw=1.0))
    # Log panel: pure Shockley exponential, ~60 mV per decade.
    vf = np.linspace(0.35, 0.85, 400)
    i_log = 10.0 ** ((vf - 0.655) / 0.0595)   # mA
    ax2.semilogy(vf, i_log, color=RED, lw=2.4)
    ax2.set_xlabel("Forward voltage  V (volts)")
    ax2.set_ylabel("Forward current (mA, log scale)")
    ax2.set_title("Forward region on a log scale", fontweight="bold")
    ax2.grid(alpha=0.25, which="both")
    ax2.annotate("≈60 mV per\n×10 current", xy=(0.685, 5),
                 xytext=(0.45, 60), ha="center",
                 arrowprops=dict(arrowstyle="->", lw=1.0))
    save(fig, "ch01-diode-iv")


if __name__ == "__main__":
    pn_junction()
    diode_iv()
