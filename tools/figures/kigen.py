#!/usr/bin/env python3
"""
kigen.py -- programmatic KiCad schematic (.kicad_sch) generation + validation.

KiCad schematics are S-expression text files, so they can be generated without
KiCad installed. This module:
  1. Builds schematics from library symbol definitions, placements and wires.
  2. Validates the result with an *independent* S-expression parser
     (structural checks + pin/wire connectivity = a mini-ERC).

Target format: KiCad 8 schematic (version 20240108).
"""

import math
import sys
from pathlib import Path
import uuid

SCH_VERSION = 20240108
GENERATOR = "Erostratus"
GENERATOR_VERSION = "1.0"


# ---------------------------------------------------------------- helpers

def new_uuid():
    return str(uuid.uuid4())


def fmt(f):
    s = f"{f:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def font_effects(size=1.27, hide=False):
    h = " hide" if hide else ""
    return f"(effects (font (size {fmt(size)} {fmt(size)})){h})"


def prop(name, value, x, y, angle=0, hide=False):
    return (f'(property {q(name)} {q(value)} (at {fmt(x)} {fmt(y)} {angle}) '
            f'{font_effects(hide=hide)})')


def polyline(points, width=0.254):
    pts = " ".join(f"(xy {fmt(x)} {fmt(y)})" for x, y in points)
    return (f"(polyline (pts {pts}) (stroke (width {fmt(width)}) "
            f"(type default)) (fill (type none)))")


def polygon(points, width=0.254, fill="none"):
    pts = " ".join(f"(xy {fmt(x)} {fmt(y)})" for x, y in points)
    return (f"(polygon (pts {pts}) (stroke (width {fmt(width)}) "
            f"(type default)) (fill (type {fill})))")


class Pin:
    """A pin inside a library symbol definition."""

    def __init__(self, number, name, etype, x, y, angle, length=1.27):
        self.number = number
        self.name = name
        self.etype = etype          # passive, input, output, power_in, power_out, ...
        self.x, self.y, self.angle = x, y, angle
        self.length = length

    def sexpr(self):
        return (f"(pin {self.etype} line (at {fmt(self.x)} {fmt(self.y)} {self.angle}) "
                f"(length {fmt(self.length)}) "
                f"(name {q(self.name)} {font_effects()}) "
                f"(number {q(self.number)} {font_effects()}))")


class LibSymbol:
    """A symbol definition cached in the schematic's lib_symbols section."""

    def __init__(self, name, ref_prefix, description, graphics, pins,
                 in_bom=True, on_board=True):
        self.name = name
        self.ref_prefix = ref_prefix
        self.description = description
        self.graphics = graphics      # list of S-expr strings (body)
        self.pins = pins              # list of Pin
        self.in_bom = in_bom
        self.on_board = on_board

    def sexpr(self):
        bom = "yes" if self.in_bom else "no"
        board = "yes" if self.on_board else "no"
        lines = [
            f'(symbol {q(self.name)} (pin_numbers hide) (pin_names (offset 1.016) hide) '
            f'(in_bom {bom}) (on_board {board})',
            f'  {prop("Reference", self.ref_prefix, 2.032, 0, 90)}',
            f'  {prop("Value", self.name.split(":")[-1], -2.032, 0, 90)}',
            f'  {prop("Footprint", "", 0, 0, hide=True)}',
            f'  {prop("Datasheet", "", 0, 0, hide=True)}',
            f'  {prop("Description", self.description, 0, 0, hide=True)}',
            f'  (symbol {q(self.name + "_0_1")}',
        ]
        lines += [f'    {g}' for g in self.graphics]
        lines.append('  )')
        lines.append(f'  (symbol {q(self.name + "_1_1")}')
        lines += [f'    {p.sexpr()}' for p in self.pins]
        lines.append('  )')
        lines.append(')')
        return "\n".join(lines)


# ------------------------------------------------------- symbol library

def resistor_def():
    zigzag = [(0, 1.27), (0.635, 0.635), (-0.635, 0.0),
              (0.635, -0.635), (0, -1.27)]
    return LibSymbol(
        "my:R", "R", "Resistor",
        [polyline(zigzag)],
        [Pin("1", "1", "passive", 0, 2.54, 270),
         Pin("2", "2", "passive", 0, -2.54, 90)],
    )


