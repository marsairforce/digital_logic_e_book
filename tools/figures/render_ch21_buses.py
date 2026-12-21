#!/usr/bin/env python3
"""Chapter 21 figures: everything is a bus.

Original connector silhouettes (not to scale; shapes and pin counts
teach, dimensions do not), house style via blockstyle.py.
Diagrams only; no KiCad sources.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (FancyBboxPatch, Circle, Rectangle,
                                Polygon, Ellipse)

import blockstyle as bs

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "images")
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"),
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name)


def canvas(w=11, h=6.4, ymax=64):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 110)
    ax.set_ylim(0, ymax)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def shell(ax, x, y, w, h, fc=bs.PALE_BLUE, r=1.2):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=bs.LINE, linewidth=1.6))


def label(ax, x, y, text, sub=""):
    ax.text(x, y, text, ha="center", va="center", fontsize=10,
            fontweight="bold", color=bs.INK)
    if sub:
        ax.text(x, y - 3.4, sub, ha="center", va="center",
                fontsize=8, color=bs.INK)


def pins(ax, x, y, rows, pitch=2.3):
    """rows: list of pin counts, top row first, centred on x."""
    for i, n in enumerate(rows):
        yy = y - i * 2.6
        start = x - (n - 1) * pitch / 2
        for j in range(n):
            ax.add_patch(Circle((start + j * pitch, yy), 0.62,
                                facecolor="white", edgecolor=bs.LINE,
                                linewidth=1.1))


def dsub(ax, x, y, w, rows, name, sub):
    # trapezoid D-shell: wide top, narrower bottom
    inset = w * 0.09
    ax.add_patch(Polygon(
        [(x - w / 2, y + 5), (x + w / 2, y + 5),
         (x + w / 2 - inset, y - 5), (x - w / 2 + inset, y - 5)],
        closed=True, facecolor=bs.PALE_BLUE, edgecolor=bs.LINE,
        linewidth=1.6))
    # centre the pin grid vertically in the shell (rows pitch 2.6)
    pins(ax, x, y + (len(rows) - 1) * 2.6 / 2, rows,
         pitch=min(2.3, (w - 4) / max(rows)))
    label(ax, x, y - 8.2, name, sub)


def peripheral_connectors():
    fig, ax = canvas(ymax=70)
    ax.text(55, 67, "Peripheral connectors — silhouettes, not to scale",
            ha="center", fontsize=12, fontweight="bold", color=bs.INK)
    # top row: D-subs and round
    dsub(ax, 18, 55, 32, [13, 12], "DB-25", "25 pins · serial / parallel")
    dsub(ax, 52, 55, 20, [5, 4], "DE-9 (\"DB-9\")", "9 pins · RS-232")
    # PS/2 mini-DIN: circle, 6 pins
    ax.add_patch(Circle((82, 55), 6.4, facecolor=bs.LAVENDER,
                        edgecolor=bs.LINE, linewidth=1.6))
    import math as _m
    for _a in (150, 110, 70, 30, -30, -150):
        dx, dy = 3.9 * _m.cos(_m.radians(_a)), 3.9 * _m.sin(_m.radians(_a))
        ax.add_patch(Circle((82 + dx, 55 + dy), 0.62, facecolor="white",
                            edgecolor=bs.LINE, linewidth=1.1))
    ax.add_patch(Rectangle((80.6, 53.6), 2.8, 2.8, facecolor="white",
                           edgecolor=bs.LINE, linewidth=1.1))
    label(ax, 82, 46.8, "PS/2 mini-DIN", "6 pins · keyboard / mouse")
    # Centronics 36
    shell(ax, 6, 30, 26, 7, fc=bs.TAN)
    for j in range(18):
        ax.plot([8 + j * 1.3, 8 + j * 1.3], [34.6, 36.2],
                color=bs.LINE, lw=1.0)
        ax.plot([8 + j * 1.3, 8 + j * 1.3], [30.8, 32.4],
                color=bs.LINE, lw=1.0)
    label(ax, 19, 26.8, "Centronics 36", "printer end of parallel cable")
    # DIN-5 MIDI
    ax.add_patch(Circle((47, 33.5), 5.6, facecolor=bs.PEACH,
                        edgecolor=bs.LINE, linewidth=1.6))
    import math
    for a in (200, 245, 290, 335, 20):
        rad = math.radians(a)
        ax.add_patch(Circle((47 + 3.2 * math.cos(rad),
                             33.5 + 3.2 * math.sin(rad)), 0.62,
                            facecolor="white", edgecolor=bs.LINE,
                            linewidth=1.1))
    label(ax, 47, 26.8, "DIN-5", "MIDI · audio")
    # FireWire 6-pin: rectangle with one chamfered end
    ax.add_patch(Polygon(
        [(66, 30), (90, 30), (94, 33.5), (90, 37), (66, 37)],
        closed=True, facecolor=bs.PALE_BLUE, edgecolor=bs.LINE,
        linewidth=1.6))
    for dx, dy in [(-4, 1.6), (4, 1.6), (-4, -1.6), (4, -1.6),
                   (0, 1.6), (0, -1.6)]:
        ax.add_patch(Circle((79 + dx, 33.5 + dy), 0.62,
                            facecolor="white", edgecolor=bs.LINE,
                            linewidth=1.1))
    label(ax, 80, 26.8, "FireWire 400", "6 pins · 4-pin = no power")
    # USB row
    usb = [("USB-A", 18, 13, 5.2, "4 pins"), ("USB-B", 40, 10, 7.5, "4 pins"),
           ("Mini-B", 58, 9, 5.5, "5 pins"), ("Micro-B", 76, 11, 3.4, "5 pins"),
           ("USB-C", 96, 12, 4.2, "24 pins")]
    for name, x, w, h, sub in usb:
        r = h / 2 if name == "USB-C" else 0.9
        shell(ax, x - w / 2, 14 - h / 2, w, h, fc=bs.BLUE, r=r)
        if name == "USB-C":
            shell(ax, x - w / 2 + 1.6, 13.1, w - 3.2, 1.8,
                  fc="white", r=0.9)
        label(ax, x, 8.6, name, sub)
    ax.text(55, 2.2, "USB-C: one reversible shell, many buses inside",
            ha="center", fontsize=9, style="italic", color=bs.INK)
    save(fig, "ch21-bus-connectors-peripheral")


def video_network_storage():
    fig, ax = canvas(ymax=70)
    ax.text(55, 67, "Video, network and storage connectors — silhouettes",
            ha="center", fontsize=12, fontweight="bold", color=bs.INK)
    dsub(ax, 17, 55, 22, [5, 5, 5], "VGA DE-15", "15 pins · analogue RGB")
    # DVI: wide shell, pin grid + blade; grid, blade and analogue
    # pins centred as one assembly in the shell (centre x=51, y=55)
    shell(ax, 38, 50.5, 26, 9, fc=bs.PALE_BLUE)
    pins(ax, 48.4, 57.6, [8, 8, 8], pitch=2.15)
    ax.plot([59.9, 59.9], [52.6, 57.4], color=bs.LINE, lw=2.2)
    for dx, dy in [(-1.8, 2.6), (1.8, 2.6), (-1.8, -2.6), (1.8, -2.6)]:
        ax.add_patch(Circle((59.9 + dx, 55 + dy), 0.55,
                            facecolor="white", edgecolor=bs.LINE,
                            linewidth=1.0))
    label(ax, 51, 46.8, "DVI", "TMDS · analogue pins round blade")
    # HDMI: trapezoid-ish with bevelled bottom corners
    ax.add_patch(Polygon(
        [(74, 59), (98, 59), (98, 53), (94, 50.5), (78, 50.5), (74, 53)],
        closed=True, facecolor=bs.LAVENDER, edgecolor=bs.LINE,
        linewidth=1.6))
    pins(ax, 86, 56.4, [10, 9], pitch=2.05)
    label(ax, 86, 46.8, "HDMI", "19 pins · TMDS + audio")
    # DisplayPort: one square corner, one bevelled
    ax.add_patch(Polygon(
        [(8, 38), (30, 38), (30, 31), (26, 28), (8, 28)],
        closed=True, facecolor=bs.PEACH, edgecolor=bs.LINE, linewidth=1.6))
    pins(ax, 19, 35.2, [10, 10], pitch=1.95)
    label(ax, 19, 24.8, "DisplayPort", "20 pins · packetised lanes")
    # S-video mini-DIN 4
    ax.add_patch(Circle((46, 33), 5.6, facecolor=bs.TAN,
                        edgecolor=bs.LINE, linewidth=1.6))
    for dx, dy in [(-2.4, 1.8), (2.4, 1.8), (-2.4, -1.8), (2.4, -1.8)]:
        ax.add_patch(Circle((46 + dx, 33 + dy), 0.62, facecolor="white",
                            edgecolor=bs.LINE, linewidth=1.1))
    label(ax, 46, 24.8, "S-video", "4-pin mini-DIN")
    # RJ45
    shell(ax, 60, 28.5, 15, 10, fc=bs.BLUE, r=0.8)
    ax.add_patch(Rectangle((64.5, 38.5), 6, 2.6, facecolor=bs.BLUE,
                           edgecolor=bs.LINE, linewidth=1.4))
    for j in range(8):
        ax.plot([62 + j * 1.55, 62 + j * 1.55], [30, 34],
                color=bs.LINE, lw=1.1)
    label(ax, 67.5, 24.8, "RJ45 (8P8C)", "8 contacts · Ethernet")
    # BNC
    ax.add_patch(Circle((92, 33), 6.2, facecolor=bs.PALE_BLUE,
                        edgecolor=bs.LINE, linewidth=1.6))
    ax.add_patch(Circle((92, 33), 3.4, facecolor="white",
                        edgecolor=bs.LINE, linewidth=1.3))
    ax.add_patch(Circle((92, 33), 0.8, facecolor=bs.LINE,
                        edgecolor=bs.LINE))
    for a in (35, 215):
        import math
        rad = math.radians(a)
        ax.add_patch(Circle((92 + 6.2 * math.cos(rad),
                             33 + 6.2 * math.sin(rad)), 0.9,
                            facecolor=bs.LINE, edgecolor=bs.LINE))
    label(ax, 92, 24.8, "BNC", "coax · bayonet lock")
    # SATA data + power L-key
    for x, w, n, name, sub in [(16, 17, 7, "SATA data", "7 pins · L-key"),
                               (48, 27, 15, "SATA power", "15 pins · L-key")]:
        shell(ax, x - w / 2, 12.5, w, 5.5, fc=bs.LAVENDER, r=0.7)
        ax.plot([x - w / 2 + 2.2, x - w / 2 + 2.2], [12.5, 15.2],
                color=bs.LINE, lw=1.8)
        for j in range(n):
            px = x - w / 2 + 3.6 + j * (w - 5) / max(n - 1, 1)
            ax.plot([px, px], [14.2, 17.2], color=bs.LINE, lw=1.0)
        label(ax, x, 9.2, name, sub)
    # M.2 edge
    shell(ax, 76, 12.5, 28, 5.5, fc=bs.TAN, r=0.5)
    for j in range(22):
        px = 78.5 + j * 1.12
        if j == 5:
            continue  # key notch
        ax.plot([px, px], [12.5, 15.6], color=bs.DATA, lw=1.2)
    label(ax, 90, 9.2, "M.2 edge", "notch limits fit, not protocol")
    ax.text(55, 2.4, "The notch, blade and bevel are keying: "
            "the standard made physical",
            ha="center", fontsize=9, style="italic", color=bs.INK)
    save(fig, "ch21-bus-connectors-video-storage")


def power_connectors():
    fig, ax = canvas(ymax=58)
    ax.text(55, 55, "Power connectors are standards too — recognition only",
            ha="center", fontsize=12, fontweight="bold", color=bs.INK)
    # IEC C14 inlet: hexagon-ish shell, 3 pins
    ax.add_patch(Polygon(
        [(10, 44), (28, 44), (31, 39), (28, 33), (10, 33), (7, 39)],
        closed=True, facecolor=bs.PALE_BLUE, edgecolor=bs.LINE,
        linewidth=1.6))
    for dx, dy in [(0, 3), (-4.5, -2.6), (4.5, -2.6)]:
        ax.add_patch(Rectangle((19 + dx - 0.7, 38.5 + dy - 1.6), 1.4, 3.2,
                               facecolor="white", edgecolor=bs.LINE,
                               linewidth=1.1))
    label(ax, 19, 29.6, "IEC C14 inlet", "C13 cord · C15 is the kettle one")
    # C5 cloverleaf: three lobes
    for dx, dy in [(0, 3.4), (-3.8, -2.4), (3.8, -2.4)]:
        ax.add_patch(Circle((47 + dx, 38.5 + dy), 4.3, facecolor=bs.PEACH,
                            edgecolor=bs.LINE, linewidth=1.5))
    for dx, dy in [(0, 3.4), (-3.8, -2.4), (3.8, -2.4)]:
        ax.add_patch(Circle((47 + dx, 38.5 + dy), 0.8, facecolor="white",
                            edgecolor=bs.LINE, linewidth=1.1))
    label(ax, 47, 29.6, "IEC C5 / C6", "\"cloverleaf\" · laptop bricks")
    # C7 figure-8
    for dx in (-3.6, 3.6):
        ax.add_patch(Circle((74 + dx, 38.5), 4.6, facecolor=bs.LAVENDER,
                            edgecolor=bs.LINE, linewidth=1.5))
    for dx in (-3.6, 3.6):
        ax.add_patch(Circle((74 + dx, 38.5), 0.8, facecolor="white",
                            edgecolor=bs.LINE, linewidth=1.1))
    label(ax, 74, 29.6, "IEC C7 / C8", "\"figure-8\" · no earth pin")
    # NEMA 5-15 receptacle face
    shell(ax, 92, 31.5, 13, 14, fc=bs.TAN, r=3)
    ax.add_patch(Rectangle((94.9, 39.2), 1.9, 4.6, facecolor=bs.INK,
                           edgecolor=bs.INK))
    ax.add_patch(Rectangle((100.4, 40.2), 1.2, 3.6, facecolor=bs.INK,
                           edgecolor=bs.INK))
    ax.add_patch(Circle((98.5, 35.6), 1.5, facecolor=bs.INK,
                        edgecolor=bs.INK))
    label(ax, 98.5, 29.6, "NEMA 5-15R", "125 V rating · wider neutral")
    # barrel jack + JST/Molex row
    ax.add_patch(Circle((16, 17), 5.2, facecolor=bs.BLUE,
                        edgecolor=bs.LINE, linewidth=1.6))
    ax.add_patch(Circle((16, 17), 2.2, facecolor="white",
                        edgecolor=bs.LINE, linewidth=1.3))
    ax.add_patch(Circle((16, 17), 0.7, facecolor=bs.LINE,
                        edgecolor=bs.LINE))
    label(ax, 16, 9.6, "Barrel jack", "size ≠ voltage — check!")
    shell(ax, 34, 13.5, 20, 7, fc=bs.PALE_BLUE, r=0.8)
    pins(ax, 44, 18.6, [4])
    label(ax, 44, 9.6, "JST / Molex", "keyed housings, many pitches")
    # IDC ribbon header
    shell(ax, 64, 13.5, 30, 7, fc=bs.PEACH, r=0.6)
    pins(ax, 79, 19.2, [10, 10])
    ax.add_patch(Rectangle((77.8, 19.6), 2.4, 1.6, facecolor=bs.PEACH,
                           edgecolor=bs.LINE, linewidth=1.2))
    ax.add_patch(Polygon([(65.2, 20.5), (67.4, 20.5), (66.3, 18.9)],
                         closed=True, facecolor=bs.CONTROL,
                         edgecolor=bs.CONTROL))
    label(ax, 79, 9.6, "IDC ribbon header", "key bump · pin-1 mark")
    ax.text(55, 2.6, "Shape encodes voltage, current and earth: "
            "keying is safety, standardised",
            ha="center", fontsize=9, style="italic", color=bs.INK)
    save(fig, "ch21-bus-connectors-power")


def timeline():
    """Lifeline bars on one shared time axis (Travis: UML timing style).

    Each bar runs from introduction to the standard's general fade
    from new equipment -- approximate, not extinction; niches
    persist. An arrowhead means still in use.
    """
    fig, ax = canvas(h=8.6, ymax=86)
    ax.text(55, 83.5, "Bus lifelines: introduction to general fade",
            ha="center", fontsize=13, fontweight="bold", color=bs.INK)
    ax.text(55, 80.6, "one shared time axis \u00b7 arrow = still in use",
            ha="center", fontsize=9.5, style="italic", color=bs.INK)

    def x(year):
        return 36 + (year - 1958)  # 1 unit per year, 1958..2028

    # (group, colour, [(name, introduced, faded-or-None), ...])
    groups = [
        ("peripheral", bs.BLUE, [
            ("RS-232", 1960, None),
            ("parallel / Centronics", 1970, 2005),
            ("PS/2", 1987, 2015),
            ("FireWire", 1995, 2014),
            ("USB", 1996, None),
            ("USB4", 2019, None),
        ]),
        ("video", bs.PEACH, [
            ("MDA / CGA", 1981, 1990),
            ("VGA", 1987, None),
            ("DVI", 1999, 2020),
            ("HDMI", 2002, None),
            ("DisplayPort", 2006, None),
        ]),
        ("storage", bs.LAVENDER, [
            ("floppy", 1971, 2011),
            ("IDE / ATA", 1986, 2010),
            ("SCSI (parallel)", 1986, 2012),
            ("SATA", 2003, None),
            ("NVMe", 2011, None),
        ]),
        ("network", bs.TAN, [
            ("dial-up modem", 1962, 2010),
            ("Ethernet", 1983, None),
            ("Token Ring", 1985, 2005),
            ("gigabit Ethernet", 1999, None),
            ("10G copper", 2006, None),
        ]),
        ("system", bs.PALE_BLUE, [
            ("Apple II slots", 1977, 1993),
            ("PC / ISA", 1981, 2000),
            ("VMEbus", 1981, None),
            ("PCI", 1992, 2015),
            ("PCIe", 2003, None),
            ("PCIe 5.0", 2019, None),
        ]),
    ]
    # decade gridlines across every lane
    for year in range(1960, 2030, 10):
        ax.plot([x(year), x(year)], [8.5, 77.5], color="#C9D2DC",
                lw=1.0, linestyle=(0, (4, 3)), zorder=0)
        ax.text(x(year), 78.6, str(year), ha="center", fontsize=8.5,
                color=bs.LINE)
        ax.text(x(year), 6.6, str(year), ha="center", fontsize=8.5,
                color=bs.LINE)
    y = 75.2
    for gi, (group, fc, items) in enumerate(groups):
        top = y
        for name, start, end in items:
            ax.text(34.2, y, name, ha="right", va="center",
                    fontsize=8.5, color=bs.INK)
            x0 = x(start)
            x1 = x(2026) if end is None else x(end)
            ax.add_patch(FancyBboxPatch(
                (x0, y - 0.72), x1 - x0, 1.44,
                boxstyle="round,pad=0,rounding_size=0.55",
                facecolor=fc, edgecolor="none", zorder=2))
            ax.text(x0 + 0.7, y, str(start), ha="left", va="center",
                    fontsize=6.8, color=bs.INK, zorder=3)
            if end is None:
                ax.add_patch(Polygon(
                    [(x1, y - 0.95), (x1 + 2.4, y), (x1, y + 0.95)],
                    closed=True, facecolor=fc, edgecolor="none",
                    zorder=2))
            else:
                ax.text(x1 + 0.8, y, f"~{end}", ha="left",
                        va="center", fontsize=6.8, color=bs.LINE)
            y -= 2.38
        mid = (top + y + 2.38) / 2
        ax.text(3.2, mid, group, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color=bs.LINE,
                rotation=90)
        y -= 1.05  # gap between groups
    ax.text(55, 2.8, "Bar end \u2248 general fade from new equipment, "
            "not extinction \u2014 niches persist for decades",
            ha="center", fontsize=9, style="italic", color=bs.INK)
    save(fig, "ch21-bus-timeline")


def parallel_serial_eye():
    fig, ax = canvas(h=6.2, ymax=62)
    ax.text(55, 59.5, "Why serial won: skew, then the embedded clock",
            ha="center", fontsize=12, fontweight="bold", color=bs.INK)
    # left: parallel skew
    bs.block(ax, 4, 34, 16, 16, "sender", "", fc=bs.BLUE)
    bs.block(ax, 42, 34, 16, 16, "receiver", "", fc=bs.PEACH)
    for i in range(6):
        y = 47.5 - i * 2.3
        jog = (i % 3) * 2.2
        bs.route(ax, [(20, y), (30 + jog, y), (30 + jog, y - 1.1),
                      (42, y - 1.1)], color=bs.DATA, lw=1.9)
    ax.text(31, 30.5, "many wires, many arrival times:\nskew eats the bit period",
            ha="center", fontsize=9, color=bs.INK)
    ax.plot([31, 31], [36, 49], color=bs.CONTROL, lw=1.6,
            linestyle=(0, (4, 3)))
    ax.text(31, 51.5, "one clock edge", ha="center", fontsize=8.5,
            color=bs.CONTROL)
    # right: eye diagram
    ax.text(84, 52.5, "differential pair, clock in the data",
            ha="center", fontsize=9.5, fontweight="bold", color=bs.INK)
    import numpy as np
    t = np.linspace(0, 2, 400)
    for phase, amp in [(0, 1), (0.5, -1), (1.0, 1)]:
        for sgn in (1, -1):
            y = 40 + sgn * amp * 6.5 * np.tanh(
                3.2 * np.sin(np.pi * (t + phase)))
            ax.plot(64 + t * 20, y, color=bs.DATA, lw=1.4, alpha=0.75)
    ax.add_patch(Ellipse((84, 40), 15, 8.5, facecolor="none",
                         edgecolor=bs.CONTROL, linewidth=1.8,
                         linestyle=(0, (5, 3))))
    ax.text(84, 40, "eye", ha="center", va="center", fontsize=10,
            fontweight="bold", color=bs.CONTROL,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.text(84, 29.2, "encoding guarantees transitions;\n"
            "receiver recovers the clock",
            ha="center", fontsize=9, color=bs.INK)
    # bottom strip: encoding
    bs.block(ax, 8, 8, 26, 11, "8b/10b", "20% overhead, DC-balanced",
             fc=bs.LAVENDER, fs=10)
    bs.block(ax, 42, 8, 26, 11, "128b/130b", "~1.5% overhead, scrambled",
             fc=bs.TAN, fs=10)
    bs.block(ax, 76, 8, 26, 11, "PAM4 + FEC", "2 bits per symbol",
             fc=bs.PALE_BLUE, fs=10)
    ax.text(55, 3.4, "The clock wire was the first casualty; "
            "the data carries its own timing",
            ha="center", fontsize=9, style="italic", color=bs.INK)
    save(fig, "ch21-bus-parallel-serial")


if __name__ == "__main__":
    peripheral_connectors()
    video_network_storage()
    power_connectors()
    timeline()
    parallel_serial_eye()
