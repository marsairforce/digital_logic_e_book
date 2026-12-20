#!/usr/bin/env python3
"""Render Chapter 4 (audio amplifiers) figures.

Schematic figures draw the shared panel spec from build_ch04_amp.py
(same components/coordinates/wires as the .kicad_sch sources).
Chart figures: BJT/MOSFET I-V families with load line, conduction
angle strip, Class D block diagram.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from build_ch04_amp import PANELS
from blockstyle import BLUE, LAVENDER, ORANGE, PEACH, TAN, block, route
from render_ch03_cookbook import draw_panel

OUT = str(Path(__file__).resolve().parents[2] / "images")
plt.rcParams.update({"font.size": 10})


def save(fig, name):
    base = f"{OUT}/ch04-amp-{name}"
    fig.savefig(base + ".svg", bbox_inches="tight")
    fig.savefig(base + ".png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("wrote", base + ".svg/.png")


def schematics():
    figures = {}
    for panel in PANELS:
        figures.setdefault(panel["figure"], []).append(panel)
    for name, panels in figures.items():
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


def iv_curves():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))
    # BJT: Ic vs Vce for stepped Ib (beta 100, slight Early slope,
    # saturation knee). Load line for +12 V, Rc+Re ~5.7k -> 2.1 mA.
    vce = np.linspace(0, 12, 400)
    for ib in (0, 5, 10, 15, 20, 25):
        ic_sat = ib * 0.1  # mA, beta = 100
        ic = ic_sat * (1 - np.exp(-vce / 0.25)) * (1 + vce / 80)
        ax1.plot(vce, ic, color="black", lw=1.3)
        if ib:
            ax1.text(12.1, ic[-1], f"{ib} µA", va="center", fontsize=9)
    ic_ll = np.maximum(0, (12 - vce) / 5.7)
    ax1.plot(vce, ic_ll, color="black", lw=1.6, ls="--")
    ax1.text(8.6, 0.85, "load line\n+12 V, 5.7 kΩ", fontsize=9,
             rotation=-24)
    q_v, q_i = 4.4, 1.35
    ax1.plot([q_v], [q_i], "ko", ms=6)
    ax1.annotate("Q point\n(idle)", (q_v, q_i), (5.6, 1.9),
                 arrowprops=dict(arrowstyle="->", lw=1.1), fontsize=9.5)
    ax1.axvspan(0, 0.4, color="0.88", zorder=0)
    ax1.text(0.2, 2.45, "sat.", ha="center", fontsize=9, rotation=90)
    ax1.text(9.5, 0.12, "cutoff (Ib = 0)", fontsize=9)
    ax1.set_xlabel("collector–emitter voltage Vce (V)")
    ax1.set_ylabel("collector current Ic (mA)")
    ax1.set_title("BJT output curves, stepped base current",
                  fontweight="bold")
    ax1.set_xlim(0, 13.6)
    ax1.set_ylim(0, 3.0)
    ax1.grid(color="0.85", lw=0.6)

    # MOSFET: Id vs Vds, square-law, lambda small.
    vds = np.linspace(0, 10, 400)
    for vgs in (2, 3, 4, 5, 6):
        k = 0.08  # mA/V^2, illustrative small MOSFET
        vov = vgs - 2.0
        id_lin = k * (2 * vov * vds - vds**2)
        id_sat = k * vov**2
        idd = np.where(vds < vov, np.maximum(id_lin, 0), id_sat)
        idd = idd * (1 + vds / 60)
        ax2.plot(vds, idd, color="black", lw=1.3)
        ax2.text(10.1, idd[-1], f"Vgs {vgs} V", va="center", fontsize=9)
    ax2.text(1.2, 1.15, "linear\n(triode)\nregion", fontsize=9)
    ax2.text(5.0, 0.52, "saturation region\n(the amplifier lives here)",
             fontsize=9)
    ax2.set_xlabel("drain–source voltage Vds (V)")
    ax2.set_ylabel("drain current Id (mA)")
    ax2.set_title("MOSFET output curves, stepped gate voltage",
                  fontweight="bold")
    ax2.set_xlim(0, 11.8)
    ax2.set_ylim(0, 1.5)
    ax2.grid(color="0.85", lw=0.6)
    fig.tight_layout()
    save(fig, "iv-curves")


def conduction():
    t = np.linspace(0, 4 * np.pi, 1200)
    sine = np.sin(t)
    fig, axes = plt.subplots(2, 3, figsize=(11.5, 5.2), sharex=True,
                             sharey=True)
    panels = [
        ("Class A — 360°", 0.55 + 0.45 * sine, "device current\nnever reaches zero"),
        ("Class B — 180° each", np.maximum(sine, 0),
         "one device shown;\nits partner takes the other half"),
        ("Class AB — just over 180°",
         np.maximum(sine + 0.12, 0) / 1.12,
         "small standing bias\nbridges the hand-over"),
        ("Class C — short pulses",
         np.maximum(sine - 0.55, 0) / 0.45,
         "tuned load rebuilds\nthe sine (RF only)"),
        ("Class D — switched",
         (np.sin(t) > np.sin(28 * t) * 0.9).astype(float),
         "PWM: pulse width\ncarries the signal"),
        ("the signal itself", 0.5 + 0.5 * sine,
         "what the load\nshould receive"),
    ]
    for ax, (title, y, note) in zip(axes.flat, panels):
        ax.plot(t, y, color="black", lw=1.4)
        ax.set_title(title, fontweight="bold", fontsize=10.5)
        ax.text(0.03, 0.96, note, transform=ax.transAxes, va="top",
                fontsize=8.5, style="italic")
        ax.set_ylim(-0.15, 1.25)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.suptitle("Conduction angle: how long each output device "
                 "conducts per cycle", fontweight="bold", fontsize=12.5)
    fig.tight_layout()
    save(fig, "conduction-angles")


def class_d_block():
    # Block diagram in the shared house style (blockstyle.py);
    # signal arrows stay neutral -- bus colours are only for buses.
    fig, ax = plt.subplots(figsize=(11.5, 2.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 24)
    ax.axis("off")
    # (x, width, label, sub, fill); every box inside the 0-100 span
    # (the old speaker box ran to x=102 and was clipped).
    boxes = [(2, 13, "audio in", "", TAN),
             (19, 16, "PWM", "modulator", BLUE),
             (39, 23, "MOSFET half-bridge",
              "(fully on / fully off)", ORANGE),
             (66, 16, "LC low-pass", "filter", LAVENDER),
             (86, 12, "speaker", "", PEACH)]
    for x, w, label, sub, fc in boxes:
        block(ax, x, 7, w, 10, label, sub, fc=fc, radius=1.8)
    for (x, w, *_), (next_x, *_) in zip(boxes, boxes[1:]):
        route(ax, [(x + w, 12), (next_x - 0.4, 12)])
    ax.text(27, 20.5, "triangle wave\n~300 kHz", ha="center",
            fontsize=9, style="italic")
    ax.text(50.5, 20.5, "Chapter 1 switching,\n300 000 times a second",
            ha="center", fontsize=9, style="italic")
    ax.text(74, 20.5, "removes the\nswitching, keeps audio",
            ha="center", fontsize=9, style="italic")
    ax.set_title("Class D in one line of boxes", fontweight="bold",
                 fontsize=12.5)
    fig.tight_layout()
    save(fig, "class-d-block")


def main():
    schematics()
    iv_curves()
    conduction()
    class_d_block()


if __name__ == "__main__":
    main()
