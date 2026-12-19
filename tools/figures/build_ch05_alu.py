#!/usr/bin/env python3
"""Build the Chapter 5 7-chip 74HC153 ALU schematic (Version A):
ADD/SUB/AND/OR/XOR, 11 switch bits, 5 LEDs.

Chips: U1 74HC283 (adder, B inverted through XORs when SUB=1,
CIN=SUB), U2/U3 74HC86 (B-invert / A XOR B), U4 74HC08 (AND),
U5 74HC32 (OR), U6/U7 74HC153 (dual 4:1 mux, one per two bits).

Pinouts (all verified in the Chapter 5 research supplements):
- 74HC86/08/32: identical 14-pin layout, nA = 1,4,9,12; nB = 2,5,10,13;
  nY = 3,6,8,11; GND 7, VCC 14 (Nexperia 74HC86 Rev. 6; 74HC32 Rev. 10;
  TI SN74HC08 SCLS081J Rev. J).
- 74HC283: Nexperia Rev. 03 / TI CD74HC283 SCHS176E (scrambled:
  S1 pin 4, S2 pin 1, A3 pin 14, B3 pin 15) - same as the adder figure.
- 74HC153: TI CD74HC153 Rev. C Oct 2003 (1E pin 1, S1 pin 2, 1I3-1I0
  pins 3-6, 1Y pin 7, GND pin 8, 2Y pin 9, 2I0-2I3 pins 10-13,
  S0 pin 14, 2E pin 15, VCC pin 16; CD74HC153E PDIP-16 ACTIVE).

Layout (sheet coordinates, y up): the four quad chips in one column
on the left (U2 top, then U4, U3, U5), the 283 in the middle, the two
153s stacked on the right, LED branches on the far right. Wires are
split at T-junctions/taps; every pin lies on a wire net. Where a wire
must cross another wire it does so without a junction dot (KiCad
convention: a crossing is not a connection) and never through a box.

Nets are defined as lists of polylines (waypoint lists); a polyline
that starts on another polyline's waypoint joins that net. Pin tips
come from kigen's ic_box_def pin_xy, so no pin coordinate is
hand-computed.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic

OUT = str(Path(__file__).resolve().parents[2] / "schematics")

# ---------------------------------------------------------------- chips
# left/right/top/bottom are (pin number, label, etype) in top-to-bottom
# (left/right) or left-to-right (top/bottom) order, as in ic_box_def.
QUAD_LEFT = [("1", "1A", "input"), ("2", "1B", "input"),
             ("4", "2A", "input"), ("5", "2B", "input"),
             ("9", "3A", "input"), ("10", "3B", "input"),
             ("12", "4A", "input"), ("13", "4B", "input")]
QUAD_RIGHT = [("3", "1Y", "output"), ("6", "2Y", "output"),
              ("8", "3Y", "output"), ("11", "4Y", "output")]
# 153: data inputs on the left in source order (AND, OR, XOR, ADD),
# selects last; enables + VCC on top, GND underneath.
MUX153_LEFT = [("5", "1I1", "input"), ("11", "2I1", "input"),
               ("4", "1I2", "input"), ("12", "2I2", "input"),
               ("3", "1I3", "input"), ("13", "2I3", "input"),
               ("6", "1I0", "input"), ("10", "2I0", "input"),
               ("2", "S1", "input"), ("14", "S0", "input")]
MUX153_RIGHT = [("7", "1Y", "output"), ("9", "2Y", "output")]
MUX153_TOP = [("1", "1E", "input"), ("15", "2E", "input"),
              ("16", "VCC", "power_in")]
CHIPS = [
    # ref, lib, value, cx, cy, left, right, top, bottom
    ("U2", "my:IC74HC86", "74HC86", 48.0, 154.0,
     QUAD_LEFT, QUAD_RIGHT, [("14", "VCC", "power_in")],
     [("7", "GND", "power_in")]),
    ("U4", "my:IC74HC08", "74HC08", 48.0, 106.0,
     QUAD_LEFT, QUAD_RIGHT, [("14", "VCC", "power_in")],
     [("7", "GND", "power_in")]),
    ("U3", "my:IC74HC86", "74HC86", 48.0, 58.0,
     QUAD_LEFT, QUAD_RIGHT, [("14", "VCC", "power_in")],
     [("7", "GND", "power_in")]),
    ("U5", "my:IC74HC32", "74HC32", 48.0, 10.0,
     QUAD_LEFT, QUAD_RIGHT, [("14", "VCC", "power_in")],
     [("7", "GND", "power_in")]),
    ("U1", "my:IC74HC283", "74HC283", 135.0, 102.0,
     [("5", "A0", "input"), ("3", "A1", "input"),
      ("14", "A2", "input"), ("12", "A3", "input"),
      ("6", "B0", "input"), ("2", "B1", "input"),
      ("15", "B2", "input"), ("11", "B3", "input"),
      ("7", "CIN", "input")],
     [("4", "S0", "output"), ("1", "S1", "output"),
      ("13", "S2", "output"), ("10", "S3", "output"),
      ("9", "COUT", "output")],
     [("16", "VCC", "power_in")], [("8", "GND", "power_in")]),
    ("U6", "my:IC74HC153", "74HC153", 185.0, 122.0,
     MUX153_LEFT, MUX153_RIGHT, MUX153_TOP,
     [("8", "GND", "power_in")]),
    ("U7", "my:IC74HC153", "74HC153", 185.0, 58.0,
     MUX153_LEFT, MUX153_RIGHT, MUX153_TOP,
     [("8", "GND", "power_in")]),
]

# Gate assignment (gate n handles bit n-1):
#   U2 86#1 B-invert: 1Y=B0', 2Y=B1', 3Y=B2', 4Y=B3' (inputs B_i, SUB)
#   U3 86#2 XOR:     1Y=A0^B0, 2Y=A1^B1, 3Y=A2^B2, 4Y=A3^B3
#   U4 08 AND:       1Y=A0.B0, 2Y=A1.B1, 3Y=A2.B2, 4Y=A3.B3
#   U5 32 OR:        1Y=A0+B0, 2Y=A1+B1, 3Y=A2+B2, 4Y=A3+B3
#   U1 283: A direct, B from U2, CIN=SUB; S0-S3 -> mux I0, COUT -> LED
#   U6 153#1 (bits 0,1): 1I0=S0, 1I1=AND0, 1I2=OR0, 1I3=XOR0;
#                        2I0=S1, 2I1=AND1, 2I2=OR1, 2I3=XOR1
#   U7 153#2 (bits 2,3): 1I0=S2, 1I1=AND2, 1I2=OR2, 1I3=XOR2;
#                        2I0=S3, 2I1=AND3, 2I2=OR3, 2I3=XOR3
# Selects: S1 S0 = 00 ADD/SUB, 01 AND, 10 OR, 11 XOR. 1E/2E tied to GND.

# Input ports (ref, signal, y). x is fixed at PORT_X; y is the top
# tap of that signal's fanout bus, so the port wire joins the bus.
PORT_X = 4.0
PORTS = [("J1", "A0", 132.5), ("J2", "A1", 127.5),
         ("J3", "A2", 84.5), ("J4", "A3", 79.5),
         ("J5", "B0", 171.78), ("J6", "B1", 161.62),
         ("J7", "B2", 151.46), ("J8", "B3", 141.3),
         ("J9", "S1", 104.22), ("J10", "S0", 99.14),
         ("J11", "SUB", 166.7)]
# One vertical fanout bus per input signal (2.0 apart, left of the
# quad column); taps run right to the pin tips at x=32.76. A tap that
# crosses another bus does so without a junction dot: a crossing is
# not a connection (KiCad convention), and the validator only joins
# wires at shared endpoints.
BUS = {"A0": 10.0, "A1": 12.0, "A2": 14.0, "A3": 16.0,
       "B0": 18.0, "B1": 20.0, "B2": 22.0, "B3": 24.0,
       "S1": 26.0, "S0": 28.0, "SUB": 30.0}
CHAN_X = 110.0   # vertical channel between the quad column and the 283
MUX_CHAN = 160.0  # vertical channel between the 283 and the muxes
LED_X = 228.0    # shared GND bus for the LED branches


def lib_for(ref):
    """LibSymbol for a chip ref, from the CHIPS table."""
    for (r, lib, value, cx, cy, left, right, top, bottom) in CHIPS:
        if r != ref:
            continue
        desc = {"U1": "4-bit binary full adder with fast carry",
                "U2": "quad 2-input XOR gate",
                "U3": "quad 2-input XOR gate",
                "U4": "quad 2-input AND gate",
                "U5": "quad 2-input OR gate",
                "U6": "dual 4-to-1 multiplexer",
                "U7": "dual 4-to-1 multiplexer"}[r]
        return kigen.ic_box_def(lib, "U", desc, left=left, right=right,
                                top=top, bottom=bottom)
    raise KeyError(ref)


def build_libs(sch):
    """Add all library symbols; return {ref: {pin: (x, y)}} pin tips."""
    tips = {}
    for (ref, lib, value, cx, cy, left, right, top, bottom) in CHIPS:
        sym = lib_for(ref)
        sch.add_lib(sym)
        tips[ref] = {num: (cx + dx, cy + dy)
                     for num, (dx, dy) in sym.pin_xy.items()}
        sch.place(lib, ref, value, cx, cy)
    for d in (kigen.resistor_def(), kigen.led_def(), kigen.vcc_def(),
              kigen.gnd_def(), kigen.in_port_def()):
        sch.add_lib(d)
    return tips

# ---------------------------------------------------------------- nets
# Each net is a list of polylines (waypoint lists). Consecutive
# waypoints become wire segments; a polyline that starts on another
# polyline's waypoint joins that net. Crossings without a shared
# endpoint are not connections (KiCad convention).

def build_nets(tips):
    def T(ref, pin):
        return tips[ref][pin]

    def Ty(ref, pin):
        return tips[ref][pin][1]

    def vbus(x, ys):
        """Vertical bus polyline, split at every tap y."""
        return [(x, y) for y in sorted(ys, reverse=True)]

    nets = {}
    # --- input fanout: port -> bus -> taps (A to the 283 via the gaps
    # between the quad chips, then down the channel to the A pins) ---
    A_GAP = {"A0": (132.5, 102.0), "A1": (127.5, 103.5),
             "A2": (84.5, 102.0), "A3": (79.5, 103.5)}
    A_TAPS = {"A0": [("U4", "1"), ("U3", "1"), ("U5", "1"), ("U1", "5")],
              "A1": [("U4", "4"), ("U3", "4"), ("U5", "4"), ("U1", "3")],
              "A2": [("U4", "9"), ("U3", "9"), ("U5", "9"), ("U1", "14")],
              "A3": [("U4", "12"), ("U3", "12"), ("U5", "12"), ("U1", "12")]}
    for sig, taps in A_TAPS.items():
        bx = BUS[sig]
        gap_y, chan_x = A_GAP[sig]
        polys = [vbus(bx, [gap_y] + [Ty(r, p) for (r, p) in taps[:3]])]
        for (r, p) in taps[:3]:
            polys.append([(bx, Ty(r, p)), T(r, p)])
        # to the 283: right along the gap, down the channel, right in
        polys.append([(bx, gap_y), (chan_x, gap_y), (chan_x, Ty("U1", taps[3][1])),
                      T("U1", taps[3][1])])
        nets[sig] = polys
    B_TAPS = {"B0": [("U2", "1"), ("U4", "2"), ("U3", "2"), ("U5", "2")],
              "B1": [("U2", "4"), ("U4", "5"), ("U3", "5"), ("U5", "5")],
              "B2": [("U2", "9"), ("U4", "10"), ("U3", "10"), ("U5", "10")],
              "B3": [("U2", "12"), ("U4", "13"), ("U3", "13"), ("U5", "13")]}
    for sig, taps in B_TAPS.items():
        bx = BUS[sig]
        polys = [vbus(bx, [Ty(r, p) for (r, p) in taps])]
        for (r, p) in taps:
            polys.append([(bx, Ty(r, p)), T(r, p)])
        nets[sig] = polys
    # SUB: four XOR inputs on U2 plus the 283 CIN (straight across the
    # gap between U4 and U3 at y=81.68).
    nets["SUB"] = [vbus(BUS["SUB"], [Ty("U2", p) for p in ("2", "5", "10", "13")]
                        + [Ty("U1", "7")]),
                   *[[(BUS["SUB"], Ty("U2", p)), T("U2", p)]
                     for p in ("2", "5", "10", "13")],
                   [(BUS["SUB"], Ty("U1", "7")), T("U1", "7")]]
    # Selects: to U6 over the top of the 283, to U7 straight across
    # below it. The up-legs run in the channel at x=105/106.5.
    nets["S1"] = [vbus(BUS["S1"], [Ty("U6", "2"), Ty("U7", "2"), 36.0]),
                  [(BUS["S1"], 36.0), (105.0, 36.0), (105.0, 136.0),
                   (164.0, 136.0), (164.0, Ty("U6", "2")), T("U6", "2")],
                  [(BUS["S1"], Ty("U7", "2")), T("U7", "2")]]
    nets["S0"] = [vbus(BUS["S0"], [Ty("U6", "14"), Ty("U7", "14"), 33.0]),
                  [(BUS["S0"], 33.0), (106.5, 33.0), (106.5, 138.0),
                   (168.0, 138.0), (168.0, Ty("U6", "14")), T("U6", "14")],
                  [(BUS["S0"], Ty("U7", "14")), T("U7", "14")]]
    # Port wires: port pin tip (PORT_X + 3.81) to the bus top.
    for (ref, sig, y) in PORTS:
        nets[sig].append([(PORT_X + 3.81, y), (BUS[sig], y)])

    # --- B-invert outputs (U2) -> 283 B inputs; jog x 108..114 ---
    for (bit, ypin, bpin, jx) in (("0", "3", "6", 114.0),
                                 ("1", "6", "2", 112.0),
                                 ("2", "8", "15", 110.0),
                                 ("3", "11", "11", 108.0)):
        nets[f"B{bit}n"] = [[T("U2", ypin), (jx, Ty("U2", ypin)),
                            (jx, Ty("U1", bpin)), T("U1", bpin)]]
    # --- AND outputs (U4) -> mux I1 inputs ---
    # AND0/AND1 over the top of the 283 (y=130/132), AND2/AND3 under
    # it (y=76/74); the mux-channel legs are at x=156/159.
    nets["AND0"] = [[T("U4", "3"), (116.0, Ty("U4", "3")), (116.0, 130.0),
                    (156.0, 130.0), (156.0, Ty("U6", "5")), T("U6", "5")]]
    nets["AND1"] = [[T("U4", "6"), (118.0, Ty("U4", "6")), (118.0, 132.0),
                    (159.0, 132.0), (159.0, Ty("U6", "11")), T("U6", "11")]]
    nets["AND2"] = [[T("U4", "8"), (116.0, Ty("U4", "8")), (116.0, 76.0),
                    (150.0, 76.0), (150.0, Ty("U7", "5")), T("U7", "5")]]
    nets["AND3"] = [[T("U4", "11"), (118.0, Ty("U4", "11")), (118.0, 74.0),
                    (153.0, 74.0), (153.0, Ty("U7", "11")), T("U7", "11")]]
    # --- OR outputs (U5) -> mux I2 inputs ---
    # OR0/OR1 over the top of the 283 (y=128/126), OR2/OR3 below it.
    nets["OR0"] = [[T("U5", "3"), (94.0, Ty("U5", "3")), (94.0, 128.0),
                   (153.0, 128.0), (153.0, Ty("U6", "4")), T("U6", "4")]]
    nets["OR1"] = [[T("U5", "6"), (90.0, Ty("U5", "6")), (90.0, 126.0),
                   (150.0, 126.0), (150.0, Ty("U6", "12")), T("U6", "12")]]
    nets["OR2"] = [[T("U5", "8"), (150.0, Ty("U5", "8")),
                   (150.0, Ty("U7", "4")), T("U7", "4")]]
    nets["OR3"] = [[T("U5", "11"), (153.0, Ty("U5", "11")),
                   (153.0, Ty("U7", "12")), T("U7", "12")]]
    # --- XOR outputs (U3) -> mux I3 inputs ---
    # XOR0/XOR1 over the top of the 283 (y=134/131), XOR2/XOR3 below.
    nets["XOR0"] = [[T("U3", "3"), (96.0, Ty("U3", "3")), (96.0, 134.0),
                    (162.0, 134.0), (162.0, Ty("U6", "3")), T("U6", "3")]]
    nets["XOR1"] = [[T("U3", "6"), (92.0, Ty("U3", "6")), (92.0, 131.0),
                    (160.0, 131.0), (160.0, Ty("U6", "13")), T("U6", "13")]]
    nets["XOR2"] = [[T("U3", "8"), (147.0, Ty("U3", "8")),
                    (147.0, Ty("U7", "3")), T("U7", "3")]]
    nets["XOR3"] = [[T("U3", "11"), (144.0, Ty("U3", "11")),
                    (144.0, Ty("U7", "13")), T("U7", "13")]]
    # --- adder sums (U1) -> mux I0 inputs (short jogs in the channel) ---
    nets["SUM0"] = [[T("U1", "4"), (166.0, Ty("U1", "4")),
                    (166.0, Ty("U6", "6")), T("U6", "6")]]
    nets["SUM1"] = [[T("U1", "1"), (166.0, Ty("U1", "1")),
                    (166.0, Ty("U6", "10")), T("U6", "10")]]
    nets["SUM2"] = [[T("U1", "13"), (156.0, Ty("U1", "13")),
                    (156.0, Ty("U7", "6")), T("U7", "6")]]
    nets["SUM3"] = [[T("U1", "10"), (159.0, Ty("U1", "10")),
                    (159.0, Ty("U7", "10")), T("U7", "10")]]
    # --- COUT -> LED branch at the bottom (drops in the channel at
    # x=168, between the 283 and the muxes, to y=22) ---
    nets["COUT"] = [[T("U1", "9"), (168.0, Ty("U1", "9")), (168.0, 22.0),
                    (204.46, 22.0)]]
    # --- mux outputs -> LED branches (1 kOhm to the shared GND bus) ---
    for (ref, pin) in (("U6", "7"), ("U6", "9"), ("U7", "7"), ("U7", "9")):
        nets[f"Y{ref}{pin}"] = [[T(ref, pin), (204.46, Ty(ref, pin))]]
    return nets


# LED branches: (net name, y, resistor ref, LED ref). Resistor centre
# x=207, LED centre x=216, shared GND bus at LED_X=228.
LED_BRANCHES = [("YU67", 124.54, "R1", "D1"), ("YU69", 119.46, "R2", "D2"),
                ("YU77", 60.54, "R3", "D3"), ("YU79", 55.46, "R4", "D4"),
                ("COUT", 22.0, "R5", "D5")]

# Power: (lib, ref, value, symbol x, symbol y, wire polyline). The wire
# ends on the symbol's pin tip: VCC pin at (x, y-2.54), GND pin at
# (x, y+2.54). Symbol refs are #PWR so the validator treats them as
# power sources for the net.
POWER = [
    ("my:VCC", "#PWR01", "+5V", 48.0, 180.0,
     [(48.0, 176.86), (48.0, 177.46)]),
    ("my:GND", "#PWR02", "GND", 55.0, 126.46,
     [(48.0, 131.14), (48.0, 129.0), (55.0, 129.0)]),
    ("my:VCC", "#PWR03", "+5V", 54.0, 132.54,
     [(48.0, 128.86), (48.0, 130.0), (54.0, 130.0)]),
    ("my:GND", "#PWR04", "GND", 55.0, 79.46,
     [(48.0, 83.14), (48.0, 82.0), (55.0, 82.0)]),
    ("my:VCC", "#PWR05", "+5V", 54.0, 85.04,
     [(48.0, 80.86), (54.0, 80.86), (54.0, 82.5)]),
    ("my:GND", "#PWR06", "GND", 56.0, 30.96,
     [(48.0, 35.14), (48.0, 33.5), (56.0, 33.5)]),
    ("my:VCC", "#PWR07", "+5V", 60.0, 37.54,
     [(48.0, 32.86), (60.0, 32.86), (60.0, 35.0)]),
    ("my:GND", "#PWR08", "GND", 48.0, -19.04,
     [(48.0, -12.86), (48.0, -16.5)]),
    ("my:VCC", "#PWR09", "+5V", 135.0, 142.54,
     [(135.0, 127.4), (135.0, 140.0)]),
    ("my:GND", "#PWR10", "GND", 142.0, 72.46,
     [(135.0, 76.6), (135.0, 75.0), (142.0, 75.0)]),
    ("my:GND", "#PWR11", "GND", 179.92, 148.96,
     [(179.92, 149.94), (179.92, 151.5)]),
    ("my:GND", "#PWR12", "GND", 185.0, 148.96,
     [(185.0, 149.94), (185.0, 151.5)]),
    ("my:VCC", "#PWR13", "+5V", 190.08, 154.04,
     [(190.08, 149.94), (190.08, 151.5)]),
    ("my:GND", "#PWR14", "GND", 195.0, 86.46,
     [(185.0, 94.06), (185.0, 92.0), (195.0, 92.0), (195.0, 89.0)]),
    ("my:GND", "#PWR15", "GND", 179.92, 84.96,
     [(179.92, 85.94), (179.92, 87.5)]),
    ("my:GND", "#PWR16", "GND", 185.0, 84.96,
     [(185.0, 85.94), (185.0, 87.5)]),
    ("my:VCC", "#PWR17", "+5V", 190.08, 90.04,
     [(190.08, 85.94), (190.08, 87.5)]),
    ("my:GND", "#PWR18", "GND", 185.0, 23.96,
     [(185.0, 30.06), (185.0, 26.5)]),
    ("my:GND", "#PWR19", "GND", LED_X, 15.46,
     [(LED_X, 22.0), (LED_X, 18.0)]),
]


def alu():
    sch = Schematic()
    tips = build_libs(sch)
    nets = build_nets(tips)
    for (ref, sig, y) in PORTS:
        sch.place("my:IN", ref, sig, PORT_X, y)
    for name, polys in nets.items():
        for poly in polys:
            for p1, p2 in zip(poly, poly[1:]):
                sch.wire(p1, p2)
    # LED branches: 1 kOhm resistor then LED to the shared GND bus.
    for (net, y, rref, dref) in LED_BRANCHES:
        sch.place("my:R", rref, "1k", 207.0, y, angle=90)
        sch.place("my:LED", dref, "LED_RED", 216.0, y, angle=90)
        sch.wire((209.54, y), (212.19, y))     # resistor -> LED anode
        sch.wire((219.81, y), (LED_X, y))      # LED cathode -> GND bus
    ys = [y for (_, y, _, _) in LED_BRANCHES]
    for y1, y2 in zip(ys, ys[1:]):
        sch.wire((LED_X, y1), (LED_X, y2))
    # power symbols
    for (lib, ref, value, x, y, poly) in POWER:
        sch.place(lib, ref, value, x, y, ref_hide=True)
        for p1, p2 in zip(poly, poly[1:]):
            sch.wire(p1, p2)
    return sch


def main():
    name = "ch05-alu-7chip.kicad_sch"
    path = f"{OUT}/{name}"
    with open(path, "w") as f:
        f.write(alu().sexpr())
    errors, warnings = kigen.validate(path)
    print(f"{name}: errors={errors}")
    for w in warnings:
        print(f"  warning: {w}")
    if errors:
        print(f"{name}: VALIDATION FAILED")
        return 1
    print(f"{name}: VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