def led_def():
    graphics = [
        polygon([(-1.27, 1.27), (1.27, 1.27), (0, -1.27)]),          # triangle
        polyline([(-1.27, -1.27), (1.27, -1.27)]),                    # cathode bar
        polyline([(1.9, 1.9), (2.9, 2.9)]),                          # light rays
        polyline([(2.7, 1.4), (3.7, 2.4)]),
    ]
    return LibSymbol(
        "my:LED", "D", "Light emitting diode",
        graphics,
        [Pin("1", "A", "passive", 0, 3.81, 270),   # anode on top
         Pin("2", "K", "passive", 0, -3.81, 90)],  # cathode at bottom
    )


def npn_def():
    graphics = [
        polyline([(0, -2.54), (0, 2.54)]),                    # base bar
        polyline([(-3.81, 0), (0, 0)]),                       # base lead
        polyline([(0, 1.905), (1.905, 3.81)]),                # collector
        polyline([(0, -1.905), (1.905, -3.81)]),              # emitter
        polygon([(1.905, -3.81), (0.547, -3.046), (1.141, -2.452)],
                fill="outline"),  # emitter arrow: slim, on the lead axis, tip at pin
    ]
    return LibSymbol(
        "my:NPN", "Q", "NPN bipolar transistor",
        graphics,
        [Pin("1", "B", "input", -3.81, 0, 180),
         Pin("2", "C", "passive", 1.905, 3.81, 270),
         Pin("3", "E", "passive", 1.905, -3.81, 90)],
    )


def nmos_def():
    graphics = [
        polyline([(-0.635, -2.54), (-0.635, 2.54)]),          # gate plate
        polyline([(-3.81, 0), (-0.635, 0)]),                  # gate lead
        polyline([(0.635, -2.54), (0.635, 2.54)]),            # channel bar
        polyline([(0.635, 1.905), (1.905, 3.81)]),            # drain
        polyline([(0.635, -1.905), (1.905, -3.81)]),          # source
        polygon([(0.85, -2.22), (1.961, -3.164), (1.294, -3.609)],
                fill="outline"),  # source arrow toward channel, on lead axis
    ]
    return LibSymbol(
        "my:NMOS", "Q", "N-channel MOSFET",
        graphics,
        [Pin("1", "G", "input", -3.81, 0, 180),
         Pin("2", "D", "passive", 1.905, 3.81, 270),
         Pin("3", "S", "passive", 1.905, -3.81, 90)],
    )


def pmos_def():
    graphics = [
        polyline([(-0.635, -2.54), (-0.635, 2.54)]),          # gate plate
        polyline([(-3.81, 0), (-0.635, 0)]),                  # gate lead
        polyline([(0.635, -2.54), (0.635, 2.54)]),            # channel bar
        polyline([(0.635, 1.905), (1.905, 3.81)]),            # source (top)
        polyline([(0.635, -1.905), (1.905, -3.81)]),          # drain (bottom)
        polygon([(1.25, 2.82), (0.617, 2.272), (0.983, 2.028)],
                fill="outline"),  # body arrow OUT, away from channel
        # (body-arrow convention: NMOS in, PMOS out — see Chapter 1)
    ]
    return LibSymbol(
        "my:PMOS", "Q", "P-channel MOSFET",
        graphics,
        [Pin("1", "G", "input", -3.81, 0, 180),
         Pin("2", "S", "passive", 1.905, 3.81, 270),
         Pin("3", "D", "passive", 1.905, -3.81, 90)],
    )


def diode_def():
    graphics = [
        polygon([(-1.27, 1.27), (1.27, 1.27), (0, -1.27)]),          # triangle
        polyline([(-1.27, -1.27), (1.27, -1.27)]),                    # cathode bar
    ]
    return LibSymbol(
        "my:DIODE", "D", "Diode",
        graphics,
        [Pin("1", "A", "passive", 0, 2.54, 270),   # anode on top
         Pin("2", "K", "passive", 0, -2.54, 90)],  # cathode at bottom
    )


