#!/usr/bin/env python3
"""Render Chapter 19 (impedance and transmission lines) figures.

House style: blockstyle palette/bus colours for diagrams, clean
orthogonal schematics, plots for reactance and step responses.
Diagrams only; no KiCad sources (bench circuits are a source, a
cable and a resistor -- the chapter says so).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from blockstyle import (ADDRESS, BLUE, CONTROL, DATA, INK, LAVENDER,
                        LINE, ORANGE, PALE_BLUE, PEACH, TAN, block, route)

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch19-imp-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def wire(ax, pts, color=LINE, lw=1.8):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw,
            solid_capstyle="round", solid_joinstyle="round", zorder=2)


def resistor(ax, x, y, horiz=True, label="", lx=0, ly=0, length=8):
    t = np.linspace(-length / 2, length / 2, 9)
    off = np.array([0, 0, 1.1, -1.1, 1.1, -1.1, 1.1, 0, 0])
    if horiz:
        ax.plot(x + t, y + off, color=LINE, lw=1.8, zorder=3)
    else:
        ax.plot(x + off, y + t, color=LINE, lw=1.8, zorder=3)
    if label:
        ax.text(x + lx, y + ly, label, ha="center", va="center",
                fontsize=9, color=INK)


def ground(ax, x, y):
    wire(ax, [(x, y), (x, y - 2)])
    for i, w in enumerate((3.2, 2.1, 1.0)):
        ax.plot([x - w / 2, x + w / 2], [y - 2 - i * 0.9] * 2,
                color=LINE, lw=1.8)


def reactance():
    f = np.logspace(2, 8, 400)
    xc = 1 / (2 * np.pi * f * 100e-9)
    xl = 2 * np.pi * f * 10e-6
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.loglog(f, xc, color=ADDRESS, lw=2.4,
              label="ideal capacitor 100 nF:  |Xc| = 1/(2πfC)")
    ax.loglog(f, xl, color=CONTROL, lw=2.4,
              label="ideal inductor 10 µH:  |XL| = 2πfL")
    ax.axhline(50, color=LINE, lw=1.2, ls="--")
    ax.text(120, 62, "50 Ω", fontsize=9, color=INK)
    ax.annotate("100 nF is 15.9 Ω\nat 100 kHz", xy=(1e5, 15.9),
                xytext=(3e3, 3), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=LINE, lw=1.2))
    ax.annotate("10 µH is 62.8 Ω\nat 1 MHz", xy=(1e6, 62.8),
                xytext=(4e6, 6), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=LINE, lw=1.2))
    ax.set_xlabel("frequency (Hz)")
    ax.set_ylabel("reactance magnitude (Ω)")
    ax.set_title("Reactance: the same part, a different resistor at "
                 "every frequency", fontsize=11)
    ax.grid(True, which="major", alpha=0.35)
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    save(fig, "reactance")


def splane():
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.axvspan(-4.2, 0, color=PALE_BLUE, alpha=0.45, zorder=0)
    ax.axvspan(0, 2.2, color=PEACH, alpha=0.55, zorder=0)
    ax.axhline(0, color=LINE, lw=1.4)
    ax.axvline(0, color=LINE, lw=1.4)
    ax.text(-3.9, 3.55, "left-half plane\ndecays: stable", fontsize=9,
            color=INK)
    ax.text(0.35, 3.55, "right-half plane\ngrows", fontsize=9, color=INK)
    # RC pole on real axis
    ax.plot([-3.2], [0], "x", color=CONTROL, ms=11, mew=2.4)
    ax.annotate("RC low-pass pole\ns = −1/(RC)", xy=(-3.2, 0),
                xytext=(-4.0, -1.5), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=LINE, lw=1.2))
    # conjugate pair
    for sy in (2.2, -2.2):
        ax.plot([-1.1], [sy], "x", color=ADDRESS, ms=11, mew=2.4)
    ax.annotate("LC / two-pole filter:\nconjugate pair, rings\nas it decays",
                xy=(-1.1, 2.2), xytext=(-3.9, 1.15), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=LINE, lw=1.2))
    # notch zero pair on imaginary axis
    for sy in (1.5, -1.5):
        ax.plot([0], [sy], "o", mfc="white", mec=DATA, ms=9, mew=2.2,
                zorder=5)
    ax.annotate("twin-T notch zeros ○\non the jω axis:\nnulls one frequency",
                xy=(0, -1.5), xytext=(-3.9, -3.6), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=LINE, lw=1.2))
    # RHP conjugate pair (oscillator start-up)
    for sy in (1.4, -1.4):
        ax.plot([1.3], [sy], "x", color="#B71C1C", ms=11, mew=2.4)
    ax.annotate("RHP pair:\noscillator\nstart-up", xy=(1.3, -1.4),
                xytext=(0.45, -3.4), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=LINE, lw=1.2))
    ax.set_xlim(-4.2, 2.2)
    ax.set_ylim(-4.1, 4.1)
    ax.set_xlabel("real part σ  (decay ←  → growth)")
    ax.set_ylabel("imaginary part jω  (oscillation)")
    ax.set_title("The s-plane: where a circuit's poles live",
                 fontsize=11)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    save(fig, "splane")


def bounce():
    fig, axes = plt.subplots(1, 3, figsize=(8.6, 3.6), sharey=True)
    t = np.linspace(0, 4, 800)  # units of one-way delay
    cases = [
        ("open end  Γ = +1", [(0, 0), (1, 1.0), (4, 1.0)],
         "incident half + reflected\nhalf: step doubles here"),
        ("matched  Γ = 0", [(0, 0), (1, 0.5), (4, 0.5)],
         "no reflection; far end\nsees the launched half"),
        ("short  Γ = −1", [(0, 0), (4, 0.0)],
         "reflected half cancels\nthe incident: always 0 V"),
    ]
    for ax, (title, pts, note) in zip(axes, cases):
        # staircase with slight slope for rise time
        xs, ys = [], []
        for i, (x, y) in enumerate(pts):
            if i:
                xs += [x - 0.06, x + 0.06]
                ys += [pts[i - 1][1], y]
            else:
                xs.append(x); ys.append(y)
        xs.append(4); ys.append(pts[-1][1])
        ax.plot(xs, ys, color=DATA, lw=2.4)
        ax.axhline(1.0, color=LINE, lw=1.0, ls="--")
        ax.text(3.95, 1.04, "sent step", ha="right", fontsize=8.5)
        ax.set_title(title, fontsize=10.5)
        ax.set_xlim(0, 4)
        ax.set_ylim(-0.75, 1.35)
        ax.set_xticks([0, 1, 2, 3, 4])
        ax.set_xticklabels(["0", "1", "2", "3", "4"], fontsize=8.5)
        ax.grid(alpha=0.3)
        ax.text(0.15, -0.62, note, fontsize=8.5, color=INK)
    for ax in axes:
        ax.set_xlabel("time / one-way delay", fontsize=8.5)
    axes[0].set_ylabel("voltage at far end\n(fraction of sent step)")
    fig.suptitle("One step down a 50 Ω line from a 50 Ω source: "
                 "time in one-way delays", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, "bounce")


def terminations():
    fig, axes = plt.subplots(1, 4, figsize=(9.6, 4.0))
    titles = ["series (source)", "parallel (load)",
              "Thévenin (load)", "AC (load)"]
    for ax, title in zip(axes, titles):
        ax.set_xlim(0, 44)
        ax.set_ylim(0, 42)
        ax.axis("off")
        ax.set_title(title, fontsize=10.5)
        block(ax, 0, 24, 13, 9, "driver", fs=9, fc=BLUE, radius=1.6)
        block(ax, 31, 24, 13, 9, "receiver", fs=8.5, fc=LAVENDER,
              radius=1.6)
        wire(ax, [(13, 28.5), (31, 28.5)], color=DATA, lw=3.0)
        ax.text(22, 35.5, "Z0 line", ha="center", fontsize=8.5)
    ax = axes[0]
    ax.plot([13, 21], [28.5, 28.5], color="white", lw=6, zorder=3)
    resistor(ax, 17, 28.5, label="Rs", lx=0, ly=-4.5, length=8)
    ax.text(22, 13, "Rs + driver = Z0\nno DC load; full step\nat end receiver;\ntaps see half first",
            ha="center", fontsize=8.5)
    ax = axes[1]
    wire(ax, [(28, 28.5), (28, 20)])
    ax.plot([28], [28.5], "o", color=LINE, ms=4.5, zorder=4)
    resistor(ax, 28, 16, horiz=False, label="Z0", lx=4.5, ly=0, length=8)
    ground(ax, 28, 12)
    ax.text(15, 13, "absorbs at load;\ndriver pays\nDC current",
            ha="center", fontsize=8.5)
    ax = axes[2]
    ax.text(28, 40.5, "Vcc", ha="center", fontsize=9)
    wire(ax, [(28, 39.5), (28, 38)])
    resistor(ax, 28, 34.5, horiz=False, label="2Z0", lx=5, ly=0, length=7)
    wire(ax, [(28, 31), (28, 20)])
    ax.plot([28], [28.5], "o", color=LINE, ms=4.5, zorder=4)
    resistor(ax, 28, 16, horiz=False, label="2Z0", lx=5, ly=0, length=8)
    ground(ax, 28, 12)
    ax.text(14, 13, "bias + termination\nin one divider;\nstill DC current",
            ha="center", fontsize=8.5)
    ax = axes[3]
    wire(ax, [(28, 28.5), (28, 21)])
    ax.plot([28], [28.5], "o", color=LINE, ms=4.5, zorder=4)
    resistor(ax, 28, 17.5, horiz=False, label="Z0", lx=4.5, ly=0, length=7)
    wire(ax, [(28, 14), (28, 13.2)])
    ax.plot([25.3, 30.7], [13.2, 13.2], color=LINE, lw=1.8)
    ax.plot([25.3, 30.7], [11.8, 11.8], color=LINE, lw=1.8)
    ax.text(33, 12.5, "C", fontsize=9, va="center")
    ground(ax, 28, 11.8)
    ax.text(14, 13, "terminates edges,\nblocks DC;\nC must hold up\nfor the burst",
            ha="center", fontsize=8.5)
    fig.suptitle("Four ways to end a line (green = data bus)", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    save(fig, "terminations")


def differential():
    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")
    block(ax, 2, 18, 20, 18, "driver", sub="pushes + / −", fc=BLUE)
    block(ax, 78, 18, 20, 18, "receiver", sub="reads difference",
          fc=LAVENDER)
    # pair
    wire(ax, [(22, 31), (78, 31)], color=DATA, lw=3.0)
    wire(ax, [(22, 23), (78, 23)], color=DATA, lw=3.0)
    ax.text(30, 34, "D+  +0.2 V", ha="center", fontsize=9.5,
            color=DATA, fontweight="bold")
    ax.text(30, 17.5, "D−  −0.2 V", ha="center", fontsize=9.5,
            color=DATA, fontweight="bold")
    ax.text(50, 12.5, "difference = 0.4 V", ha="center", fontsize=9,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    # noise arrows hitting both
    for x in (42, 54, 66):
        ax.annotate("", xy=(x, 24.5), xytext=(x, 44),
                    arrowprops=dict(arrowstyle="->", color=CONTROL,
                                    lw=1.6))
    ax.text(50, 47, "noise couples into both wires equally "
            "(common mode)", ha="center", fontsize=9.5, color=CONTROL)
    ax.text(50, 8, "receiver subtracts: noise cancels, signal "
            "doubles.  Termination sits across the pair (100 Ω).",
            ha="center", fontsize=9.5)
    # termination resistor across pair at receiver
    resistor(ax, 74, 27, horiz=False, length=8)
    for yy in (31, 23):
        ax.plot([74], [yy], "o", color=LINE, ms=4.5, zorder=4)
    ax.text(70.5, 27, "100 Ω", ha="right", va="center", fontsize=9)
    save(fig, "differential")


if __name__ == "__main__":
    reactance()
    splane()
    bounce()
    terminations()
    differential()
