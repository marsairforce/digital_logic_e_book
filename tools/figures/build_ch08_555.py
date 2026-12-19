#!/usr/bin/env python3
"""Build the Chapter 8 NE555 astable schematic (1 Hz design).

Values (all from ch08-research-555.md Sec. 2.2/2.6, none invented):
  R1 = 6.8 kOhm (VCC -> DISCH), R2 = 150 kOhm (DISCH -> THRES),
  C1 = 4.7 uF (THRES/TRIG node -> GND): design frequency 0.9986 Hz.
  THRES shorted to TRIG; RESET tied to VCC; CONT through 0.01 uF
  (10 nF) to GND. OUT drives a 1 kOhm + LED branch to GND (the
  Chapter 7 LED convention, ~2.3 mA) and a labelled CLK OUT
  terminal for the divider-chain build.

Pinout (research Sec. 2.1, verified in every datasheet listed
there): 1 GND, 2 TRIG, 3 OUT, 4 RESET, 5 CONT, 6 THRES, 7 DISCH,
8 VCC. The IC box uses the same pin arrangement as the Chapter 7
bench figure's 555, so the two figures read the same way.

What is NOT drawn (deliberately, per the task spec): no VCC
decoupling capacitor -- build practice, as in the Chapter 7
figure, not part of this signal schematic. No Pierce or 4060
circuit: both are explicitly deferred.

Layout (sheet coordinates, y up): timing node on the left (C1
under the THRES/TRIG tie, R2's return along the bottom), DISCH
node on the right (R1 up to VCC, R2 down to the return), CONT
decoupling between the chip and the DISCH chain, OUT east to
the LED branch with the CLK OUT terminal tapped off it. Wires
are split at T-junctions/taps; every pin lies on a wire net.
One plain crossing, no dot, is unavoidable in this layout: the
OUT wire crosses the DISCH-chain vertical at (72, 65.08) -- the
same convention as the Chapter 7 figure's CONT/DISCH crossing.
Crossings without a dot are not connections.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic, LibSymbol, Pin, polyline

OUT = str(Path(__file__).resolve().parents[2] / "schematics")

# IC centre
U1X, U1Y = 45.0, 60.0    # NE555

# Node geometry (shared with render_ch08_555.py)
SPINE_X = 8.0     # R2 return spine, far left
TIMING_Y = 60.0   # THRES/TRIG/C1/R2-return node
RETURN_Y = 30.0   # R2 return along the bottom
C1_X = 16.0       # timing capacitor
DISCH_X = 72.0    # R1/R2 chain
C2_X = 62.0       # CONT decoupling capacitor
CLK_X = 64.0      # CLK OUT terminal tap on the OUT net
GND_X = 98.0      # LED cathode drop to GND


def capacitor_def():
    """Two-plate capacitor, vertical: pin 1 top, pin 2 bottom."""
    graphics = [
        polyline([(0, 2.54), (0, 0.635)]),
        polyline([(-1.27, 0.635), (1.27, 0.635)]),
        polyline([(-1.27, -0.635), (1.27, -0.635)]),
        polyline([(0, -0.635), (0, -2.54)]),
    ]
    return LibSymbol(
        "my:C", "C", "Capacitor", graphics,
        [Pin("1", "1", "passive", 0, 2.54, 270),
         Pin("2", "2", "passive", 0, -2.54, 90)],
    )


def astable():
    sch = Schematic()
    u555 = kigen.ic_box_def(
        "my:IC555", "U", "NE555 precision timer",
        left=[("2", "TRIG", "input"), ("6", "THRES", "input")],
        right=[("3", "OUT", "output"), ("7", "DISCH", "output"),
               ("5", "CONT", "passive")],
        top=[("4", "RESET", "input"), ("8", "VCC", "power_in")],
        bottom=[("1", "GND", "power_in")])
    for d in (u555, kigen.resistor_def(), kigen.led_def(),
              capacitor_def(), kigen.vcc_def(), kigen.gnd_def(),
              kigen.in_port_def()):
        sch.add_lib(d)

    sch.place("my:IC555", "U1", "NE555", U1X, U1Y)
    p555 = {n: (U1X + dx, U1Y + dy) for n, (dx, dy) in u555.pin_xy.items()}
    w = sch.wire
    pwr = [0]  # running #PWR ref counter

    def vcc(x, pin_y):
        """VCC symbol above a pin tip: short wire tip -> symbol pin."""
        pwr[0] += 1
        sch.place("my:VCC", f"#PWR{pwr[0]:02d}", "+5V", x, pin_y + 3.0,
                  ref_hide=True)
        w((x, pin_y), (x, pin_y + 0.46))

    def gnd(x, pin_y):
        """GND symbol below a pin tip: short wire tip -> symbol pin."""
        pwr[0] += 1
        sch.place("my:GND", f"#PWR{pwr[0]:02d}", "GND", x, pin_y - 3.0,
                  ref_hide=True)
        w((x, pin_y), (x, pin_y - 0.46))

    def vcc_at(x, y):
        """VCC symbol feeding a point (x, y): symbol pin 0.46 above
        the point, short wire between."""
        pwr[0] += 1
        sch.place("my:VCC", f"#PWR{pwr[0]:02d}", "+5V", x, y + 3.0,
                  ref_hide=True)
        w((x, y), (x, y + 0.46))

    def gnd_at(x, y):
        """GND symbol draining a point (x, y): symbol pin 0.46 below
        the point, short wire between."""
        pwr[0] += 1
        sch.place("my:GND", f"#PWR{pwr[0]:02d}", "GND", x, y - 3.0,
                  ref_hide=True)
        w((x, y), (x, y - 0.46))

    # ---- U1 NE555 power + strapping
    vcc(*p555["4"])   # RESET tied to VCC
    vcc(*p555["8"])
    gnd(*p555["1"])

    # ---- Timing node: TRIG + THRES tied together, C1 to GND,
    # R2's return up the far-left spine
    tie_x = p555["2"][0]
    w(p555["2"], (tie_x, TIMING_Y))
    w((tie_x, TIMING_Y), p555["6"])
    w((SPINE_X, TIMING_Y), (C1_X, TIMING_Y))
    w((C1_X, TIMING_Y), (tie_x, TIMING_Y))
    sch.place("my:C", "C1", "4.7u", C1_X, 48.0)
    w((C1_X, TIMING_Y), (C1_X, 50.54))
    w((C1_X, 45.46), (C1_X, 42.0))
    gnd_at(C1_X, 42.0)
    w((SPINE_X, TIMING_Y), (SPINE_X, RETURN_Y))
    w((SPINE_X, RETURN_Y), (DISCH_X, RETURN_Y))

    # ---- DISCH node: R1 (6.8 kOhm) from VCC, R2 (150 kOhm)
    # down to the timing-node return
    sch.place("my:R", "R1", "6.8k", DISCH_X, 70.0)
    vcc_at(DISCH_X, 72.54)
    w((DISCH_X, 67.46), (DISCH_X, TIMING_Y))
    w(p555["7"], (DISCH_X, TIMING_Y))
    sch.place("my:R", "R2", "150k", DISCH_X, 50.0)
    w((DISCH_X, TIMING_Y), (DISCH_X, 52.54))
    w((DISCH_X, 47.46), (DISCH_X, RETURN_Y))

    # ---- CONT decoupling C2 (0.01 uF) to GND
    sch.place("my:C", "C2", "10n", C2_X, 44.0)
    w(p555["5"], (C2_X, p555["5"][1]))
    w((C2_X, p555["5"][1]), (C2_X, 46.54))
    w((C2_X, 41.46), (C2_X, 38.0))
    gnd_at(C2_X, 38.0)

    # ---- OUT: CLK OUT terminal tap, then 1 kOhm + LED to GND.
    # The OUT wire crosses the DISCH-chain vertical at
    # (DISCH_X, OUT row) with no dot: not a connection.
    out_y = p555["3"][1]
    w(p555["3"], (CLK_X, out_y))
    w((CLK_X, out_y), (77.46, out_y))
    sch.place("my:IN", "J1", "CLK OUT", CLK_X, 74.0, angle=270)
    w((CLK_X, out_y), (CLK_X, 70.19))
    sch.place("my:R", "R3", "1k", 80.0, out_y, angle=90)
    w((82.54, out_y), (86.19, out_y))
    sch.place("my:LED", "D1", "LED_RED", 90.0, out_y, angle=90)
    w((93.81, out_y), (GND_X, out_y))
    w((GND_X, out_y), (GND_X, 40.0))
    gnd_at(GND_X, 40.0)
    return sch


def main():
    name = "ch08-555-astable.kicad_sch"
    path = f"{OUT}/{name}"
    with open(path, "w") as f:
        f.write(astable().sexpr())
    errors, warnings = kigen.validate(path)
    print(f"{name}: errors={len(errors)}")
    for e in errors:
        print(f"  error: {e}")
    for w in warnings:
        print(f"  warning: {w}")
    if errors:
        print(f"{name}: VALIDATION FAILED")
        return 1
    print(f"{name}: VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