def pnp_def():
    # Mirror of npn_def: emitter on top (arrow pointing toward the base),
    # collector at the bottom. Pin numbers: 1=B, 2=E (top), 3=C (bottom),
    # matching pmos_def's source-on-top convention.
    graphics = [
        polyline([(0, -2.54), (0, 2.54)]),                    # base bar
        polyline([(-3.81, 0), (0, 0)]),                       # base lead
        polyline([(0, 1.905), (1.905, 3.81)]),                # emitter
        polyline([(0, -1.905), (1.905, -3.81)]),              # collector
        polygon([(0.5, 2.405), (1.264, 3.763), (1.858, 3.169)],
                fill="outline"),  # emitter arrow toward base, on lead axis
    ]
    return LibSymbol(
        "my:PNP", "Q", "PNP bipolar transistor",
        graphics,
        [Pin("1", "B", "input", -3.81, 0, 180),
         Pin("2", "E", "passive", 1.905, 3.81, 270),
         Pin("3", "C", "passive", 1.905, -3.81, 90)],
    )


def zener_def():
    # Diode triangle with the bent-end cathode bar that marks a Zener.
    # Anode on top, cathode at bottom (rotate 180 for cathode-up use,
    # e.g. a shunt reference with cathode toward the bias resistor).
    graphics = [
        polygon([(-1.27, 1.27), (1.27, 1.27), (0, -1.27)]),          # triangle
        polyline([(-1.27, -0.635), (-1.27, -1.27), (1.27, -1.27),
                  (1.27, -1.905)]),                                  # bent cathode bar
    ]
    return LibSymbol(
        "my:ZENER", "D", "Zener diode",
        graphics,
        [Pin("1", "A", "passive", 0, 2.54, 270),
         Pin("2", "K", "passive", 0, -2.54, 90)],
    )


def capacitor_def():
    graphics = [
        polyline([(-1.905, 0.635), (1.905, 0.635)]),          # top plate
        polyline([(-1.905, -0.635), (1.905, -0.635)]),        # bottom plate
    ]
    return LibSymbol(
        "my:C", "C", "Capacitor",
        graphics,
        [Pin("1", "1", "passive", 0, 2.54, 270),
         Pin("2", "2", "passive", 0, -2.54, 90)],
    )


def load_def():
    # Two-terminal load box (relay coil, motor, generic load): pins
    # top and bottom centre, body 10.16 wide x 7.62 tall.
    graphics = [
        polygon([(-5.08, 3.81), (5.08, 3.81), (5.08, -3.81),
                 (-5.08, -3.81)]),
    ]
    return LibSymbol(
        "my:LOAD", "L", "Two-terminal load (relay coil / motor)",
        graphics,
        [Pin("1", "1", "passive", 0, 5.08, 270),
         Pin("2", "2", "passive", 0, -5.08, 90)],
    )


def out_port_def():
    import math as _m
    circle = [(_m.cos(a) * 1.27, _m.sin(a) * 1.27)
              for a in [i * _m.pi / 6 for i in range(13)]]
    return LibSymbol(
        "my:OUT", "J", "Output connector / signal port",
        [polyline(circle)],
        [Pin("1", "OUT", "input", -3.81, 0, 180, length=2.54)],
    )


def buffer_def():
    # Non-inverting 3-state buffer (the '125 function): triangle with
    # input on the left, output on the right, OE (active LOW) and power
    # pins. Pin tips: A (-3.81, 0), Y (3.81, 0), OE (-1.27, -3.81),
    # VCC (0, 3.81), GND (0, -3.81). The OE pin meets the slanted bottom
    # edge at y=-1.905; the VCC/GND pins meet the top/bottom edges at
    # y=+1.27/-1.27.
    graphics = [
        polygon([(-2.54, 2.54), (-2.54, -2.54), (2.54, 0)]),  # triangle
    ]
    return LibSymbol(
        "my:BUFFER", "U", "Non-inverting 3-state buffer",
        graphics,
        [Pin("1", "A", "input", -3.81, 0, 0),
         Pin("2", "Y", "output", 3.81, 0, 180),
         Pin("3", "OE", "input", -1.27, -3.81, 90, length=1.905),
         Pin("4", "VCC", "power_in", 0, 3.81, 270, length=2.54),
         Pin("5", "GND", "power_in", 0, -3.81, 90, length=2.54)],
    )


