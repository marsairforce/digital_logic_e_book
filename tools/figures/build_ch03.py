#!/usr/bin/env python3
"""Build Chapter 3 schematics: RTL NOR, DTL NAND, TTL NAND, ECL NOR, NMOS NOT.

Conventions follow build_ch01/build_ch02: sheet coordinates, y up,
NPN base left / collector top-right / emitter bottom-right,
NMOS gate left / drain top-right / source bottom-right.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from kigen import Schematic

# Rendered figures draw transistors in the circled symbol style
# (Chapters 1-2 presentation); KiCad sources keep simplified
# uncircled symbols. Same circuits and routing.

OUT = str(Path(__file__).resolve().parents[2] / "schematics")


def rtl_nor():
    """Discrete RTL NOR, Apollo-style: two 2N3904s in parallel under one
    4.7k pull-up, 47k base resistors, LED indicator on the output."""
    sch = Schematic()
    for d in (kigen.resistor_def(), kigen.led_def(), kigen.vcc_def(),
              kigen.gnd_def(), kigen.npn_def(), kigen.in_port_def()):
        sch.add_lib(d)
    sch.place("my:VCC", "#PWR01", "+5V", 60.0, 52.0, ref_hide=True)
    sch.place("my:R", "R1", "4.7k", 60.0, 44.0)
    sch.place("my:NPN", "Q1", "2N3904", 50.0, 34.0)
    sch.place("my:NPN", "Q2", "2N3904", 70.0, 34.0)
    sch.place("my:GND", "#PWR02", "GND", 51.905, 10.0, ref_hide=True)
    sch.place("my:GND", "#PWR03", "GND", 71.905, 10.0, ref_hide=True)
    sch.wire((60.0, 49.46), (60.0, 46.54))        # VCC -> R1
    sch.wire((51.905, 41.46), (60.0, 41.46))      # output bus (split at taps)
    sch.wire((60.0, 41.46), (71.905, 41.46))
    sch.wire((71.905, 41.46), (86.0, 41.46))
    sch.wire((51.905, 41.46), (51.905, 37.81))    # bus -> Q1 C
    sch.wire((71.905, 41.46), (71.905, 37.81))    # bus -> Q2 C
    sch.wire((51.905, 30.19), (51.905, 12.54))    # Q1 E -> GND
    sch.wire((71.905, 30.19), (71.905, 12.54))    # Q2 E -> GND
    # input A -> Q1 base
    sch.place("my:IN", "J1", "A", 22.0, 34.0)
    sch.place("my:R", "R2", "47k", 40.0, 34.0, angle=90)
    sch.wire((25.81, 34.0), (37.46, 34.0))
    sch.wire((42.54, 34.0), (46.19, 34.0))
    # input B -> Q2 base (routed under, then up between the transistors)
    sch.place("my:IN", "J2", "B", 22.0, 20.0)
    sch.place("my:R", "R3", "47k", 40.0, 20.0, angle=90)
    sch.wire((25.81, 20.0), (37.46, 20.0))
    sch.wire((42.54, 20.0), (64.0, 20.0))
    sch.wire((64.0, 20.0), (64.0, 34.0))
    sch.wire((64.0, 34.0), (66.19, 34.0))
    # LED indicator branch (lights when output is HIGH)
    sch.wire((86.0, 41.46), (86.0, 36.54))
    sch.place("my:R", "R4", "330", 86.0, 34.0)
    sch.wire((86.0, 31.46), (86.0, 30.81))
    sch.place("my:LED", "D1", "LED_RED", 86.0, 27.0)
    sch.wire((86.0, 23.19), (86.0, 12.54))
    sch.place("my:GND", "#PWR04", "GND", 86.0, 10.0, ref_hide=True)
    # output port
    sch.place("my:IN", "J3", "Y", 90.0, 41.46)
    sch.wire((86.0, 41.46), (93.81, 41.46))
    return sch


def dtl_nand():
    """Textbook discrete DTL NAND: input diodes do the AND, two
    level-shift diodes set the threshold, one NPN drives the output.
    Resistor values are the textbook discrete version, not the IC's."""
    sch = Schematic()
    for d in (kigen.resistor_def(), kigen.diode_def(), kigen.vcc_def(),
              kigen.gnd_def(), kigen.npn_def(), kigen.in_port_def()):
        sch.add_lib(d)
    sch.place("my:VCC", "#PWR01", "+5V", 40.0, 52.0, ref_hide=True)
    sch.place("my:R", "R1", "4.7k", 40.0, 44.0)
    sch.place("my:DIODE", "D1", "1N4148", 34.0, 44.0, angle=90)
    sch.place("my:DIODE", "D2", "1N4148", 34.0, 34.0, angle=90)
    sch.place("my:DIODE", "D3", "1N4148", 40.0, 34.0)
    sch.place("my:DIODE", "D4", "1N4148", 40.0, 26.0)
    sch.place("my:NPN", "Q1", "2N3904", 49.81, 20.0)
    sch.place("my:R", "R2", "2.2k", 51.715, 32.0)
    sch.place("my:VCC", "#PWR02", "+5V", 51.715, 39.0, ref_hide=True)
    sch.place("my:GND", "#PWR03", "GND", 51.715, 10.0, ref_hide=True)
    sch.wire((40.0, 49.46), (40.0, 46.54))        # VCC -> R1
    sch.place("my:IN", "J1", "A", 22.0, 44.0)
    sch.wire((25.81, 44.0), (31.46, 44.0))        # A -> D1 anode
    sch.place("my:IN", "J2", "B", 22.0, 34.0)
    sch.wire((25.81, 34.0), (31.46, 34.0))        # B -> D2 anode
    sch.wire((36.54, 44.0), (36.54, 34.0))        # cathodes common
    sch.wire((36.54, 41.46), (40.0, 41.46))       # to node X (R1 bottom)
    sch.wire((40.0, 41.46), (40.0, 36.54))        # X -> D3 anode
    sch.wire((40.0, 31.46), (40.0, 28.54))        # D3 cathode -> D4 anode
    sch.wire((40.0, 23.46), (40.0, 20.0))         # D4 cathode -> Q1 base
    sch.wire((40.0, 20.0), (46.0, 20.0))
    sch.wire((51.715, 36.46), (51.715, 34.54))    # VCC -> R2
    sch.wire((51.715, 29.46), (51.715, 27.0))     # R2 -> output node
    sch.wire((51.715, 27.0), (51.715, 23.81))     # output node -> Q1 collector
    sch.wire((51.715, 16.19), (51.715, 12.54))    # Q1 emitter -> GND
    sch.place("my:IN", "J3", "Y", 62.0, 27.0)
    sch.wire((51.715, 27.0), (65.81, 27.0))       # collector node -> output
    return sch


