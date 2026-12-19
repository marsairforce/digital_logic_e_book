# Chapter 3 — Transistor circuits cookbook

Status: skeleton — approved for drafting 2026-12-19; recipes not yet
written.

## Purpose

Chapter 1 used a transistor as a switch and Chapter 2 turned switches
into gates. This chapter answers the practical question left behind:
what else are all these transistors *for*?

It is a cookbook, not a ladder. Each recipe stands alone, begins with
its schematic, and can be found by thumbing through the chapter:
ingredients, method, worked values, substitutions, ways to burn it,
and a bench test. Read the recipes in order the first time if you
like; after that, raid it.

## Prerequisites

- Chapter 1: BJT and MOSFET switching, base resistors, gate drive,
  saturation, heat
- Chapter 2: logic levels and what a gate output can drive

## You will need

To be settled recipe by recipe. The standing cast is expected to
include small NPN and PNP transistors, enhancement-mode N-channel
and P-channel MOSFETs, at least one depletion-mode device, LEDs, a
buzzer, a small relay or motor, and the usual resistors, capacitors
and protection diodes. Every part named here must earn its place in
a recipe; surface-mount-only devices will be called out honestly,
with breakout-board options where they matter.

## Recipes to write

### Low-side drivers

- NPN and N-channel MOSFET versions beyond Chapter 1's single LED:
  several LEDs, a buzzer, a lamp, a small load switched to ground.
- Sizing for load current, saturation, heat and logic-output drive.

### High-side drivers

- PNP and P-channel MOSFET versions for loads that must sit on
  ground, including common-anode displays.
- The level-shifting problem when the control signal cannot reach
  the load supply, and the two-transistor cure.

### Inductive loads: relays, solenoids and motors

- Relay and solenoid drivers; coil current, contact ratings and
  separate supplies.
- Flyback diodes: what they do, how to choose one, and what happens
  without one.
- Small DC motors, stall current, PWM speed control and why a
  transistor's avalanche rating is not a design plan.

### Followers and current boosters

- Emitter and source followers: voltage follows, current grows.
- Darlington and Sziklai pairs, their voltage drops and their
  slower, softer switching.

### Constant-current sources and sinks

- BJT current sink and source; setting current with a resistor.
- Depletion-mode MOSFET current source: the device that is on
  until told otherwise, and why that is useful.
- LED strings, battery discharge tests and other honest uses.

### Protection and power switching

- Reverse-polarity protection with a P-channel MOSFET as an
  "ideal diode", including body-diode orientation.
- Load switches, soft start, gate protection and clamping.
- What a fuse, a TVS diode and a crowbar each protect against —
  and what they do not.

### Interfacing leftovers

- Open-collector and open-drain outputs, wired-OR, pull-ups.
- Driving a load from a weaker logic family without lying about
  the levels.

## Cross-references

- The discrete Schmitt trigger stays in Chapter 2.
- Amplification moves to Chapter 4; oscillators move to Chapter 5.
- The depletion-load NMOS inverter stays with logic-family history
  in Chapter 6.
- The bidirectional MOSFET level shifter stays in Chapter 7.

## Figures to draw

One clean schematic per recipe, in a consistent recipe-card layout,
plus breadboard photographs where a build is photogenic. The reader
should be able to choose a recipe from the pictures alone.

## References

To be added as recipes are drafted, manufacturer datasheet first.