def ic_box_def(name, ref_prefix, description, left, right, top=(),
               bottom=(), width=25.4, pitch=5.08):
    """Generic IC box symbol: a rectangle with labelled pins.

    left/right/top/bottom are lists of (number, label, etype) in
    top-to-bottom (left/right) or left-to-right (top/bottom) order;
    pins are centred on the box at `pitch` spacing and the box is
    sized to fit the longest side plus half a pitch of margin.
    The returned LibSymbol carries .half_w/.half_h and .pin_xy
    {pin number: (x, y)} relative to the symbol origin (box centre),
    so the build script can wire to the exact pin tips.
    Pin angles follow buffer_def: left 0, right 180, top 270,
    bottom 90; pin length 2.54.
    """
    n_side = max(len(left), len(right), 1)
    n_tb = max(len(top), len(bottom), 1)
    half_h = max(n_side * pitch / 2, 2.54)
    half_w = max(n_tb * pitch / 2, width / 2)
    graphics = [polygon([(-half_w, half_h), (half_w, half_h),
                         (half_w, -half_h), (-half_w, -half_h)])]
    pins = []
    pin_xy = {}

    def side_pin(number, label, etype, x, y, angle):
        # length 2.54: the tip sits 2.54 outside the box edge, so the
        # stub meets the edge exactly (cf. buffer_def's 1.27 stubs
        # against its 1.27 offset)
        pins.append(Pin(number, label, etype, x, y, angle, length=2.54))
        pin_xy[number] = (x, y)

    for i, (num, lab, et) in enumerate(left):
        y = (len(left) - 1) * pitch / 2 - i * pitch
        side_pin(num, lab, et, -half_w - 2.54, y, 0)
    for i, (num, lab, et) in enumerate(right):
        y = (len(right) - 1) * pitch / 2 - i * pitch
        side_pin(num, lab, et, half_w + 2.54, y, 180)
    for j, (num, lab, et) in enumerate(top):
        x = -((len(top) - 1) * pitch / 2) + j * pitch
        side_pin(num, lab, et, x, half_h + 2.54, 270)
    for j, (num, lab, et) in enumerate(bottom):
        x = -((len(bottom) - 1) * pitch / 2) + j * pitch
        side_pin(num, lab, et, x, -half_h - 2.54, 90)
    lib = LibSymbol(name, ref_prefix, description, graphics, pins)
    lib.half_w, lib.half_h, lib.pin_xy = half_w, half_h, pin_xy
    return lib


def dmos_def():
    # Depletion-mode N-channel MOSFET. Same geometry as the enhancement
    # NMOS symbol (solid channel bar): this book's KiCad symbols do not
    # distinguish depletion from enhancement by the bar — the part
    # number and, for the load, the gate-source tie identify it.
    graphics = [
        polyline([(-0.635, -2.54), (-0.635, 2.54)]),          # gate plate
        polyline([(-3.81, 0), (-0.635, 0)]),                  # gate lead
        polyline([(0.635, -2.54), (0.635, 2.54)]),            # channel bar
        polyline([(0.635, 1.905), (1.905, 3.81)]),            # drain
        polyline([(0.635, -1.905), (1.905, -3.81)]),          # source
        polygon([(0.85, -2.22), (1.961, -3.164), (1.294, -3.609)],
                fill="outline"),  # source arrow toward channel, on lead axis
    ]
    return LibSymbol(
        "my:DMOS", "Q", "Depletion-mode N-channel MOSFET",
        graphics,
        [Pin("1", "G", "input", -3.81, 0, 180),
         Pin("2", "D", "passive", 1.905, 3.81, 270),
         Pin("3", "S", "passive", 1.905, -3.81, 90)],
    )


def vee_def():
    graphics = [
        polyline([(0, 2.0), (0, -0.5)]),
        polyline([(-0.8, 0.3), (0, -0.5), (0.8, 0.3)]),
    ]
    return LibSymbol(
        "my:VEE", "#PWR", "Power symbol VEE",
        graphics,
        [Pin("1", "VEE", "power_out", 0, 2.54, 270)],
        in_bom=False, on_board=False,
    )


def vtt_def():
    graphics = [
        polyline([(0, 2.0), (0, -0.5)]),
        polyline([(-0.8, 0.3), (0, -0.5), (0.8, 0.3)]),
    ]
    return LibSymbol(
        "my:VTT", "#PWR", "Power symbol VTT",
        graphics,
        [Pin("1", "VTT", "power_out", 0, 2.54, 270)],
        in_bom=False, on_board=False,
    )