def ttl_nand():
    """Layout spread (circled-figure pass): phase splitter +8,
totem pole +16 in x so circled symbols/labels clear each other;
A/B input ports stay put. Discrete equivalent of one 7400 NAND gate: multi-emitter input
    drawn as two NPNs with common base and collector (the textbook
    equivalent circuit), phase splitter, totem-pole output with the
    series diode. Resistor values are the classic 7400 values."""
    sch = Schematic()
    for d in (kigen.resistor_def(), kigen.diode_def(), kigen.vcc_def(),
              kigen.gnd_def(), kigen.npn_def(), kigen.in_port_def()):
        sch.add_lib(d)
    # input stage: R1 + multi-emitter Q1 (Q1A/Q1B equivalent)
    sch.place("my:VCC", "#PWR01", "+5V", 36.19, 58.0, ref_hide=True)
    sch.place("my:R", "R1", "4k", 36.19, 52.0)
    sch.place("my:NPN", "Q1A", "2N3904", 40.0, 40.0)
    sch.place("my:NPN", "Q1B", "2N3904", 40.0, 26.0)
    sch.wire((36.19, 55.46), (36.19, 54.54))      # VCC -> R1
    # common base drop at x=33.5, clear of the figure's circled
    # Q1A/Q1B symbols, then in along each base lead
    sch.wire((36.19, 49.46), (36.19, 45.0))
    sch.wire((36.19, 45.0), (33.5, 45.0))
    sch.wire((33.5, 45.0), (33.5, 40.0))
    sch.wire((33.5, 40.0), (36.19, 40.0))         # -> Q1A base
    sch.wire((33.5, 40.0), (33.5, 26.0))
    sch.wire((33.5, 26.0), (36.19, 26.0))         # -> Q1B base
    # Q1A collector around the right of its symbol to the common
    # collector node: down the pin column it would pass through
    # Q1A's emitter pin and short collector to emitter. The drop
    # at x=47.5 crosses the A wire (no junction = no connection).
    sch.wire((41.905, 43.81), (41.905, 46.5))
    sch.wire((41.905, 46.5), (47.5, 46.5))
    sch.wire((47.5, 46.5), (47.5, 33.0))
    sch.wire((41.905, 33.0), (41.905, 29.81))     # Q1B collector
    sch.wire((41.905, 33.0), (47.5, 33.0))        # collectors -> Q2 base
    sch.wire((47.5, 33.0), (60.19, 33.0))
    sch.place("my:IN", "J1", "A", 56.0, 35.0, angle=180)
    sch.wire((41.905, 36.19), (41.905, 35.0))     # Q1A emitter -> A
    sch.wire((41.905, 35.0), (52.19, 35.0))
    sch.place("my:IN", "J2", "B", 56.0, 22.19, angle=180)
    sch.wire((41.905, 22.19), (41.905, 20.5))     # Q1B emitter -> B
    sch.wire((41.905, 20.5), (52.19, 20.5))
    sch.wire((52.19, 20.5), (52.19, 22.19))
    # phase splitter Q2 with collector/emitter resistors
    sch.place("my:NPN", "Q2", "2N3904", 64.0, 33.0)
    sch.place("my:R", "R2", "1.6k", 65.905, 44.0)
    sch.place("my:VCC", "#PWR02", "+5V", 65.905, 52.0, ref_hide=True)
    sch.place("my:R", "R3", "1k", 65.905, 22.0)
    sch.place("my:GND", "#PWR03", "GND", 65.905, 16.0, ref_hide=True)
    sch.wire((65.905, 49.46), (65.905, 46.54))    # VCC -> R2
    sch.wire((65.905, 41.46), (65.905, 36.81))    # R2 -> Q2 collector
    sch.wire((65.905, 29.19), (65.905, 26.0))     # Q2 emitter -> Q4 base tap
    sch.wire((65.905, 26.0), (65.905, 24.54))     # -> R3
    sch.wire((65.905, 19.46), (65.905, 18.54))    # R3 -> GND
    # totem pole: Q3 top, D1, Q4 bottom
    sch.place("my:NPN", "Q3", "2N3904", 88.0, 44.0)
    sch.place("my:R", "R4", "130", 89.905, 52.0)
    sch.place("my:VCC", "#PWR04", "+5V", 89.905, 60.0, ref_hide=True)
    sch.place("my:DIODE", "D1", "1N4148", 89.905, 34.0)
    sch.place("my:NPN", "Q4", "2N3904", 88.0, 20.0)
    sch.place("my:GND", "#PWR05", "GND", 89.905, 10.0, ref_hide=True)
    # base rises/drops at x=82, clear of the circled Q3/Q4 symbols
    sch.wire((65.905, 41.46), (82.0, 41.46))
    sch.wire((82.0, 41.46), (82.0, 44.0))         # Q2 collector -> Q3 base
    sch.wire((82.0, 44.0), (84.19, 44.0))
    sch.wire((89.905, 57.46), (89.905, 54.54))    # VCC -> R4
    sch.wire((89.905, 49.46), (89.905, 47.81))    # R4 -> Q3 collector
    sch.wire((89.905, 40.19), (89.905, 36.54))    # Q3 emitter -> D1 anode
    sch.wire((89.905, 31.46), (89.905, 27.0))     # D1 cathode -> output
    sch.wire((89.905, 23.81), (89.905, 27.0))     # Q4 collector -> output
    sch.wire((65.905, 26.0), (82.0, 26.0))
    sch.wire((82.0, 26.0), (82.0, 20.0))          # Q2 emitter -> Q4 base
    sch.wire((82.0, 20.0), (84.19, 20.0))
    sch.wire((89.905, 16.19), (89.905, 12.54))    # Q4 emitter -> GND
    sch.place("my:IN", "J3", "Y", 100.0, 27.0)
    sch.wire((89.905, 27.0), (103.81, 27.0))       # output node -> Y
    return sch


