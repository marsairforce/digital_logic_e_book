# Chapter 20 — PCB design and virtue

Status: draft

## Purpose

"It works on my breadboard" is a real achievement and a
dangerous sentence. The breadboard version lives in a kind
world: short wires, a bench supply with a current limit,
your hands nearby, nobody plugging in the wrong cable,
nobody's kid dropping it in anything. A printed circuit
board — a **PCB**, copper traces laminated onto fibreglass
instead of jumper wires in spring clips — leaves that kind
world. It gets shipped, dropped, powered from whatever
adapter was in the drawer, touched by statically charged
fingers in January, and debugged at 2 a.m. by someone who
is not you and does not have your schematic memorised.

This chapter is the gap between those two worlds. Chapter
19 proved every wire is a capacitor and an inductor; here
that stops being philosophy and becomes layout: where the
copper goes, what it hugs, what it avoids. And around the
layout sits the stuff nobody teaches in school — reverse
voltage, overvoltage, overcurrent, static discharge,
ground loops, interference, test points, packaging — the
unglamorous disciplines that decide whether a board
survives the world or merely worked once, on a bench, in
December.

The standard to aim at, stated plainly: resilient enough
that a kid can drop it in the bathtub *when it is not
plugged in*, dry it off, hook it up to the wrong cable,
and have some hope it still works. Not a guarantee —
hope, engineered. That hope is this chapter. Battery
out if it has one, and *fully* dry — days, not a
towel — before power; water plus voltage is corrosion
with a deadline.

Safety is the book's usual promise: everything you build
here is low-voltage. Where high voltage appears, it is
recognition only — how to see an isolation barrier on a
board and respect it, never how to build mains equipment.

## Prerequisites

- Chapter 3: drivers, Recipe 6 protection — the circuits
  this chapter places; Chapter 7: the 100 nF rule
- Chapter 13: inductance, transformers, isolation
  recognition
- Chapter 19: impedance, return paths, differential pairs,
  propagation delay
- Appendix E: packages, because footprints are packages
  with opinions

## You will need