def in_port_def():
    import math as _m
    circle = [(_m.cos(a) * 1.27, _m.sin(a) * 1.27)
              for a in [i * _m.pi / 6 for i in range(13)]]
    return LibSymbol(
        "my:IN", "J", "Input connector / signal port",
        [polyline(circle)],
        [Pin("1", "IN", "output", 3.81, 0, 0, length=2.54)],
    )


def vcc_def():
    graphics = [
        polyline([(0, -2.0), (0, 0.5)]),
        polyline([(-0.8, -0.3), (0, 0.5), (0.8, -0.3)]),
    ]
    return LibSymbol(
        "my:VCC", "#PWR", "Power symbol VCC",
        graphics,
        [Pin("1", "VCC", "power_out", 0, -2.54, 90)],
        in_bom=False, on_board=False,
    )


def gnd_def():
    graphics = [
        polyline([(0, 0.0), (0, 1.27)]),
        polyline([(-1.905, 0), (1.905, 0)]),
        polyline([(-1.27, -0.635), (1.27, -0.635)]),
        polyline([(-0.635, -1.27), (0.635, -1.27)]),
    ]
    return LibSymbol(
        "my:GND", "#PWR", "Power symbol GND",
        graphics,
        [Pin("1", "GND", "power_in", 0, 2.54, 270)],
        in_bom=False, on_board=False,
    )


def opamp_def():
    # Triangle pointing right: inverting input top-left, non-inverting
    # bottom-left, output right. Pin tips: - (-5.08, 2.54),
    # + (-5.08, -2.54), OUT (6.35, 0). Power pins omitted (drawn
    # separately or noted in text, as in many textbook figures).
    graphics = [
        polygon([(-3.81, 3.81), (-3.81, -3.81), (3.81, 0)]),
        polyline([(-3.3, 2.54), (-2.3, 2.54)]),               # minus sign
        polyline([(-3.3, -2.54), (-2.3, -2.54)]),             # plus sign
        polyline([(-2.8, -3.04), (-2.8, -2.04)]),
    ]
    return LibSymbol(
        "my:OPAMP", "U", "Operational amplifier",
        graphics,
        [Pin("2", "-", "input", -5.08, 2.54, 0),
         Pin("3", "+", "input", -5.08, -2.54, 0),
         Pin("6", "OUT", "output", 6.35, 0, 180, length=2.54)],
    )


def inductor_def():
    # Vertical inductor: four semicircular bumps to the right.
    import math as _m
    pts = [(0, 2.54)]
    for i in range(4):
        cy = 1.905 - i * 1.27
        for j in range(1, 7):
            a = _m.pi / 2 - j * _m.pi / 6
            pts.append((0.635 * _m.cos(a), cy + 0.635 * _m.sin(a)))
    pts.append((0, -2.54))
    return LibSymbol(
        "my:L", "L", "Inductor",
        [polyline(pts)],
        [Pin("1", "1", "passive", 0, 2.54, 270),
         Pin("2", "2", "passive", 0, -2.54, 90)],
    )


def transformer_def():
    # Two vertical coils facing a pair of core lines. Primary pins on
    # the left, secondary on the right, tips at (+/-5.08, +/-3.81);
    # phase dots beside the top pins. Coil spines at x = +/-2.54 with
    # four bumps bulging toward the core lines at x = +/-0.635.
    import math as _m
    graphics = [
        polyline([(-0.635, 3.81), (-0.635, -3.81)]),   # core
        polyline([(0.635, 3.81), (0.635, -3.81)]),
        polyline([(-5.08, 3.81), (-2.54, 3.81)]),      # leads
        polyline([(-5.08, -3.81), (-2.54, -3.81)]),
        polyline([(2.54, 3.81), (5.08, 3.81)]),
        polyline([(2.54, -3.81), (5.08, -3.81)]),
    ]
    for side in (-1, 1):
        pts = [(side * 2.54, 3.81)]
        for i in range(4):
            cy = 2.8575 - i * 1.905
            for j in range(1, 7):
                a = j * _m.pi / 6
                pts.append((side * (2.54 - 0.635 * _m.sin(a)),
                            cy + 0.9525 * _m.cos(a)))
        pts.append((side * 2.54, -3.81))
        graphics.append(polyline(pts))
    for dx in (-3.81, 3.81):                            # phase dots
        dot = [(dx + 0.32 * _m.cos(a), 2.54 + 0.32 * _m.sin(a))
               for a in [i * _m.pi / 6 for i in range(12)]]
        graphics.append(polygon(dot, fill="outline"))
    return LibSymbol(
        "my:XFMR", "T", "Transformer (two windings, phase dots)",
        graphics,
        [Pin("1", "P1", "passive", -5.08, 3.81, 0),
         Pin("2", "P2", "passive", -5.08, -3.81, 0),
         Pin("3", "S1", "passive", 5.08, 3.81, 180),
         Pin("4", "S2", "passive", 5.08, -3.81, 180)],
    )


