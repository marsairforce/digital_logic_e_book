#!/usr/bin/env python3
"""Render Chapter 13 (magnetics) figures.

Schematic figures draw the shared panel spec from
build_ch13_magnetics.py. Chart figures: B-H hysteresis loop,
inductor current ramp into saturation, and the 3-D electromagnetic
wave (E and B fields orthogonal to each other and to the direction
of travel).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from build_ch13_magnetics import PANELS
from render_ch03_cookbook import draw_panel

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch13-magnetics-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def schematics():
    for panel in PANELS:
        width = panel["xlim"][1] - panel["xlim"][0]
        height = panel["ylim"][1] - panel["ylim"][0]
        fig, ax = plt.subplots(figsize=(8.5, 8.5 * height / width))
        fig.patch.set_facecolor("white")
        draw_panel(ax, panel, circled=True)
        fig.tight_layout()
        save(fig, panel["figure"])


def bh_loop():
    # Illustrative power-ferrite loop: Bsat ~ 530 mT at 25 C for a
    # grade like Ferroxcube 3C95 (410 mT at 100 C). Branches are
    # shifted tanh curves; the shape, not the exact numbers, is the
    # lesson. H is exaggerated for legibility.
    fig, ax = plt.subplots(figsize=(8.5, 5.6))
    bsat, hc, h0 = 530.0, 90.0, 260.0
    h = np.linspace(-1100, 1100, 800)
    b_up = bsat * np.tanh((h - hc) / h0)      # H increasing
    b_dn = bsat * np.tanh((h + hc) / h0)      # H decreasing
    ax.plot(h, b_up, color="black", lw=1.8)
    ax.plot(h, b_dn, color="black", lw=1.8)
    # direction arrows on the loop
    for x0, branch, dx in ((420, b_up, 1), (-420, b_dn, -1)):
        y0 = bsat * np.tanh((x0 - dx * hc) / h0)
        ax.annotate("", xy=(x0 + dx * 130, y0 + dx * 26),
                    xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", lw=1.6))
    ax.axhline(0, color="0.6", lw=0.8)
    ax.axvline(0, color="0.6", lw=0.8)
    ax.axhline(bsat, color="black", lw=0.9, ls="--")
    ax.axhline(-bsat, color="black", lw=0.9, ls="--")
    br = bsat * np.tanh(hc / h0)
    ax.plot([0], [br], "o", color="black", ms=5)
    ax.annotate("remanence Br:\nflux left at H = 0", (0, br),
                (180, 300), arrowprops=dict(arrowstyle="->", lw=1.1),
                fontsize=9.5)
    ax.plot([-hc], [0], "o", color="black", ms=5)
    ax.annotate("coercivity Hc", (-hc, 0), (-760, -210),
                arrowprops=dict(arrowstyle="->", lw=1.1), fontsize=9.5)
    ax.annotate("saturation: B stops growing,\npermeability collapses",
                (760, 515), (300, 585), fontsize=9.5)
    ax.text(-1060, bsat + 18, "+Bsat", fontsize=10)
    ax.text(-1060, -bsat - 48, "−Bsat", fontsize=10)
    ax.annotate("loop area = energy lost as heat,\nper cycle, per unit volume",
                (30, -90), (430, -360),
                arrowprops=dict(arrowstyle="->", lw=1.1),
                fontsize=9.5, style="italic")
    ax.set_xlabel("H — magnetising force from the winding (A/m), "
                  "illustrative scale")
    ax.set_ylabel("B — flux density in the core (mT)")
    ax.set_title("The B–H loop: saturation and hysteresis",
                 fontweight="bold")
    ax.set_xlim(-1150, 1150)
    ax.set_ylim(-680, 680)
    ax.grid(color="0.88", lw=0.6)
    fig.tight_layout()
    save(fig, "bh-loop")


def saturation_ramp():
    # Illustrative model only: not measured, and not datasheet
    # behaviour of the Bourns RLB0914-471KL named in the chapter;
    # the model's knee is not tied to that part's Isat definition.
    # Constant 5 V across a 470 uH inductor whose inductance falls
    # as current approaches its 1 A saturation region. Model:
    # L(I) = L0 / (1 + (I/Isat)^6); integrate dI/dt = V / L(I).
    # Series resistance is ignored so the knee is unmissable; a real
    # circuit is eventually limited by resistance and the supply.
    l0, isat, v = 470e-6, 1.0, 5.0
    dt = 0.05e-6
    t, i = [0.0], [0.0]
    while t[-1] < 150e-6 and i[-1] < 2.55:
        ind = l0 / (1 + (i[-1] / isat) ** 6)
        i.append(i[-1] + v / ind * dt)
        t.append(t[-1] + dt)
    t_us = np.array(t) * 1e6
    i_a = np.array(i)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))
    ax1.plot(t_us, i_a, color="black", lw=1.8, label="real core")
    ax1.plot(t_us, v * np.array(t) / l0, color="black", lw=1.1,
             ls="--", label="ideal inductor (L constant)")
    ax1.axhline(isat, color="0.55", lw=0.9, ls=":")
    ax1.text(4, isat + 0.06, "Isat region (1 A)", fontsize=9.5)
    ax1.annotate("knee: L collapses,\ncurrent runs away",
                 (95, 1.45), (48, 2.05),
                 arrowprops=dict(arrowstyle="->", lw=1.1), fontsize=9.5)
    ax1.set_xlabel("time after switch-on (µs)")
    ax1.set_ylabel("inductor current (A)")
    ax1.set_title("Current ramp into saturation (5 V, 470 µH, "
                  "illustrative model)",
                  fontweight="bold")
    ax1.set_ylim(0, 2.6)
    ax1.set_xlim(0, 105)
    ax1.grid(color="0.88", lw=0.6)
    ax1.legend(frameon=False, fontsize=9.5, loc="upper left")

    ii = np.linspace(0, 2.2, 400)
    ax2.plot(ii, l0 / (1 + (ii / isat) ** 6) * 1e6, color="black",
             lw=1.8)
    ax2.axvline(isat, color="0.55", lw=0.9, ls=":")
    ax2.annotate("datasheet Isat is where L has\nfallen by a stated "
                 "amount —\nread the footnote, makers differ",
                 (1.0, 235), (0.55, 330),
                 arrowprops=dict(arrowstyle="->", lw=1.1), fontsize=9.5)
    ax2.set_xlabel("inductor current (A)")
    ax2.set_ylabel("inductance (µH)")
    ax2.set_title("The same story as L against I", fontweight="bold")
    ax2.set_ylim(0, 540)
    ax2.grid(color="0.88", lw=0.6)
    fig.tight_layout()
    save(fig, "saturation-ramp")


def em_wave():
    # The classic three-space diagram: propagation along x, E field
    # oscillating in the x-z plane (red), B field in the x-y plane
    # (blue), in phase, sampled field vectors along the axis.
    fig = plt.figure(figsize=(11.5, 5.0))
    ax = fig.add_subplot(111, projection="3d")
    x = np.linspace(0, 2, 600)                # in wavelengths
    e = np.sin(2 * np.pi * x)
    b = np.sin(2 * np.pi * x)
    ax.plot(x, np.zeros_like(x), e, color="#c1272d", lw=2.4)
    ax.plot(x, b, np.zeros_like(x), color="#1f4e9c", lw=2.4)
    ax.plot(x, np.zeros_like(x), np.zeros_like(x), color="black",
            lw=1.2)
    xs = np.arange(0, 2.001, 1 / 12)
    s = np.sin(2 * np.pi * xs)
    ax.quiver(xs, np.zeros_like(xs), np.zeros_like(xs),
              np.zeros_like(xs), np.zeros_like(xs), s,
              color="#c1272d", lw=1.1, arrow_length_ratio=0.14)
    ax.quiver(xs, np.zeros_like(xs), np.zeros_like(xs),
              np.zeros_like(xs), s, np.zeros_like(xs),
              color="#1f4e9c", lw=1.1, arrow_length_ratio=0.14)
    # wavelength marker under the axis, one full cycle
    ax.plot([0, 1], [0, 0], [1.22, 1.22], color="black",
            lw=1.2)
    for xm in (0, 1):
        ax.plot([xm, xm], [0, 0], [1.12, 1.32],
                color="black", lw=1.2)
    ax.text(0.66, 0, 1.42, "λ (one wavelength)", ha="center",
            fontsize=11)
    ax.text(2.06, 0, -0.38, "direction of travel →", fontsize=11)
    ax.text(0.42, 0, -1.48, "E — electric field", color="#c1272d",
            fontsize=12, fontweight="bold")
    ax.text(1.02, 1.38, 0.1, "B — magnetic field", color="#1f4e9c",
            fontsize=12, fontweight="bold")
    ax.set_xlim(0, 2.45)
    ax.set_ylim(-1.6, 1.6)
    ax.set_zlim(-1.6, 1.6)
    # hand-drawn axes through the origin; the box adds nothing
    ax.plot([0, 0], [-1.35, 1.35], [0, 0], color="0.55", lw=0.9)
    ax.plot([0, 0], [0, 0], [-1.35, 1.35], color="0.55", lw=0.9)
    ax.text(-0.14, 0, 0.14, "x", fontsize=11, style="italic")
    ax.text(0, 1.45, 0, "y", fontsize=11, style="italic")
    ax.text(0, 0, 1.45, "z", fontsize=11, style="italic")
    ax.set_axis_off()
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor("white")
        pane.set_edgecolor("white")
    ax.grid(False)
    ax.view_init(elev=18, azim=-52)
    ax.set_box_aspect((2.45, 1.55, 1.55))
    ax.dist = 7.5
    ax.set_title("An electromagnetic wave: E and B at right angles, "
                 "in phase, travelling together",
                 fontweight="bold", fontsize=12.5)
    fig.tight_layout()
    save(fig, "em-wave")


def main():
    schematics()
    bh_loop()
    saturation_ramp()
    em_wave()


if __name__ == "__main__":
    main()
