#!/usr/bin/env python3
"""Build Chapter 4 schematics: BSS138 I2C level shifter, SPI single-gate
shifters (AHCT up, LVC down).

Conventions follow build_ch01/build_ch02/build_ch03: sheet coordinates,
y up, NMOS gate left / drain top-right / source bottom-right, buffer
triangle input left / output right / OE bottom-left / VCC top / GND
bottom. Wires are split at T-junctions/taps; every pin must lie on a
wire net.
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


def bss138_i2c():
    """One channel of the BSS138 bidirectional I2C level shifter
    (Philips AN97055): gate to the low (3.3 V) supply, source to the
    low-side bus, drain to the high-side bus, 10 kOhm pull-ups on
    both sides. SCL is an identical second channel."""
    sch = Schematic()
    for d in (kigen.resistor_def(), kigen.vcc_def(), kigen.nmos_def(),
              kigen.in_port_def()):
        sch.add_lib(d)
    # Q1 in the middle; buses clear of the figure's circled Q1
    # symbol (low y=34.7, high y=45.3), source/drain stubbing to them
    sch.place("my:NMOS", "Q1", "BSS138", 50.0, 40.0)
    # gate -> 3.3 V (the one connection that must be right); the
    # vertical run is at x=44 so the R2 label clears it
    sch.place("my:VCC", "#PWR01", "+3V3", 44.0, 50.0, ref_hide=True)
    sch.wire((46.19, 40.0), (44.0, 40.0))
    sch.wire((44.0, 40.0), (44.0, 47.46))
    # low-side bus (3.3 V side): port -> pull-up tap -> Q1 source.
    # Port and pull-up are spread apart so the SDA_3V3 label clears
    # the R2 body/label (fine-tooth-comb pass).
    sch.place("my:IN", "J1", "SDA_3V3", 16.0, 34.7)
    sch.wire((19.81, 34.7), (32.0, 34.7))
    sch.wire((32.0, 34.7), (51.905, 34.7))
    sch.wire((51.905, 36.19), (51.905, 34.7))     # Q1 source -> low bus
    # low-side pull-up R2: bus up to 3.3 V (left end, clear of the high bus)
    sch.place("my:R", "R2", "10k", 32.0, 41.27)
    sch.place("my:VCC", "#PWR02", "+3V3", 32.0, 49.35, ref_hide=True)
    sch.wire((32.0, 38.73), (32.0, 34.7))
    sch.wire((32.0, 43.81), (32.0, 46.81))
    # high-side bus (5 V side): Q1 drain -> pull-up tap -> port.
    # The port is rotated 180 degrees so its pin tip faces the
    # circuit and the wire ends at the stub, not through the circle.
    sch.place("my:IN", "J2", "SDA_5V", 92.0, 45.3, angle=180)
    sch.wire((51.905, 43.81), (51.905, 45.3))     # Q1 drain -> high bus
    sch.wire((51.905, 45.3), (78.0, 45.3))
    sch.wire((78.0, 45.3), (88.19, 45.3))
    # high-side pull-up R1: bus up to 5 V (right end)
    sch.place("my:R", "R1", "10k", 78.0, 48.89)
    sch.place("my:VCC", "#PWR03", "+5V", 78.0, 56.97, ref_hide=True)
    sch.wire((78.0, 46.35), (78.0, 45.3))
    sch.wire((78.0, 51.43), (78.0, 54.43))
    return sch


def spi_shifters():
    """SPI single-gate shifters: U1 SN74AHCT1G125 up-shifts one 3.3 V
    line (MOSI shown; SCLK and CS use the same circuit) powered at
    5 V; U2 SN74LVC1G125 down-shifts MISO powered at 3.3 V. Both OE
    pins are active-LOW and tied to GND."""
    sch = Schematic()
    for d in (kigen.buffer_def(), kigen.vcc_def(), kigen.gnd_def(),
              kigen.in_port_def()):
        sch.add_lib(d)
    # --- up channel: MOSI 3.3 V -> 5 V, U1 powered at 5 V
    sch.place("my:BUFFER", "U1", "SN74AHCT1G125", 40.0, 44.0)
    sch.place("my:IN", "J1", "MOSI_3V3", 28.0, 44.0)
    sch.wire((31.81, 44.0), (36.19, 44.0))        # input -> U1.A
    sch.place("my:IN", "J2", "MOSI_5V", 52.0, 44.0)
    sch.wire((43.81, 44.0), (55.81, 44.0))        # U1.Y -> output
    sch.place("my:VCC", "#PWR01", "+5V", 40.0, 52.0, ref_hide=True)
    sch.wire((40.0, 47.81), (40.0, 49.46))        # U1.VCC -> +5 V
    sch.place("my:GND", "#PWR02", "GND", 40.0, 32.0, ref_hide=True)
    sch.wire((40.0, 40.19), (40.0, 37.0))         # U1.GND down (split)
    sch.wire((40.0, 37.0), (40.0, 34.54))         # -> GND
    sch.wire((38.73, 40.19), (38.73, 37.0))       # U1.OE down
    sch.wire((38.73, 37.0), (40.0, 37.0))         # OE -> GND net
    # --- down channel: MISO 5 V -> 3.3 V, U2 powered at 3.3 V
    sch.place("my:BUFFER", "U2", "SN74LVC1G125", 100.0, 44.0)
    sch.place("my:IN", "J3", "MISO_5V", 88.0, 44.0)
    sch.wire((91.81, 44.0), (96.19, 44.0))        # input -> U2.A
    sch.place("my:IN", "J4", "MISO_3V3", 112.0, 44.0)
    sch.wire((103.81, 44.0), (115.81, 44.0))      # U2.Y -> output
    sch.place("my:VCC", "#PWR03", "+3V3", 100.0, 52.0, ref_hide=True)
    sch.wire((100.0, 47.81), (100.0, 49.46))      # U2.VCC -> +3.3 V
    sch.place("my:GND", "#PWR04", "GND", 100.0, 32.0, ref_hide=True)
    sch.wire((100.0, 40.19), (100.0, 37.0))       # U2.GND down (split)
    sch.wire((100.0, 37.0), (100.0, 34.54))       # -> GND
    sch.wire((98.73, 40.19), (98.73, 37.0))       # U2.OE down
    sch.wire((98.73, 37.0), (100.0, 37.0))        # OE -> GND net
    return sch


def main():
    jobs = [(bss138_i2c, "ch04-bss138-i2c.kicad_sch"),
            (spi_shifters, "ch04-spi-shifters.kicad_sch")]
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