def crystal_def():
    # Vertical crystal: two plates with a bar between (the quartz slab).
    graphics = [
        polyline([(-1.905, 0.635), (1.905, 0.635)]),
        polyline([(-1.27, 0.0), (1.27, 0.0)]),
        polyline([(-1.905, -0.635), (1.905, -0.635)]),
    ]
    return LibSymbol(
        "my:XTAL", "Y", "Crystal",
        graphics,
        [Pin("1", "1", "passive", 0, 2.54, 270),
         Pin("2", "2", "passive", 0, -2.54, 90)],
    )


def inverter_def():
    # Logic inverter: triangle + output bubble. Pin tips:
    # IN (-5.08, 0), OUT (6.35, 0).
    import math as _m
    circle = [(4.445 + 0.635 * _m.cos(a), 0.635 * _m.sin(a))
              for a in [i * _m.pi / 6 for i in range(13)]]
    graphics = [
        polygon([(-3.81, 2.54), (-3.81, -2.54), (3.81, 0)]),
        polyline(circle),
    ]
    return LibSymbol(
        "my:INV", "U", "Logic inverter",
        graphics,
        [Pin("1", "IN", "input", -5.08, 0, 0),
         Pin("2", "OUT", "output", 6.35, 0, 180, length=1.27)],
    )


# ------------------------------------------------------------- schematic

class Placed:
    def __init__(self, lib_id, ref, value, x, y, angle=0, footprint="",
               ref_hide=False, label_dx=2.54, label_dy=0.0):
        self.lib_id = lib_id
        self.ref = ref
        self.value = value
        self.x, self.y, self.angle = x, y, angle
        self.footprint = footprint
        self.ref_hide = ref_hide
        self.label_dx, self.label_dy = label_dx, label_dy
        self.uuid = new_uuid()
        self.pin_uuids = {}

    def sexpr(self, lib):
        lines = [
            f'(symbol (lib_id {q(self.lib_id)}) '
            f'(at {fmt(self.x)} {fmt(self.y)} {self.angle}) (unit 1)',
            f'  (exclude_from_sim no) (in_bom yes) (on_board yes) '
            f'(dnp no) (fields_autoplaced yes)',
            f'  (uuid {q(self.uuid)})',
            f'  {prop("Reference", self.ref, self.x + self.label_dx,
                      self.y + self.label_dy, hide=self.ref_hide)}',
            f'  {prop("Value", self.value, self.x + self.label_dx,
                      self.y + self.label_dy - 2.0)}',
            f'  {prop("Footprint", self.footprint, self.x, self.y, hide=True)}',
            f'  {prop("Datasheet", "", self.x, self.y, hide=True)}',
        ]
        for pin in lib.pins:
            pu = new_uuid()
            self.pin_uuids[pin.number] = pu
            lines.append(f'  (pin {q(pin.number)} (uuid {q(pu)}))')
        lines.append(')')
        return "\n".join(lines)