def ecl_nor():
    """Discrete 2-input ECL OR/NOR gate (MECL 10K style): differential
    pair steering a tail current, one emitter follower per output,
    50 ohm termination to -2 V on each output. Collector/tail resistor
    values are typical textbook values for a discrete build, not the
    IC's internal resistors.

    Layout notes (fine-tooth-comb pass): the reference side is spread
    right so the NOR port terminates its wire clear of R2, R3 crosses
    the common-emitter bus well away from the Rtail junction dot
    (no dot = no connection), and the B input rises at x=47 so its
    bus crossing is likewise clear of both emitter pins. Output
    ports are rotated 180 degrees so their pin tips face the circuit
    and the wire ends at the port stub instead of running through
    the circle."""
    sch = Schematic()
    for d in (kigen.resistor_def(), kigen.vcc_def(), kigen.vee_def(),
              kigen.vtt_def(), kigen.npn_def(), kigen.in_port_def()):
        sch.add_lib(d)
    # collector resistors to VCC (ground rail)
    sch.place("my:VCC", "#PWR01", "VCC", 42.0, 52.0, ref_hide=True)
    sch.place("my:R", "R1", "220", 42.0, 44.0)
    sch.place("my:VCC", "#PWR02", "VCC", 79.905, 52.0, ref_hide=True)
    sch.place("my:R", "R2", "220", 79.905, 44.0)
    sch.wire((42.0, 49.46), (42.0, 46.54))
    sch.wire((79.905, 49.46), (79.905, 46.54))
    # differential pair: Q1A/Q1B inputs (left, spaced wide), Q2 reference
    sch.place("my:NPN", "Q1A", "2N3904", 26.0, 30.0)
    sch.place("my:NPN", "Q1B", "2N3904", 54.0, 30.0)
    sch.place("my:NPN", "Q2", "2N3904", 78.0, 30.0)
    # collector bus at y=35, above the figure's circled input
    # pair; common-emitter bus at y=24.7, below them, so neither
    # bus vanishes into a circle
    sch.wire((27.905, 33.81), (27.905, 35.0))
    sch.wire((55.905, 33.81), (55.905, 35.0))
    sch.wire((27.905, 35.0), (42.0, 35.0))        # input collectors common
    sch.wire((42.0, 35.0), (45.5, 35.0))          # -> Q3 base rise (split)
    sch.wire((45.5, 35.0), (55.905, 35.0))
    sch.wire((42.0, 35.0), (42.0, 41.46))         # input node -> R1
    sch.wire((79.905, 33.81), (79.905, 37.0))     # ref node -> Q4 base tap
    sch.wire((79.905, 37.0), (79.905, 41.46))
    for ex in (27.905, 55.905, 79.905):
        sch.wire((ex, 26.19), (ex, 24.7))         # emitters -> bus
    sch.wire((27.905, 24.7), (55.905, 24.7))      # common emitters
    sch.wire((55.905, 24.7), (70.0, 24.7))
    sch.wire((70.0, 24.7), (79.905, 24.7))
    # tail resistor to VEE (junction at x=70, clear of the R3 crossing)
    sch.place("my:R", "Rtail", "750", 70.0, 18.0)
    sch.place("my:VEE", "#PWR05", "VEE", 70.0, 10.0, ref_hide=True)
    sch.wire((70.0, 24.7), (70.0, 20.54))
    sch.wire((70.0, 15.46), (70.0, 12.54))
    # inputs and reference
    sch.place("my:IN", "J1", "A", 12.0, 30.0)
    sch.wire((15.81, 30.0), (22.19, 30.0))
    sch.place("my:IN", "J2", "B", 12.0, 20.0)
    sch.wire((15.81, 20.0), (47.0, 20.0))
    sch.wire((47.0, 20.0), (47.0, 30.0))
    sch.wire((47.0, 30.0), (50.19, 30.0))
    # VBB under Q2's circled symbol to its base lead, crossing
    # the emitter bus without a junction
    sch.place("my:IN", "J3", "VBB", 90.0, 20.0, angle=180)
    sch.wire((72.0, 30.0), (74.19, 30.0))
    sch.wire((72.0, 30.0), (72.0, 20.0))
    sch.wire((72.0, 20.0), (86.19, 20.0))
    # NOR follower Q3 (input side)
    sch.place("my:NPN", "Q3", "2N3904", 52.0, 44.0)
    sch.place("my:VCC", "#PWR03", "VCC", 53.905, 52.0, ref_hide=True)
    sch.wire((45.5, 35.0), (45.5, 44.0))          # rise clear of circle
    sch.wire((45.5, 44.0), (48.19, 44.0))         # -> Q3 base lead
    sch.wire((53.905, 49.46), (53.905, 47.81))    # VCC -> Q3 collector
    sch.wire((53.905, 40.19), (53.905, 36.0))     # Q3 emitter -> NOR out
    sch.place("my:IN", "J4", "NOR", 71.81, 36.0, angle=180)
    sch.wire((53.905, 36.0), (62.0, 36.0))        # output (split at R3)
    sch.wire((62.0, 36.0), (68.0, 36.0))          # -> NOR port pin tip
    sch.place("my:R", "R3", "50", 62.0, 28.0)
    sch.place("my:VTT", "#PWR06", "VTT", 62.0, 20.0, ref_hide=True)
    sch.wire((62.0, 36.0), (62.0, 30.54))
    sch.wire((62.0, 25.46), (62.0, 22.54))
    # OR follower Q4 (reference side)
    sch.place("my:NPN", "Q4", "2N3904", 92.0, 44.0)
    sch.place("my:VCC", "#PWR04", "VCC", 93.905, 52.0, ref_hide=True)
    sch.wire((79.905, 37.0), (86.0, 37.0))
    sch.wire((86.0, 37.0), (86.0, 44.0))          # rise clear of circle
    sch.wire((86.0, 44.0), (88.19, 44.0))         # -> Q4 base lead
    sch.wire((93.905, 49.46), (93.905, 47.81))    # VCC -> Q4 collector
    sch.wire((93.905, 40.19), (93.905, 36.0))     # Q4 emitter -> OR out
    sch.place("my:IN", "J5", "OR", 106.0, 36.0, angle=180)
    sch.wire((93.905, 36.0), (98.0, 36.0))        # output (split at R4)
    sch.wire((98.0, 36.0), (102.19, 36.0))        # -> OR port pin tip
    sch.place("my:R", "R4", "50", 98.0, 28.0)
    sch.place("my:VTT", "#PWR07", "VTT", 98.0, 20.0, ref_hide=True)
    sch.wire((98.0, 36.0), (98.0, 30.54))
    sch.wire((98.0, 25.46), (98.0, 22.54))
    return sch

