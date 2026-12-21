#!/usr/bin/env python3
"""Build Chapter 18 (ADC/DAC) KiCad schematics.

Panels: MCP6002 buffer, photodiode transimpedance amp, 4-bit R-2R
ladder. Rendered figures in render_ch18_adc_dac.py describe the
same circuits. Op-amp power pins omitted in symbol (noted in text):
MCP6002 VDD pin 8 to +5 V, VSS pin 4 to GND, 100 nF across supply.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kigen
from build_ch03_cookbook import C, W, build_panel

OUT = str(Path(__file__).resolve().parents[2] / "schematics")
PANELS = []

# Buffer: IN -> + ; OUT fed back to -.
PANELS.append(dict(
    figure="opamp-configs", file="ch18-adc-buffer",
    title="Op-amp buffer (MCP6002, +5 V)",
    comps=[
        C("OPAMP", "U1", "MCP6002", 52, 40, ldx=0, ldy=-7.5),
        C("IN", "J1", "IN", 20, 37.46, ldx=0, ldy=3.4),
        C("OUT", "J2", "OUT", 82, 40, ldx=0, ldy=3.4),
    ],
    wires=(W((23.81, 37.46), (46.92, 37.46)) +
           W((58.35, 40), (78.19, 40)) +
           W((66, 40), (66, 52)) + W((66, 52), (40, 52)) +
           W((40, 52), (40, 42.54)) + W((40, 42.54), (46.92, 42.54))),
    texts=[(52, 58, "output tied to inverting input: gain = 1",
            "center")],
    xlim=(8, 94), ylim=(28, 64)))

# Transimpedance: photodiode anode GND, cathode to virtual earth;
# Rf 100k || Cf 100pF feedback. Diode symbol anode top: rotate 180
# so cathode faces up to the - node.
PANELS.append(dict(
    figure="tia-filters", file="ch18-adc-tia",
    title="Photodiode transimpedance amplifier",
    comps=[
        C("OPAMP", "U1", "MCP6002", 64, 40, ldx=0, ldy=-7.5),
        C("DIODE", "D1", "photodiode", 40, 32, angle=180, ldx=-8),
        C("GND", "#PWR01", "GND", 40, 22, ldx=2.6, ldy=-1.2),
        C("GND", "#PWR02", "GND", 52, 30, ldx=2.6, ldy=-1.2),
        C("R", "R1", "100 kΩ", 58, 54, angle=90, ldx=0, ldy=3.6),
        C("C", "C1", "100 pF", 58, 62, angle=90, ldx=0, ldy=3.6),
        C("OUT", "J1", "OUT", 92, 40, ldx=0, ldy=3.4),
    ],
    wires=(W((70.35, 40), (88.19, 40)) +
           W((78, 40), (78, 62)) + W((60.54, 62), (78, 62)) +
           W((55.46, 62), (40, 62)) + W((40, 62), (40, 42.54)) +
           W((78, 54), (78, 62)) + W((60.54, 54), (78, 54)) +
           W((55.46, 54), (40, 54)) + W((40, 54), (40, 42.54)) +
           W((40, 42.54), (58.92, 42.54)) +
           W((40, 42.54), (40, 34.54)) +
           W((40, 29.46), (40, 24.54)) +
           W((52, 37.46), (58.92, 37.46)) +
           W((52, 37.46), (52, 32.54))),
    texts=[(58, 68, "Vout = Iphoto x Rf; Cf keeps it stable",
            "center")],
    xlim=(24, 102), ylim=(14, 74)))

# 4-bit R-2R ladder, R = 10k, legs 20k, bits D0..D3, buffer out.
_comps = [C("OPAMP", "U1", "MCP6002", 104, 52, ldx=0, ldy=-7.5),
          C("OUT", "J5", "OUT", 128, 52, ldx=0, ldy=3.4),
          C("GND", "#PWR01", "GND", 16, 22, ldx=2.6, ldy=-1.2),
          C("R", "R9", "20 kΩ", 16, 32, ldx=-4)]
_wires = (W((110.35, 52), (124.19, 52)) +
          W((116, 52), (116, 64)) + W((116, 64), (92, 64)) +
          W((92, 64), (92, 54.54)) + W((92, 54.54), (98.92, 54.54)) +
          W((92, 49.46), (98.92, 49.46)) +
          W((16, 52), (16, 34.54)) + W((16, 29.46), (16, 24.54)))
_nodes = [32, 52, 72, 92]
for i, x in enumerate(_nodes):
    _comps.append(C("R", f"R{i+1}", "20 kΩ", x, 40, ldx=4))
    _comps.append(C("IN", f"J{i+1}", f"D{i}", x, 24, ldx=0, ldy=-4))
    _wires += (W((x, 52), (x, 42.54)) + W((x, 37.46), (x, 24)) +
               W((x, 24), (x + 3.81, 24)))
for i in range(3):
    _comps.append(C("R", f"R{i+5}", "10 kΩ",
                    (_nodes[i] + _nodes[i + 1]) / 2, 52,
                    angle=90, ldx=0, ldy=3.6))
    _wires += (W((_nodes[i], 52), ((_nodes[i] + _nodes[i + 1]) / 2 - 2.54, 52)) +
               W(((_nodes[i] + _nodes[i + 1]) / 2 + 2.54, 52),
                 (_nodes[i + 1], 52)))
_wires += W((16, 52), (32, 52))
PANELS.append(dict(
    figure="r2r-ladder", file="ch18-adc-r2r",
    title="4-bit R-2R ladder DAC with buffer",
    comps=_comps, wires=_wires,
    texts=[(64, 70, "R = 10 kΩ, legs 20 kΩ; OUT = 5 V x code/16",
            "center")],
    xlim=(4, 140), ylim=(12, 76)))


def main():
    only = sys.argv[1:]
    rc = 0
    for panel in PANELS:
        if only and not any(s in panel["file"] for s in only):
            continue
        path = f"{OUT}/{panel['file']}.kicad_sch"
        with open(path, "w") as f:
            f.write(build_panel(panel).sexpr())
        errors, warnings = kigen.validate(path)
        print(f"{panel['file']}: errors={errors} warnings={warnings}")
        if errors:
            rc = 1
    print("ALL VALIDATION PASSED" if rc == 0 else "VALIDATION FAILED")
    return rc


if __name__ == "__main__":
    sys.exit(main())