class Schematic:
    def __init__(self):
        self.libs = {}
        self.placed = []
        self.wires = []
        self.junctions = []

    def add_lib(self, lib):
        self.libs[lib.name] = lib

    def place(self, lib_id, ref, value, x, y, angle=0, footprint="",
              ref_hide=False, label_dx=2.54, label_dy=0.0):
        p = Placed(lib_id, ref, value, x, y, angle, footprint, ref_hide,
                   label_dx, label_dy)
        self.placed.append(p)
        return p

    def wire(self, p1, p2):
        self.wires.append((p1, p2, new_uuid()))

    def junction(self, x, y):
        self.junctions.append((x, y, new_uuid()))

    def sexpr(self):
        out = [
            f'(kicad_sch (version {SCH_VERSION}) '
            f'(generator {q(GENERATOR)}) (generator_version {q(GENERATOR_VERSION)})',
            f'  (uuid {q(new_uuid())})',
            '  (paper "A4")',
            '  (lib_symbols',
        ]
        for lib in self.libs.values():
            out.append(lib.sexpr())
        out.append('  )')
        for p in self.placed:
            out.append(p.sexpr(self.libs[p.lib_id]))
        for jx, jy, ju in self.junctions:
            out.append(
                f'  (junction (at {fmt(jx)} {fmt(jy)}) (diameter 0) '
                f'(color 0 0 0 0) (uuid {q(ju)}))')
        for (x1, y1), (x2, y2), u in self.wires:
            out.append(
                f'  (wire (pts (xy {fmt(x1)} {fmt(y1)}) (xy {fmt(x2)} {fmt(y2)})) '
                f'(stroke (width 0) (type default)) (uuid {q(u)}))')
        out.append(')')
        return "\n".join(out) + "\n"


# ------------------------------------------------------------- validator

class ValidationError(Exception):
    pass


def _sym(x):
    # sexpdata Symbol -> str
    return str(x)