- KiCad (free and cross-platform, clearing Chapter
  17's toolchain bar with room to spare) or any PCB CAD you like; the flow transfers
- A board you already own and can inspect: a dev board
  or other battery/USB/external-adapter low-voltage
  board, unplugged — not anything with a mains supply
  inside; the Preface's rule stands, we do not open
  mains equipment
- Calipers or a ruler, a multimeter with continuity beep
- Optional: a first small board order — the chapter's
  build is designing one properly, then deciding

## The stackup: layers are a decision

A PCB is a sandwich. Copper layers alternate with
dielectric — fibreglass-epoxy, usually **FR-4** — and the
recipe of thicknesses is the **stackup**. Two layers is
the hobby default; four is where high-speed manners get
easy; motherboards run eight to fourteen and the
serpentines later in the chapter live on such layers.

![Four-layer stackup: L1 signal and components, L2 unbroken ground plane, L3 power plane, L4 signal, dielectric thickness setting impedance](../images/ch20-pcb-stackup.svg)

The rule that matters: **every signal layer should hug an
unbroken plane**. Chapter 19 said the return current
hugs the trace; the plane is what gives it somewhere to
hug. A trace over a solid ground plane is a microstrip
with a known impedance and a tiny loop area. The same
trace crossing a split in that plane forces its return
on a detour, and the detour is an inductor, an antenna,
and a noise source wearing a trench coat.

On a two-layer board you fake it: route signals on top,
pour ground on the bottom, keep the bottom as unbroken
as you can, and **stitch** the pours together with vias —
plated holes connecting layers — wherever ground appears
on top. A **via** is not free: roughly a nanohenry of
inductance for a through-board via, which is why the
decoupling section below cares where they sit.

Dielectric thickness is an electrical choice, not just a
mechanical one: it sets the trace width that gives
50 Ω (Chapter 19), so when a fabricator offers standard
stackups, pick one and design to its numbers instead of
inventing your own.

## Ground is a place, not a net

Schematics draw ground as a symbol that is everywhere
the same. Boards know better. Ground is copper, copper
has inductance, and current through inductance makes
voltage — so "ground" at the connector and "ground" at
the ADC can differ by enough to matter, exactly when
something switches.

Three habits carry most of the weight:

- **One solid plane beats clever splits.** Splitting
  ground into analog and digital regions sounds virtuous
  and usually creates the detours above. Keep one plane,
  and control where currents flow by placement: noisy
  digital over here, quiet analog over there, returns
  that never need to cross.
- **Star grounding where currents are big.** When a
  power stage and a signal stage share a return, join
  them at one deliberate point — the star — so motor
  current never flows through the sensor's reference.
- **Never route over a split.** If a plane must split
  (an isolation barrier, below), signals cross it only
  through components designed for the crossing.

### Ground loops: the hum with an address

Connect two earthed boxes with a cable whose shield is
also a signal return, and you have built a loop through
the building's earth wiring. Mains-frequency currents
circulate in it, and audio gear announces the fact as
hum. That is a **ground loop**: multiple earth paths
enclosing area, with the cable shield as one side.

The cures are the chapter in miniature: break the loop
with isolation (Chapter 13's transformer, an **opto-isolator** (LED and
phototransistor in one package; the signal crosses as
light), a digital isolator), refuse to use the shield as a return
(differential signalling, Chapter 19, subtracts the
loop's voltage away), or star the signal returns so the
loop encloses no signal path. Never cure hum by lifting a safety
earth. That wire is not a signal; it is the thing that
keeps a fault from making the chassis live.

## Decoupling is loop discipline

Chapter 7 said put a 100 nF capacitor at every chip.
This chapter says where, and the where is the whole game.

![Decoupling loop good and bad: cap at the pins gives about 1 nH loop, cap far away with detouring return about 10 nH; 10 nH and a 100 mA per ns edge is a 1 V dip](../images/ch20-pcb-decoupling.svg)

When a chip switches, it gulps charge in nanoseconds.
The capacitor is the local tank, but the tank pours
through a loop: cap pad, trace, power pin, die, ground
pin, via, plane, back to the cap. That loop's inductance
decides how fast charge arrives. Rule of thumb: about
**1 nH per millimetre** for a loop in air or over a
broken plane; over a solid plane nearer 0.3 nH/mm —
the stackup section paying rent. The scenic route
below is what a split plane or two-layer detour buys. Worked: a 100 mA edge
in 1 ns through 10 nH of scenic-route loop drops
V = L·di/dt = 10 nH × 0.1 A/ns = **1 V** — a brown-out
on a 3.3 V rail, from layout alone. The same capacitor
in a 1 nH loop drops 0.1 V. Placement beats value; a
perfect capacitor 10 mm away is a decoration.

The discipline: cap on the same side as the chip, as
close to the power/ground pin pair as footprints allow;
vias at the pads, not at the end of a trace; route power
*through* the cap pad to the pin so the cap is in the
path, not on a side branch; one cap per power pin pair,
not one per chip. Bulk capacitance (10 µF and friends)
lives near the regulator and the connector; the 100 nF
ceramics live at the pins. Both, not either.

## Traces: width, current, and honesty

A trace is a resistor that heats. Sizing for current is
an old empirical business; the IPC-2221 curve fit is the
widely used estimator, conservative and honest about it:

```text
I = k × ΔT^0.44 × A^0.725
```

with A the copper cross-section in square mils, ΔT the
allowed temperature rise, k = 0.048 outer layers,
0.024 inner. One ounce copper — the default — is 35 µm
thick. Worked: 1 A at a 10 °C rise on an outer layer
needs about 0.30 mm (12 mil) of width; the same amp on
an inner layer needs about 0.78 mm (31 mil), because
buried copper cannot shed heat. A 10 mil outer trace
carries roughly 0.9 A at that rise. Signal traces are
sized by impedance and manufacturability, not current;
power traces by this, then rounded up, never down. And
check voltage drop too: a trace can be cool enough and
still drop more than your load forgives.

Vias carry current too, and less than you hope; parallel
vias for power, and remember a via in a power path is
also its nanohenry. Thermal reliefs — the little spokes
connecting a pad to a plane — exist so a soldering iron
can heat the pad; on high-current pads they are also a
bottleneck, so choose deliberately.

## Differential pairs and serpentines

Chapter 19 introduced the differential pair; layout is
where it is kept or broken.

![Differential pair routing: D+ and D- routed as one object, spacing held constant, same length and bends](../images/ch20-pcb-diffpair.svg)

Route the pair as one object: constant spacing (spacing
sets the differential impedance with the plane distance),
same layer, same bends, vias in pairs if at all, never
split around an obstacle, never over a plane split.
Length-match within the pair first — skew between D+ and
D− turns differential signal into common-mode noise,
which is the EMI section's problem arriving early.

Then the squiggles. Signal delay on FR-4 surface trace
is about **6 ps per millimetre** (inner layers nearer
7 ps/mm, the field fully in dielectric). Ten millimetres
of length mismatch is 60 ps of skew. At 100 MHz that is
nothing; on a memory bus with a 1 ns timing budget it is
6% of everything, per trace, before the chips have had
their say.

![Serpentine length matching: long trace 75 mm about 450 ps, short trace serpentined from 40 mm to 75 mm so arrivals match; FR-4 surface trace about 6 ps per mm](../images/ch20-pcb-serpentine.svg)

**Length matching** adds serpentine meanders to the
short traces until arrivals line up. Worked: a bus
spanning 40 mm, longest trace 75 mm after routing
around the package. The straight 40 mm trace arrives in
≈240 ps, the 75 mm one in ≈450 ps; the short ones get
squiggles until they too are ≈75 mm. Keep serpentine
segments spaced apart — tightly folded meanders couple
to themselves and the delay you bought is less than the
copper you spent — and match to the tolerance the
interface actually specifies, not to zero. Squiggles
beyond need are just antenna farm.

## Protection: the never-taught syllabus

School teaches circuits that work. The world teaches
circuits that survive. The boundary of the board —
every connector, every cable, every finger — is where
survival is decided. Chapter 3 Recipe 6 built the
circuits; here is where they live and why.

### Reverse and overvoltage

Someone will connect power backwards, and someone will
connect the 12 V adapter to the 5 V board. Design as if
both have already happened — but notice they are
different faults wanting different defences.

Against **reverse polarity**:

- **Series diode**: simple, costs a diode drop forever.
  Fine at 12 V, painful at 3.3 V.
- **PMOS ideal diode** (Recipe 6): millivolts of drop,
  the grown-up answer; mind the body diode direction —
  Chapter 1's fuller symbol earns its keep here.
Against **overvoltage**, first be honest about which
kind. A **TVS diode** at the entry — a transient
voltage suppressor across the input, invisible in
normal life, clamping spikes — eats *transients* only.
Chapter 1 warned that stand-off voltage is not
clamping voltage, and Chapter 3 warned it ignores
steady overvoltage until it cooks: a TVS is not
protection against the wrong adapter, it is a spike
eater that will sacrifice itself on a steady 12 V.
Sustained overvoltage wants a **crowbar** — a circuit
that deliberately shorts the supply when voltage goes
too high, blowing the fuse to save the board — or an
eFuse with an overvoltage cutoff (below). Violent,
effective, recognition-grade here; know they exist
before you need them.

Placement is the virtue: protection at the connector,
before the first trace wanders across the board carrying
the fault with it. **Silkscreen** — the printed ink legend on the board —
the polarity and voltage
at the connector in letters a tired human can read, and
prefer keyed connectors that make the wrong connection
mechanically difficult. The cheapest protection is a
plug that only fits one way.

### Overcurrent

A fuse is a deliberate weak link that fails open before
something expensive fails short. **PTC resettable fuses** (positive temperature
coefficient: resistance climbs as they heat)
trip by heating and recover when cool — kind to
batteries and USB ports, slower and vaguer than a real
fuse. **eFuses** are silicon: current limit, soft start,
reverse blocking on parts that offer it, at silicon
prices.
Coordinate the chain: the fuse protects the wiring and
the board; the regulator's own limit protects the
regulator; neither protects a trace you sized by hope.
And be honest about the trace-as-fuse: an undersized
trace *will* act as one, once, at the worst place,
possibly flaming. Size copper so the fuse is always the
weakest link, on purpose.

### Static discharge (ESD)

A human in winter is a kilovolt source with a small
capacitor — the **human body model** used in ESD
testing is roughly 100 pF discharged through 1.5 kΩ,
and real fingers reach a few kilovolts, around or
below what you can feel. That is the chip-handling
model; the discharge arriving at a connector is
modelled harder and faster (IEC 61000-4-2), which is
the rating to look for on TVS arrays. Chips die from this
silently, or worse, wounded.

Defence lives at the boundary again: **TVS arrays** on
connector pins, placed at the connector with the
shortest possible path to ground; connector shells
bonded to chassis or a ground ring around the board
edge so the discharge current goes around the board,
not through it; no sensitive trace routed near the edge
where fingers and cables arrive. The principle is the
same as the TVS at power entry, generalised: give the
violence a short, boring path home that does not pass
through anything you love.

## EMI: layout is the first EMC tool

**Electromagnetic interference** is two problems wearing
one coat: emission (your board radiating or conducting
noise into the world) and susceptibility (the world
returning the favour). Compliance labs and ferrite
clamps come later; the first tool is layout, and it is
mostly this chapter already:

- **Loop area is the master variable.** Big loops
  radiate, receive, and ring. Planes, tight decoupling
  loops and hugged returns are EMI measures that happen
  to also make circuits work.
- **Edge rate is a choice.** A 1 ns edge has harmonics
  into hundreds of megahertz whether your clock is
  1 MHz or not. Series resistors to slow edges that do
  not need to be fast are cheap virtue (Chapter 19's
  termination, doing double duty).
- **Cables are antennas** attached to your board.
  Common-mode chokes at connectors strangle the
  common-mode current that does the radiating while
  differential signals pass; ferrite beads in a single
  line impede everything on that line, signal included.
  Recognition here; Chapter 19's pairs are why the
  choke trick works.
- **Shielding is the last resort**, not the first: a
  can over a noisy section works, and a board that
  needs one everywhere was laid out wrong.

Keep clocks and fast edges away from board edges and
connectors, keep signal traces out from under and beside the
crystal, and follow the chip maker's layout note on
whether ground pour goes beneath it — makers disagree,
and theirs was tested with your chip, and remember the
oscilloscope probe lesson: if you can measure it
ringing, it is radiating.

## High voltage: recognition and respect

Some boards carry mains or other high voltage alongside
low-voltage logic. This book does not build those. It
does teach you to read one:

- An **isolation barrier** is a visible frontier: a gap
  in every copper layer, often a milled **slot or
  cut-out** under the opto-isolator or transformer that
  crosses it, because the slot lengthens the surface
  path — **creepage** — that leakage and arcs must
  travel. Clearance is the straight-line air distance;
  creepage is the walk along the surface. Slots make
  the walk longer.
- **Keep-out zones** in the CAD are the designer's
  promise that nothing crosses: no traces, no pours, no
  silkscreen heroics, no mounting screw bridging the
  gap.
- Only components rated for the crossing — optos,
  transformers, isolator chips, rated capacitors —
  straddle the frontier, and they straddle it alone.

If you see that frontier in a photograph, or on a
board already open in front of you, you are
looking at the part that keeps the low-voltage side
touchable. Do not defeat it, do not bridge it with a
probe ground clip, and do not copy the layout from
memory into your own design. Recognition and respect;
the building of it is a different book with different
promises.

## Virtue: designing for the 2 a.m. debugger

Everything above is physics. This section is manners,
and manners are what separate a board from a puzzle:

- **Test points** on every rail and every signal you
  might ever want to scope, sized for a probe tip and
  labelled in silkscreen. A test point costs nothing at
  design time and everything at debug time.
- **Programming and debug headers** placed where a cable
  actually fits, with pin 1 marked, keyed if possible.
  For production, **pogo-pin fixtures** — a bed of
  spring-loaded pins pressing test pads — program and
  test boards without connectors at all; that only works
  if test pads are sized (about 0.9 mm and up is a
  friendly target), spaced for the fixture, kept off the
  board edge, and all on one side. Design for test is a
  layout input, not an afterthought.
- **Silkscreen that helps**: reference designators
  readable after assembly, polarity marks, connector
  pinouts, board name, revision, and date. Future you is
  a stranger; write for the stranger.
- **Mounting holes** in the corners, clear of copper,
  sized for real screws with real washers. Heavy parts —
  transformers, big electrolytics, heatsinks — get
  mounting holes *near them*, because their mass on
  solder joints alone is a shipping-shock failure
  scheduled in advance. Board flex cracks ceramic
  capacitors and ball-grid-array (BGA) joints; support the board where
  the weight is.
- **Connectors on one side** where the enclosure allows,
  at the edge, with strain relief thought through: a
  cable yank should load the enclosure or the connector
  shell, never the solder joints alone.

## Packaging: the board is not the product

A PCB becomes a product inside an enclosure, and the
enclosure is part of the circuit: it sets connector
placement, heat paths, and what fingers can touch.

- Decide the box before the board outline, not after.
  Mounting holes, connector edges and height limits are
  enclosure facts.
- **Thermal path**: hot parts need somewhere for heat
  to go — copper pour as heatsink, thermal vias under
  power pads, a path to the enclosure wall, or honest
  airflow. A sealed plastic box is an oven with a
  datasheet.
- **Conformal coat** — a thin polymer film over the
  assembled board — buys humidity and splash tolerance,
  the bathtub clause's engineering cousin. Recognition
  here: it complicates rework, so it is a decision, not
  a default.
- Labels on the outside: what it is, what power it
  wants, which way the cable goes. The silkscreen
  virtue, promoted to the enclosure.

## The flow: KiCad to a board in hand

The modern hobby flow, recognition-grade: schematic,
identify packages (Appendix E) and take footprints
from datasheet land patterns, lay out
the board, run **DRC** — design rule checking, the CAD
verifying clearances, widths and unconnected nets
against rules you set from the fabricator's capabilities
— then export **Gerber** files, the layer-by-layer
artwork format fabs have eaten for decades, plus a drill
file. Upload to a fabricator — OSH Park and JLCPCB are
the names hobbyists know. OSH Park is the classic
starter recommendation: small quantities, simple
per-area pricing, boards panelised with other hobbyists'
designs, and a track record long enough that the
upload page will still exist when you come back for
revision two. Criteria from Chapter 17 apply:
buyable, documented, still there next year — and
boards arrive in days to weeks.

Virtue in the flow: set design rules from the fab's
published capabilities *before* routing, not after DRC
complains; order a stencil if you will hand-place
surface-mount parts; put the revision in the silkscreen
and the filename; and when the boards arrive, inspect
and continuity-check before power, then first power-up
through a current-limited supply. The breadboard habit
of current limits is the last protection device, and it
is free.

## Reading a real board

Everything in this chapter is visible on boards you
already own, once you know the shapes:

![Reading a real board: USB entry with fuse and TVS, differential pair, SoC, length-matched serpentines to memory, crystal keep-out, isolation frontier with opto straddling, star ground, test points](../images/ch20-pcb-reading.svg)

- **Serpentines** beside a memory chip: length-matched
  bus, delay made visible.
- **A tight pair** running from chip to connector:
  differential signalling, spacing held like a promise.
- **A dashed frontier** with slots and one component
  straddling: isolation barrier. Respect it.
- **A star point** where fat traces meet: ground
  discipline for big currents.
- **Rows of bare pads** with no components: test points,
  or a pogo fixture's landing strip.
- **A keep-out moat** around a crystal: no signal
  traces in its neighbourhood.
- **Fat traces and pours** near connectors and
  regulators: current, sized by somebody who did the
  arithmetic.
- **Protection at the entry**: fuse, TVS, fat ground
  ring — the never-taught syllabus, in copper.

## Gotchas

- Ground is not ground everywhere; measure between
  grounds before blaming the ADC.
- A plane split under a fast trace is an inductor you
  designed by accident.
- Decoupling value is the least important thing about
  the decoupling capacitor.
- Serpentines folded too tightly couple to themselves;
  delay bought is less than copper spent.
- The fuse must be the weakest link on purpose, or the
  trace will volunteer.
- TVS stand-off is not clamping voltage (Chapter 1);
  ESD parts belong at the connector, not near the chip.
- Heavy parts on solder alone are a drop test waiting
  for a date.
- DRC passing means the board matches your rules. If
  your rules were wrong, it passes wrongly, beautifully.

## Summary

- It works on the breadboard is the start; surviving
  the world is the chapter: protection, grounding,
  EMI, testability, packaging.
- Stackup: signal layers hug unbroken planes; return
  paths are designed, not hoped for.
- Ground loops hum; star points, isolation and
  differential signalling cure them. Never lift safety
  earth.
- Decoupling is loop discipline: ~1 nH/mm, placement
  beats value, vias at the pads.
- Traces sized for current by IPC-2221 arithmetic,
  rounded up; differential pairs routed as one object;
  serpentines buy delay at ~6 ps/mm.
- Board entry is a fortress: reverse, overvoltage,
  overcurrent and ESD protection at the connector,
  coordinated so protection acts before copper does.
- EMI is layout first: loop area, edge rates, cables,
  then ferrites and cans.
- Isolation barriers are recognised and respected;
  this book builds low-voltage only.
- Virtue is manners: test points, headers, silkscreen,
  mounting holes near heavy parts, connectors on one
  side, a box decided before the outline.
- Next chapter cashes all of this in: every bus in the
  family album is these decisions, standardised.

## Extensions

- Take a dead board and annotate it against the reading
  gallery; find one of each shape.
- Lay out a small board in KiCad — a Chapter 3 driver
  with protection at the entry — run DRC, export
  Gerbers, and price it at two fabricators before
  deciding.
- Measure ground bounce: scope between two ground
  points on a switching board and watch "ground" move.
- Length-match a pair on paper for a 25 mm mismatch
  and state the skew in picoseconds and in fractions
  of a 125 MHz period.

## The pre-order checklist

This chapter doubles as a checklist. Run it before
ordering, every time, especially when you are sure you
do not need to:

### Power entry and protection

- [ ] Connector keyed or polarity silkscreened, voltage
  printed at the connector
- [ ] Reverse protection: diode or PMOS ideal diode
- [ ] Overvoltage: TVS at the entry, stand-off above
  normal, clamp below downstream limits
- [ ] Overcurrent: fuse, PTC or eFuse sized so it fails
  before any trace does
- [ ] ESD: TVS arrays at connectors, shell/ground-ring
  path around the board, sensitive traces away from
  edges

### Ground, planes, EMI

- [ ] Signal layers hug unbroken planes; no fast trace
  crosses a split
- [ ] Ground pours stitched with vias; star point where
  big currents meet small signals
- [ ] Ground-loop paths thought through; isolation or
  differential where cables leave the box
- [ ] Loop areas small; clocks away from edges and
  connectors; crystal keep-out respected
- [ ] Edge rates no faster than needed; series resistors
  where they help

### Placement and routing

- [ ] Decoupling cap at every power pin pair, vias at
  the pads, power routed through the cap
- [ ] Power traces sized by arithmetic, rounded up;
  voltage drop checked
- [ ] Differential pairs routed as one object, spacing
  held, length-matched within tolerance
- [ ] Serpentines only where the timing budget asks,
  spaced so they do not couple to themselves
- [ ] Heavy parts supported: mounting holes near
  transformers, big caps, heatsinks

### Virtue and packaging

- [ ] Test points on rails and key signals, labelled
- [ ] Programming/debug header fits a real cable, pin 1
  marked; pogo pads sized and one-sided if fixtured
- [ ] Silkscreen: designators, polarity, pinouts, board
  name, revision, date
- [ ] Mounting holes clear of copper, sized for real
  screws; connectors on one side, strain relief planned
- [ ] Enclosure decided: outline, height, thermal path,
  outside label with power requirements
- [ ] Isolation barrier, if any: keep-out honoured,
  slots under crossing parts, nothing bridging

### Before you click order

- [ ] Design rules set from the fab's capabilities, DRC
  clean, Gerbers and drill exported and eyeballed
- [ ] Footprints checked against Appendix E and the
  actual parts in hand
- [ ] Revision in silkscreen and filename
- [ ] First power-up plan: current-limited supply,
  continuity check first

## References

- Howard Johnson & Martin Graham, *High-Speed Digital
  Design* — return paths, decoupling, probing.
- Eric Bogatin, *Signal and Power Integrity —
  Simplified* — planes, loops, EMI as layout.
- IPC-2221 trace-current estimator, as summarised in
  the text; IPC-2152 is its newer, less conservative successor.
- Henry Ott, *Electromagnetic Compatibility
  Engineering* — ground loops, shielding, the boundary
  discipline.
- Chapter 3 Recipe 6 for the protection circuits,
  Chapter 13 for isolation, Chapter 19 for the physics
  this chapter places, Appendix E for packages.
