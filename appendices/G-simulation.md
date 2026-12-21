# Appendix G — Simulation: the third bench

This book teaches two ways to prove a circuit: on paper, with the
arithmetic shown, and on the bench, with a meter. There is a third
bench, and for some readers it is the one that matters first: a
**simulator**, a program that models the circuit and shows you what
it would do, before — or instead of — wiring anything.

Simulation lowers the barrier of entry in a way nothing else in
this book can. No parts order, no breadboard, no waiting for a
parcel, no smoke. A reader with only a laptop can build tonight,
break the circuit safely, fix it, and arrive at the physical bench
already knowing what should happen. That is not a lesser version
of building. It is rehearsal, and professionals rehearse.

The honest limit, stated up front because it shapes everything
below: **a simulator proves the logic; the bench proves the
circuit.** Simulated gates are ideal. They have no input
thresholds to straddle, no switch bounce, no decoupling
capacitors to forget, no loose breadboard contacts, and they
never get hot. Every one of those is a thing this book teaches
you to respect, and none of them exists in the model unless you
put it there. Use simulation to find out whether the *idea* is
right. Use the bench to find out whether the *circuit* is.

![One design, three benches](../images/app-g-three-benches.svg)

## The tools this book targets

The selection rule is the same one Chapter 17 applied to FPGA
toolchains: free, no paid licence and no subscription, runs on
Linux, and not Windows-only. Three tools pass it, one for
each kind of circuit in this book.

| Tool | For | Licence | Platforms |
| --- | --- | --- | --- |
| Logisim-evolution | Digital logic | GPL-3.0 | Windows, macOS, Linux |
| ngspice (in KiCad) | Analogue circuits | BSD-style | Windows, macOS, Linux |
| Icarus Verilog | HDL (hardware description) simulation | GPL-2.0-or-later | Windows, macOS, Linux |

Versions move; Logisim-evolution's was checked in December
2026. What matters is the shape of each tool, not the third digit
of its version number.

## Logisim-evolution: logic you can poke

**Logisim-evolution** is a free, open-source digital logic
simulator (GPL-3.0; version 5.1.0 in November 2026, actively
maintained). Installers for Windows, macOS and Linux bundle the
Java runtime it needs, so there is no separate Java hunt. Two
honest caveats: the macOS app is unsigned, so first launch is
right-click → Open, and it is a desktop program — there is no
phone or browser version.

You draw the circuit the way you would wire it: gates, flip-flops
and counters placed on a canvas, wires dragged between pins, then
inputs you can click to toggle while outputs light up. The
component library is large and includes a 74xx TTL family, so
many chips from Chapters 8 to 10 exist by name — TTL-named
(74390) where the book builds with 74HC (74HC390); function and
pinout are the match that matters, thresholds are not modelled. Three features earn
their keep for this book:

- **Subcircuits.** A circuit you build once becomes a component
  you can place inside a bigger one — Chapter 8's adder inside
  Chapter 15's datapath is the obvious exercise.
- **The chronogram.** A timing-diagram view that records signals
  against time as the circuit runs: Chapter 10's timing diagrams,
  except the circuit draws them for you and you can check your
  hand-drawn version against it.
- **Test vectors.** Input/output expectations in a text file,
  run against the circuit automatically — the seed of the
  testbench habit Chapter 17 formalises.

It also has FPGA board support, including Terasic DE boards, and
can drive a vendor toolchain if one is installed. That is a
bridge, not a requirement, and only the synthesizable subset of
components makes the crossing: the same counter can live in Logisim,
then in Verilog on Chapter 17's DE0-Nano, then in 74HC on the
bench. One design, three benches.

### Exercises: Chapter 10, simulated first

Sequential logic is where simulation helps most, because state is
invisible on a breadboard until it goes wrong. In order:

1. **The SR latch.** Build Chapter 10's two-NOR latch. Set it,
   reset it, then apply the forbidden input combination and watch
   what the model does — then read what Chapter 10 says the real
   gates do. Releasing both inputs is a race in silicon, settled
   by whichever gate is faster and honestly unpredictable; in the
   model you release them one click at a time, so the outcome is
   your click order wearing a lab coat.
2. **D flip-flop and register.** Clock data through, then chain
   four into a shift register and walk a single 1 along it on the
   chronogram.
3. **The seconds counter.** Chapter 10's bench build, 00 to 59 on
   BCD outputs, simulated before it is wired. Drive it from a
   clock component, watch the tens digit roll over, and break the
   reset decode on purpose to see 60, 61, 62 — the failure is
   free here.
4. **Debounce, honestly.** Chapter 10's debouncer is an RC
   network and a Schmitt trigger — analogue parts Logisim has no
   model for. Feed a Schmitt-input gate from a clean simulated
   switch instead and observe that it does nothing interesting.
   That is the lesson: the bounce it exists to cure is a physical
   behaviour the model does not have. Some circuits can only be
   proved on the bench, and knowing which is engineering
   judgement.