def validate(path):
    """Independent structural + connectivity validation. Returns (errors, warnings)."""
    import sexpdata
    errors, warnings = [], []

    with open(path) as f:
        try:
            data = sexpdata.load(f)
        except Exception as e:
            return [f"parse failure: {e}"], []

    if not isinstance(data, list) or not data or _sym(data[0]) != "kicad_sch":
        return ["top-level element is not kicad_sch"], []

    def children(tag):
        return [c for c in data[1:]
                if isinstance(c, list) and c and _sym(c[0]) == tag]

    for need in ("version", "generator", "uuid", "paper", "lib_symbols"):
        if not children(need):
            errors.append(f"missing required section: ({need} ...)")

    uuids = []

    def check_uuid(u, where):
        try:
            uuid.UUID(u)
        except ValueError:
            errors.append(f"malformed uuid {u!r} at {where}")
            return
        if u in uuids:
            errors.append(f"duplicate uuid {u} at {where}")
        uuids.append(u)

    # ---- library pin tables
    libsec = children("lib_symbols")[0]
    libpins = {}   # lib name -> {pin number: (x, y, name, etype)}
    for sym in libsec[1:]:
        if not (isinstance(sym, list) and sym and _sym(sym[0]) == "symbol"):
            continue
        lname = sym[1]
        pins = {}
        for sub in sym[2:]:
            if (isinstance(sub, list) and sub and _sym(sub[0]) == "symbol"
                    and isinstance(sub[1], str) and sub[1].endswith("_1_1")):
                for pin in sub[2:]:
                    if isinstance(pin, list) and pin and _sym(pin[0]) == "pin":
                        etype = _sym(pin[1])
                        at = pin[3]          # (at x y angle)
                        px, py, pa = at[1], at[2], at[3]
                        pname = pin[5][1]
                        pnum = pin[6][1]
                        pins[pnum] = (float(px), float(py), pname, etype)
        libpins[lname] = pins

    # ---- placed instances: transform pins into sheet coordinates
    pin_points = {}   # (rx, ry) -> list of "REF.num(etype)"
    for inst in children("symbol"):
        kv = {(_sym(c[0]) if isinstance(c, list) and c else None): c
              for c in inst[1:] if isinstance(c, list) and c}
        lib_id = kv["lib_id"][1]
        at = kv["at"]
        ix, iy = float(at[1]), float(at[2])
        ang = float(at[3]) if len(at) > 3 else 0.0
        ref = next(c[2] for c in inst[1:]
                   if isinstance(c, list) and c and _sym(c[0]) == "property"
                   and c[1] == "Reference")
        is_pwr = isinstance(ref, str) and ref.startswith("#PWR")
        check_uuid(kv["uuid"][1], f"instance {ref}")
        if lib_id not in libpins:
            errors.append(f"instance {ref}: unknown lib_id {lib_id!r}")
            continue
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)
        for c in inst[1:]:
            if isinstance(c, list) and c and _sym(c[0]) == "pin":
                pnum = c[1]
                check_uuid(c[2][1], f"instance {ref} pin {pnum}")
                if pnum not in libpins[lib_id]:
                    errors.append(f"instance {ref}: pin {pnum} not in {lib_id}")
                    continue
                px, py, pname, etype = libpins[lib_id][pnum]
                rx = round(ix + px * ca - py * sa, 3)
                ry = round(iy + px * sa + py * ca, 3)
                pin_points.setdefault((rx, ry), []).append(
                    (ref, pnum, etype, is_pwr))

    # ---- wires -> nets via union-find over endpoints
    parent = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    wire_pts = []
    for w in children("wire"):
        pts = w[1]   # (pts ...)
        p1 = (round(float(pts[1][1]), 3), round(float(pts[1][2]), 3))
        p2 = (round(float(pts[2][1]), 3), round(float(pts[2][2]), 3))
        check_uuid(w[3][1], f"wire {p1}->{p2}")
        for p in (p1, p2):
            parent.setdefault(p, p)
        union(p1, p2)
        wire_pts += [p1, p2]

    nets = {}
    for p in parent:
        nets.setdefault(find(p), []).append(p)

    # ---- mini-ERC (mirrors KiCad's documented rules:
    # https://docs.kicad.org/8.0/en/eeschema/eeschema.html -- "Power input
    # pins that are not connected to a power output pin generate an ERC
    # violation." Power symbols (#PWR refs) establish/drive their net, so
    # their own pins are exempt and count as a power source for the net.)
    def desc(pin):
        r, n, e, _ = pin
        return f"{r}.{n}({e})"

    for (rx, ry), pins in sorted(pin_points.items()):
        if (rx, ry) not in parent:
            errors.append(
                f"unconnected pin(s) at ({rx}, {ry}): "
                f"{', '.join(desc(p) for p in pins)}")
    for root, pts in nets.items():
        pins_here = [pin for pt in pts for pin in pin_points.get(pt, [])]
        if not pins_here:
            warnings.append(f"wire net {pts[0]} touches no pins (dangling?)")
            continue
        driven = any(e in ("power_out", "output") or pwr
                     for (_, _, e, pwr) in pins_here)
        for (r, n, e, pwr) in pins_here:
            if e == "power_in" and not pwr and not driven:
                errors.append(
                    f"net at {pts[0]}: power_in pin {r}.{n} has no power "
                    f"source on the net")
        if len(pins_here) == 1:
            warnings.append(f"net at {pts[0]} connects a single pin: "
                            f"{desc(pins_here[0])}")
        etypes = [e for (_, _, e, _) in pins_here]
        if (not driven and len(pins_here) > 1
                and not any(e == "power_in" for e in etypes)):
            warnings.append(
                f"net at {pts[0]} has no driving pin (passive-only): "
                f"{', '.join(desc(p) for p in pins_here)}")

    return errors, warnings


def build_demo():
    """VCC -> R1 (330) -> D1 (LED) -> GND. Classic first circuit."""
    sch = Schematic()
    sch.add_lib(resistor_def())
    sch.add_lib(led_def())
    sch.add_lib(vcc_def())
    sch.add_lib(gnd_def())
    sch.place("my:VCC", "#PWR01", "VCC", 25.4, 20.0, ref_hide=True)
    sch.place("my:R", "R1", "330", 25.4, 12.0,
              footprint="Resistor_SMD:R_0805_2012Metric")
    sch.place("my:LED", "D1", "LED", 25.4, 4.0)
    sch.place("my:GND", "#PWR02", "GND", 25.4, -2.0, ref_hide=True)
    sch.wire((25.4, 17.46), (25.4, 14.54))   # VCC -> R1.1
    sch.wire((25.4, 9.46), (25.4, 7.81))     # R1.2 -> D1.A
    sch.wire((25.4, 0.19), (25.4, 0.54))     # D1.K -> GND
    return sch


def main():
    sch = build_demo()
    out = str(Path(__file__).resolve().parent / "demo_led.kicad_sch")
    with open(out, "w") as f:
        f.write(sch.sexpr())
    print(f"wrote {out}")
    errors, warnings = validate(out)
    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        print("VALIDATION FAILED")
        return 1
    print("VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())