def nmos_not():
    """Depletion-load NMOS inverter: BSS126 load with gate tied to
    source over an NTS4409N switch, 3.3 V. The 1.0 k resistor from the
    notes' diagrams is deliberately absent (it was shorted out).
    The rendered figure draws circled fuller symbols (solid channel
    for the depletion load, segmented for the switch); this KiCad
    source keeps the simplified uncircled symbols, per the book's
    no-circles-in-schematics rule. Same circuit, same routing."""
    sch = Schematic()
    for d in (kigen.vcc_def(), kigen.gnd_def(), kigen.nmos_def(),
              kigen.dmos_def(), kigen.in_port_def()):
        sch.add_lib(d)
    sch.place("my:VCC", "#PWR01", "3.3V", 51.905, 49.0, ref_hide=True)
    sch.place("my:DMOS", "Q1", "BSS126", 50.0, 40.0)
    sch.place("my:NMOS", "Q2", "NTS4409N", 50.0, 20.0)
    sch.place("my:GND", "#PWR02", "GND", 51.905, 10.0, ref_hide=True)
    sch.wire((51.905, 46.46), (51.905, 43.81))    # VDD -> Q1 drain
    sch.wire((51.905, 36.19), (51.905, 32.0))     # Q1 source -> output
    sch.wire((51.905, 23.81), (51.905, 32.0))     # Q2 drain -> output
    sch.wire((51.905, 16.19), (51.905, 12.54))    # Q2 source -> GND
    sch.wire((46.19, 40.0), (40.0, 40.0))
    sch.wire((40.0, 40.0), (40.0, 32.0))
    sch.wire((40.0, 32.0), (51.905, 32.0))        # gate-source tie
    sch.place("my:IN", "J1", "IN", 22.0, 20.0)
    sch.wire((25.81, 20.0), (46.19, 20.0))
    sch.place("my:IN", "J2", "Y", 62.0, 32.0)
    sch.wire((51.905, 32.0), (65.81, 32.0))
    return sch


def main():
    jobs = [(rtl_nor, "ch03-rtl-nor.kicad_sch"),
            (dtl_nand, "ch03-dtl-nand.kicad_sch"),
            (ttl_nand, "ch03-ttl-nand.kicad_sch"),
            (ecl_nor, "ch03-ecl-nor.kicad_sch"),
            (nmos_not, "ch03-nmos-not.kicad_sch")]
    rc = 0
    for fn, name in jobs:
        path = f"{OUT}/{name}"
        with open(path, "w") as f:
            f.write(fn().sexpr())
        errors, warnings = kigen.validate(path)
        print(f"{name}: errors={errors}")
        for w in warnings:
            print(f"  warning: {w}")
        if errors:
            rc = 1
        else:
            print(f"{name}: VALIDATION PASSED")
    return rc


if __name__ == "__main__":
    sys.exit(main())