Combinational chapters benefit too — Chapter 8's adder and ALU
are quick builds, and a truth table you can click through beats
one you only read — but if you simulate one chapter, make it
Chapter 10.

## ngspice in KiCad: the analogue bench

Logic simulators know nothing about voltages. For the analogue
half of this book — transistor stages, amplifiers, oscillators,
filters — the tool is **SPICE**, the circuit simulator family
descended from Berkeley's original, and the open-source
implementation this book targets is **ngspice**. You will usually
meet it inside **KiCad**, the free schematic-and-PCB program:
draw the schematic, attach simulation models to the parts
(most KiCad symbols arrive without one; manufacturer model
files are the usual source), run,
and plot voltages and currents against time or frequency. The
same schematic can later become a PCB, which ties this appendix
to the PCB-design chapter queued after Chapter 19.

What ngspice is good for here:

- **Bias points.** Chapter 4's amplifier operating point, solved
  for the model instead of approximated by hand, so you can see
  how far the
  hand arithmetic was from the model's answer — and learn which
  approximations were safe.
- **Frequency response.** Chapter 18's filters plotted before a
  single capacitor is bought, corner frequencies and notch depth
  included.
- **Oscillator startup.** Chapter 5's circuits starting — or
  refusing to, which is its own education. A transient analysis
  contains no thermal noise, so the real circuit's starting
  signal is absent; give the model a deliberate nudge, an
  initial condition or a supply ramp, the way the bench gives
  it noise for free.

The limits are the mirror of Logisim's. A SPICE model is only as
good as the model file behind it: a transistor model captures
much of Chapter 1's behaviour and none of your breadboard's
stray capacitance, lead inductance or warm fingers. Convergence
failures — the solver giving up — are a rite of passage, not a
sign your circuit is wrong. And a simulation that shows a
beautiful waveform at 40 V on a part rated for 30 V has proved
nothing except that models do not smoke.

> **Recognition: LTspice.** Analog Devices' LTspice is free and
> widely used, with excellent models for its own parts. It is
> published for Windows and macOS only — no Linux build — so by
> this book's toolchain rule it is recognition, not the target: know it
> exists, use it if your lab does, but nothing in this book
> requires it.

## Icarus Verilog: simulation as text

Chapter 17 already introduced the third kind: **Icarus Verilog**
(`iverilog`), which simulates a hardware description rather than
a drawing. The circuit is text, the testbench is text, and
Chapter 17's testbenches print their results as text you read.
It is the natural companion to the FPGA bench — simulate the
design, then load it into fabric.

The three tools divide the work: draw the logic, model the
voltages, describe the hardware.
Each step trades immediacy for power, and none of them replaces
the bench. They make the bench time count.

## What simulation cannot teach

Collect the limits in one place, because they are the curriculum
of the physical chapters:

- **Thresholds and noise margins** (Chapters 2, 6 and 7): simulated
  logic is HIGH or LOW; real inputs have a forbidden middle, and
  real outputs sag under load.
- **Bounce, glitches and races** (Chapters 9 and 10): ideal
  switches and zero-delay gates hide exactly the behaviours
  debouncers and synchronous design exist to tame. (Some logic
  simulators can add gate delays; the default ideal model is the
  one to distrust politely.)
- **Power and heat** (Chapter 3): no simulated transistor ever
  needed a heatsink, and no simulated LED ever needed its
  resistor — until you remember the resistor is for the real one.
- **Parasitics** (Chapter 19): every real wire is a capacitor;
  no simulated wire is, unless you model it. At speed, the bench
  wins arguments the simulator did not know were happening.
- **The parts you actually bought**: counterfeits, dead-on-arrival
  chips and loose contacts are bench-only phenomena. A circuit
  that simulates perfectly and does nothing on the breadboard is
  telling you something true about the physical world. Listen to
  it the way Chapter 10 teaches: bisect by stage.

None of this is an argument against simulating. It is the reason
to use all three benches — each catches the failures the others
cannot see.

## Getting started

- Logisim-evolution: <https://github.com/logisim-evolution/logisim-evolution/>
  — download only from the project's own releases page; the installers
  bundle Java. Start with the built-in tutorial, then build the
  SR latch above.
- KiCad (with ngspice integrated):
  <https://www.kicad.org/> — the schematic editor's simulator
  runs ngspice; the ngspice manual and tutorials live at
  <https://ngspice.sourceforge.io/>.
- Icarus Verilog: <https://steveicarus.github.io/iverilog/> —
  Chapter 17's testbenches are the worked examples.

If you have a laptop and no bench yet, start tonight: Logisim,
the latch, the chronogram. The parts can catch up.
