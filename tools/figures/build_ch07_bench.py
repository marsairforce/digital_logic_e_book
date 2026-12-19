#!/usr/bin/env python3
"""Build the Chapter 7 bench schematic: NE555 astable (~4096 Hz) ->
one 74HC14 gate as buffer -> 74HC4040, Q11 (divide-by-4096) gives
1 Hz -> one 74HC390 (units decade + tens decade) -> 8 BCD LEDs
(1 kOhm to GND, as in the Chapter 5 adder figure). Reset-at-60:
74HC08 AND of tens Q1.Q2, OR'd through a 74HC32 with the debounced
manual RESET, driving both 390 MR inputs (active HIGH). Debounce:
switch to ground, 10K pull-up, 10K series, 0.1 uF to ground, into a
second gate of the same 74HC14; its output feeds the 74HC32 OR.

Values (all from ch07-research-bench.md, none invented):
  555 RA = 1 kOhm, RB = 15 kOhm fixed + 10 kOhm trimmer, C = 10 nF
  film/ceramic; CONT decoupling 10 nF; LED resistors 1 kOhm (~2.3 mA);
  debounce 10K pull-up / 10K series / 0.1 uF (about 1 ms discharge,
  2 ms charge). Trim for 4096 Hz, i.e. a 1 s blink at 4040 Q11.

Pinouts:
  4040: book text, Chapter 6 (CP=10, MR=11, Q11=1, GND=8, VCC=16).
  390: research file Sec. 3.2 pin description (Nexperia Rev. 6):
  half 1 (units) CP0=1, MR=2, Q0=3, CP1=4, Q1=5, Q2=6, Q3=7, GND=8;
  half 2 (tens) Q3=9, Q2=10, Q1=11, CP1=12, Q0=13, MR=14, CP0=15,
  VCC=16. UNVERIFIED: the research file notes the Rev. 6 pinning
  diagram itself was not confirmed against the extracted table.
  555: industry-standard 8-pin pinout (GND=1, TRIG=2, OUT=3,
  RESET=4, CONT=5, THRES=6, DISCH=7, VCC=8). UNVERIFIED as a
  citation: the research file flags the TI xx555 revision as not
  read in full.
  74HC14 / 74HC08 / 74HC32: standard TI pinning (gate 1: A=1, B=2
  (08/32), Y=3; HC14 gate 1: A=1, Y=2; gate 2: A=3, Y=4; GND=7,
  VCC=14). UNVERIFIED: the research file lifts no HC14/HC08/HC32
  pinout; these are the standard datasheet pin numbers.

What is NOT drawn (deliberately, per the settled bench design):
  No CD74HC4511 and no 7-segment stage (moved to a future
  display-technology chapter); no TLC555; no 74HC160.
  Only the gates actually used are drawn for the HC14/HC08/HC32.
  The unused gates' inputs are tied to GND in the physical build
  (research Sec. 3.2 rule), and the unused 4040 outputs (Q0-Q10)
  are left unconnected in the build (outputs may float); neither
  appears as a pin here, so the validator's every-pin-on-a-wire
  rule is satisfied without drawing floating outputs.
  Decoupling capacitors (100 nF per IC, 10 uF bulk) are build
  practice from the research file, not part of this signal
  schematic, and are not drawn.

Debounce gate count: ONE gate, not two. The research file Sec. 3.2
says "two HC14 inverters in series", but that inverts twice back
to active-LOW, which is wrong for the OR gate: the button pulls
the node LOW when pressed, so a single inverter already gives
HIGH = pressed, which is what the OR input needs. The settled
design (one gate, output to the OR) is what is drawn here.

Layout (sheet coordinates, y up): clock chain across the top
(555 -> HC14 buffer -> 4040), 390 in the middle with units LEDs
to the west and tens LEDs to the east, reset logic (HC08/HC32)
below, debounce network below the HC14. Wires are split at
T-junctions/taps; every pin lies on a wire net. Crossings without
a dot are not connections.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic, LibSymbol, Pin, polyline

OUT = str(Path(__file__).resolve().parents[2] / "schematics")

# IC centres
U1X, U1Y = 32.0, 130.0    # NE555
U2X, U2Y = 80.0, 130.0    # 74HC14
U3X, U3Y = 125.0, 130.0   # 74HC4040
U4X, U4Y = 125.0, 72.0    # 74HC390
U5X, U5Y = 185.0, 45.0    # 74HC08
U6X, U6Y = 185.0, 25.0    # 74HC32

# LED banks: (signal, 390 pin, resistor ref, LED ref, row y)
# Units rows are the 390's left-side Q pins; tens rows the right-side.
UNITS_LEDS = [("Q0", "3", "R1", "D1", 77.08),
              ("Q1", "5", "R2", "D2", 72.0),
              ("Q2", "6", "R3", "D3", 66.92),
              ("Q3", "7", "R4", "D4", 61.84)]
TENS_LEDS = [("Q3", "9", "R8", "D8", 82.16),
             ("Q2", "10", "R7", "D7", 77.08),
             ("Q1", "11", "R6", "D6", 72.0),
             ("Q0", "13", "R5", "D5", 66.92)]
UNITS_BUS_X, TENS_BUS_X = 78.0, 174.0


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


def switch_def():
    """Normally-open pushbutton, vertical: pin 1 top, pin 2 bottom."""
    graphics = [
        polyline([(0, 2.54), (0, 1.27)]),
        polyline([(-1.27, 1.27), (1.27, 1.27)]),
        polyline([(-1.27, -1.27), (1.27, -1.27)]),
        polyline([(0, -1.27), (0, -2.54)]),
        polyline([(-1.27, 1.27), (1.27, -1.27)]),  # open contact arm
    ]
    return LibSymbol(
        "my:SW", "S", "Pushbutton switch, normally open", graphics,
        [Pin("1", "1", "passive", 0, 2.54, 270),
         Pin("2", "2", "passive", 0, -2.54, 90)],
    )


def bench():
    sch = Schematic()
    u555 = kigen.ic_box_def(
        "my:IC555", "U", "NE555 precision timer",
        left=[("2", "TRIG", "input"), ("6", "THRES", "input")],
        right=[("3", "OUT", "output"), ("7", "DISCH", "output"),
               ("5", "CONT", "passive")],
        top=[("4", "RESET", "input"), ("8", "VCC", "power_in")],
        bottom=[("1", "GND", "power_in")])
    u14 = kigen.ic_box_def(
        "my:IC74HC14", "U", "Hex inverting Schmitt trigger (gates used)",
        left=[("1", "1A", "input"), ("3", "2A", "input")],
        right=[("2", "1Y", "output"), ("4", "2Y", "output")],
        top=[("14", "VCC", "power_in")],
        bottom=[("7", "GND", "power_in")])
    u4040 = kigen.ic_box_def(
        "my:IC74HC4040", "U", "12-stage binary ripple counter (Q11 used)",
        left=[("10", "CP", "input")],
        right=[("1", "Q11", "output")],
        top=[("16", "VCC", "power_in")],
        bottom=[("11", "MR", "power_in")])
    u390 = kigen.ic_box_def(
        "my:IC74HC390", "U", "Dual decade ripple counter",
        left=[("1", "CP0u", "input"), ("3", "Q0u", "output"),
              ("5", "Q1u", "output"), ("6", "Q2u", "output"),
              ("7", "Q3u", "output")],
        right=[("9", "Q3t", "output"), ("10", "Q2t", "output"),
               ("11", "Q1t", "output"), ("13", "Q0t", "output"),
               ("15", "CP0t", "input")],
        top=[("16", "VCC", "power_in")],
        bottom=[("2", "MRu", "power_in"), ("4", "CP1u", "input"),
                ("8", "GND", "power_in"), ("12", "CP1t", "input"),
                ("14", "MRt", "power_in")])
    u08 = kigen.ic_box_def(
        "my:IC74HC08", "U", "Quad AND gate (gate 1 used)",
        left=[("1", "1A", "input"), ("2", "1B", "input")],
        right=[("3", "1Y", "output")],
        top=[("14", "VCC", "power_in")],
        bottom=[("7", "GND", "power_in")])
    u32 = kigen.ic_box_def(
        "my:IC74HC32", "U", "Quad OR gate (gate 1 used)",
        left=[("1", "1A", "input"), ("2", "1B", "input")],
        right=[("3", "1Y", "output")],
        top=[("14", "VCC", "power_in")],
        bottom=[("7", "GND", "power_in")])
    for d in (u555, u14, u4040, u390, u08, u32, kigen.resistor_def(),
              kigen.led_def(), capacitor_def(), switch_def(),
              kigen.vcc_def(), kigen.gnd_def()):
        sch.add_lib(d)

    sch.place("my:IC555", "U1", "NE555", U1X, U1Y)
    sch.place("my:IC74HC14", "U2", "74HC14", U2X, U2Y)
    sch.place("my:IC74HC4040", "U3", "74HC4040", U3X, U3Y)
    sch.place("my:IC74HC390", "U4", "74HC390", U4X, U4Y)
    sch.place("my:IC74HC08", "U5", "74HC08", U5X, U5Y)
    sch.place("my:IC74HC32", "U6", "74HC32", U6X, U6Y)
    p555 = {n: (U1X + dx, U1Y + dy) for n, (dx, dy) in u555.pin_xy.items()}
    p14 = {n: (U2X + dx, U2Y + dy) for n, (dx, dy) in u14.pin_xy.items()}
    p4040 = {n: (U3X + dx, U3Y + dy) for n, (dx, dy) in u4040.pin_xy.items()}
    p390 = {n: (U4X + dx, U4Y + dy) for n, (dx, dy) in u390.pin_xy.items()}
    p08 = {n: (U5X + dx, U5Y + dy) for n, (dx, dy) in u08.pin_xy.items()}
    p32 = {n: (U6X + dx, U6Y + dy) for n, (dx, dy) in u32.pin_xy.items()}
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
        """VCC symbol feeding a point (x, y) (resistor tops, etc):
        symbol pin 0.46 above the point, short wire between."""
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
    # TRIG + THRES tied together, tapped at y=130 for the timing node
    w((16.76, 132.54), (16.76, 130.0))
    w((16.76, 130.0), (16.76, 127.46))
    # Timing capacitor C1 (10 nF) from the timing node to GND
    sch.place("my:C", "C1", "10n", 10.0, 118.0)
    w((6.0, 130.0), (10.0, 130.0))
    w((10.0, 130.0), (16.76, 130.0))
    w((10.0, 130.0), (10.0, 120.54))
    w((10.0, 115.46), (10.0, 110.54))
    gnd_at(10.0, 110.54)
    # DISCH node: RA (1 kOhm) from VCC, RB fixed (15 kOhm) + trim
    # (10 kOhm) down to the timing node
    sch.place("my:R", "R11", "1k", 55.0, 140.0)
    vcc_at(55.0, 142.54)
    w((55.0, 137.46), (55.0, 130.0))
    w((47.24, 130.0), (55.0, 130.0))   # DISCH pin -> DISCH node
    sch.place("my:R", "R12", "15k", 55.0, 122.0)
    w((55.0, 130.0), (55.0, 124.54))
    w((55.0, 119.46), (55.0, 114.54))
    sch.place("my:R", "R13", "10k trim", 55.0, 112.0)
    w((55.0, 109.46), (55.0, 100.0))
    w((55.0, 100.0), (6.0, 100.0))
    w((6.0, 100.0), (6.0, 130.0))
    # CONT decoupling C2 (10 nF) to GND
    sch.place("my:C", "C2", "10n", 62.0, 118.0)
    w((47.24, 124.92), (62.0, 124.92))
    w((62.0, 124.92), (62.0, 120.54))
    w((62.0, 115.46), (62.0, 110.54))
    gnd_at(62.0, 110.54)
    # 555 OUT -> HC14 gate 1 (buffer), jogged to the 1A row
    w((47.24, 135.08), (56.0, 135.08))
    w((56.0, 135.08), (56.0, 132.54))
    w((56.0, 132.54), (64.76, 132.54))

    # ---- U2 74HC14 power
    vcc(*p14["14"])
    gnd(*p14["7"])
    # Buffer: 1Y -> 4040 CP, jogged to the CP row
    w((95.24, 132.54), (102.0, 132.54))
    w((102.0, 132.54), (102.0, 130.0))
    w((102.0, 130.0), (109.76, 130.0))

    # ---- U3 74HC4040 power + MR to GND
    vcc(*p4040["16"])
    gnd(*p4040["11"])
    # Q11 (1 Hz) -> units 390 CP0, routed above the 390 box
    w((140.24, 130.0), (148.0, 130.0))
    w((148.0, 130.0), (148.0, 92.0))
    w((148.0, 92.0), (109.76, 92.0))
    w((109.76, 92.0), (109.76, 82.16))

    # ---- U4 74HC390 power
    vcc(*p390["16"])
    gnd(*p390["8"])
    # Units Q0 -> CP1 jumper, tapped off the Q0 LED branch at x=102
    w((102.0, 77.08), (102.0, 50.0))
    w((102.0, 50.0), (119.92, 50.0))
    w((119.92, 50.0), (119.92, 56.76))
    # Tens Q0 -> CP1 jumper, tapped off the Q0 LED branch at x=150
    w((150.0, 66.92), (150.0, 50.0))
    w((150.0, 50.0), (130.08, 50.0))
    w((130.08, 50.0), (130.08, 56.76))
    # Units Q3 -> tens CP0 cascade, under the 390 box
    w((109.76, 61.84), (109.76, 44.0))
    w((109.76, 44.0), (140.24, 44.0))
    w((140.24, 44.0), (140.24, 61.84))

    # ---- LED branches (resistor then LED, to a shared GND bus)
    for sig, num, rref, dref, y in UNITS_LEDS:
        x, _ = p390[num]
        sch.place("my:R", rref, "1k", 95.0, y, angle=90)
        sch.place("my:LED", dref, "LED_RED", 86.0, y, angle=270)
        if y == 77.08:  # Q0 branch carries the CP1 tap at x=102
            w((x, y), (102.0, y))
            w((102.0, y), (97.54, y))
        else:
            w((x, y), (97.54, y))
        w((92.46, y), (89.81, y))        # resistor -> LED anode
        w((82.19, y), (UNITS_BUS_X, y))  # LED cathode -> GND bus
    for y1, y2 in zip([r[4] for r in UNITS_LEDS],
                      [r[4] for r in UNITS_LEDS][1:]):
        w((UNITS_BUS_X, y1), (UNITS_BUS_X, y2))
    sch.place("my:GND", "#PWR99", "GND", UNITS_BUS_X, 54.3, ref_hide=True)
    w((UNITS_BUS_X, 61.84), (UNITS_BUS_X, 56.84))
    for sig, num, rref, dref, y in TENS_LEDS:
        x, _ = p390[num]
        sch.place("my:R", rref, "1k", 157.0, y, angle=90)
        sch.place("my:LED", dref, "LED_RED", 166.0, y, angle=90)
        if y == 77.08:    # Q2 branch carries the AND tap at x=148
            w((x, y), (148.0, y))
            w((148.0, y), (154.46, y))
        elif y == 72.0:   # Q1 branch carries the AND tap at x=152
            w((x, y), (152.0, y))
            w((152.0, y), (154.46, y))
        elif y == 66.92:  # Q0 branch carries the CP1 tap at x=150
            w((x, y), (150.0, y))
            w((150.0, y), (154.46, y))
        else:
            w((x, y), (154.46, y))
        w((159.54, y), (162.19, y))      # resistor -> LED anode
        w((169.81, y), (TENS_BUS_X, y))  # LED cathode -> GND bus
    for y1, y2 in zip([r[4] for r in TENS_LEDS],
                      [r[4] for r in TENS_LEDS][1:]):
        w((TENS_BUS_X, y1), (TENS_BUS_X, y2))
    sch.place("my:GND", "#PWR98", "GND", TENS_BUS_X, 61.84, ref_hide=True)
    w((TENS_BUS_X, 66.92), (TENS_BUS_X, 64.38))

    # ---- Reset-at-60: AND (tens Q1.Q2) -> OR -> both 390 MR pins
    w((148.0, 77.08), (148.0, 47.54))
    w((148.0, 47.54), (169.76, 47.54))
    w((152.0, 72.0), (152.0, 42.46))
    w((152.0, 42.46), (169.76, 42.46))
    # MR bus: both MR pins down to y=48, then east to the OR output
    w((114.84, 56.76), (114.84, 48.0))
    w((135.16, 56.76), (135.16, 48.0))
    w((114.84, 48.0), (135.16, 48.0))
    w((135.16, 48.0), (208.0, 48.0))
    w((208.0, 48.0), (208.0, 25.0))
    w((208.0, 25.0), (200.24, 25.0))

    # ---- U5 74HC08 power; AND output -> OR input 1A
    vcc(*p08["14"])
    gnd(*p08["7"])
    w((200.24, 45.0), (212.0, 45.0))
    w((212.0, 45.0), (212.0, 27.54))
    w((212.0, 27.54), (169.76, 27.54))

    # ---- U6 74HC32 power
    vcc(*p32["14"])
    gnd(*p32["7"])

    # ---- Debounce: pull-up R9, switch S1 to GND, series R10,
    # 0.1 uF C3 to GND, into HC14 gate 2; 2Y -> OR input 1B
    sch.place("my:R", "R9", "10k", 45.0, 108.0)
    vcc_at(45.0, 110.54)
    w((45.0, 105.46), (45.0, 100.0))
    w((45.0, 100.0), (45.0, 94.54))
    w((45.0, 100.0), (52.46, 100.0))
    sch.place("my:SW", "S1", "RESET", 45.0, 92.0)
    w((45.0, 89.46), (45.0, 86.54))
    gnd_at(45.0, 86.54)
    sch.place("my:R", "R10", "10k", 55.0, 100.0, angle=90)
    sch.place("my:C", "C3", "100n", 59.0, 94.0)
    w((57.54, 100.0), (59.0, 100.0))
    w((59.0, 100.0), (62.0, 100.0))
    w((59.0, 100.0), (59.0, 96.54))
    w((59.0, 91.46), (59.0, 88.54))
    gnd_at(59.0, 88.54)
    w((62.0, 100.0), (62.0, 127.46))
    w((62.0, 127.46), (64.76, 127.46))
    # Debounced RESET (2Y) -> OR input 1B, down the middle then east
    w((95.24, 127.46), (100.0, 127.46))
    w((100.0, 127.46), (100.0, 22.46))
    w((100.0, 22.46), (169.76, 22.46))
    return sch


def main():
    name = "ch07-seconds-counter.kicad_sch"
    path = f"{OUT}/{name}"
    with open(path, "w") as f:
        f.write(bench().sexpr())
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
