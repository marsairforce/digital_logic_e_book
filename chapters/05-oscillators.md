# Chapter 5 — Oscillators

Status: draft

## Purpose

Chapter 4 ended with a warning: feedback with the wrong sign turns
an amplifier into an oscillator. This chapter walks through that
door on purpose. An oscillator is an amplifier that copies its own
output back to its input, in phase, with just enough gain to
sustain itself — a circuit that sings one note forever, powered by
nothing but a DC supply and its own conviction.

Oscillators are where the book's two halves meet. The relaxation
oscillators here are logic circuits that refuse to settle; the sine
oscillators are Chapter 4 amplifiers with a frequency-selective
feedback network; and Chapter 11 will take the crystal and 555
versions and put them to work as digital clocks. This chapter
explains the species. Later chapters employ them.

The KiCad sources for the schematics live in `schematics/`
(`ch05-osc-*.kicad_sch`), as usual.

## Prerequisites

- Chapter 2: thresholds, Schmitt triggers and regeneration
- Chapter 3: transistor switching and current sources
- Chapter 4: gain, bias, feedback and the linear region

## You will need

- A 5 V supply; ±9 V or ±12 V for the op-amp sine oscillators
- 2N3904 transistors, LEDs, resistors and capacitors as drawn
- A 74HC14 Schmitt inverter and a 74HC04 hex inverter; a
  74HCU04 unbuffered inverter for the Pierce build (TI's
  SN74HCU04N is the DIP version; some makers offer SMD only)
- A TL071 op-amp and 1N4148 diodes
- A 10 µH inductor and 100–200 pF capacitors for the LC build
- A 16 MHz crystal and 27 pF capacitors for the Pierce build
- A multimeter; an oscilloscope (Appendix F) earns its keep here,
  and a frequency counter or a radio receiver helps at megahertz

## Why oscillation happens

![Feedback loop diagram with loop gain and phase](../images/ch05-osc-feedback-loop.svg)

Take an amplifier, sample its output, pass the sample through a
network that shifts its phase and scales it, and add it back to
the input. Two conditions decide whether the loop sings, known
as the **Barkhausen conditions**, and they are worth stating in
bench language:

1. **Phase:** going all the way around the loop, the signal must
   arrive back in phase with itself — total shift 0°, or 360°,
   or any whole number of turns. In phase, each trip around
   reinforces the last. Out of phase, each trip cancels it, and
   you have ordinary negative feedback (Chapter 4) instead.
2. **Gain:** the loop gain A×B — amplifier gain times the
   fraction fed back — must be at least 1 at that frequency, so
   the signal does not shrink on each trip.

Note what is *not* in the conditions: an input. There isn't one.
The starting signal is noise — thermal noise, supply turn-on
transients, the room's electromagnetic weather. At the one
frequency where phase and gain line up, that frequency's slice
of the noise gets amplified around the loop, growing every trip.

![Oscillator startup envelope and astable waveforms](../images/ch05-osc-startup-astable.svg)

Left panel: the growth cannot continue forever, because something
always limits it — the amplifier saturates, diodes conduct, a
lamp filament heats, the transistor runs out of load line
(Chapter 4). As amplitude rises, the effective loop gain falls,
and it settles exactly where loop gain equals 1. That settling
is not a coincidence or a tuning exercise; it is automatic, every
time, which is why oscillators work at all. But *how* it limits
decides the waveform's purity. Limit gently, with a mechanism
that barely touches the sine, and the output is clean. Limit by
slamming into the supply rails and you have built a square-wave
generator wearing a sine oscillator's clothes — sometimes useful,
never hi-fi.

Three quantities will follow us through the chapter:

- **Q**, the quality factor: roughly, how many cycles the
  frequency-determining network rings before its stored energy
  decays. High Q means the network insists on its frequency and
  shrugs off disturbances. An RC network's effective Q is below
  1 (the Wien network's is exactly 1/3); an LC tank manages tens to a few hundred; a quartz
  crystal, tens of thousands and up. That ladder is the whole
  story of oscillator stability in one line.
- **Supply pushing:** the frequency's dependence on supply
  voltage. Change the rail, change the bias, change the delays
  and junction capacitances, change the frequency. Decoupling
  is not optional.
- **The fridge-light problem:** probing an oscillator changes
  it. A scope probe adds picofarads and a ground lead with
  inductance; at megahertz that is a component, and the
  frequency you measure is the frequency of oscillator-plus-probe.
  Buffer first, measure second — the Pierce circuit below shows
  how.

## Relaxation oscillators

A relaxation oscillator charges a capacitor toward a threshold,
flips, and starts again. The waveform is whatever the charging
curve and the flipping make it — square-ish, triangle-ish,
sawtooth — and the frequency is set by RC and thresholds. Low Q,
modest stability, enormous usefulness: nearly every blinking LED
and every digital clock that does not need accuracy starts here.

![Two-transistor astable and Schmitt RC oscillator](../images/ch05-osc-relaxation.svg)

### The two-transistor astable

Left panel, the classic: two transistors cross-coupled through
capacitors, each collector driving the other base. It has no
stable state — *astable* — because whichever transistor is on
holds the other off through its capacitor, and the capacitor is
charging toward the moment that arrangement collapses.

Walk it through. Suppose Q1 has just turned on. Its collector
falls to near ground, and C1 drags Q2's base down with it,
holding Q2 off; D1 lights. C1 now charges through R4 toward
+5 V, Q2's base voltage rises exponentially, and after a time
set by R4 and C1 it reaches about 0.7 V. Q2 turns on, its
collector falls, C2 drags Q1's base down, Q1 turns off, D2
lights — and the mirror-image half-cycle begins. The collectors
take turns, as in the right panel of the startup figure.

The arithmetic is the capacitor-charging exponential of
Chapter 1's diode curves, evaluated between the clamp voltages:
each half-period is approximately 0.693 × R × C (0.693 is ln 2,
the time to charge halfway). With R3 = R4 = 47 kΩ and
C1 = C2 = 10 µF, each half is 0.693 × 47 kΩ × 10 µF ≈ 0.33 s,
for a period of about 0.65 s — a stately blink, about 1.5 Hz.
LED current is (5 − 2 − 0.2) V / 470 Ω ≈ 6 mA; base current
through 47 kΩ is about 90 µA, a forced gain under 70, which a
2N3904 (hFE 100–300 at 10 mA) saturates happily. Make the two
sides unequal — different R or C — and the duty cycle skews,
which is how this circuit becomes a crude PWM source.

**Bench test:** build it and time ten full cycles with a
stopwatch; compare against 0.65 s × 10. Then swap one capacitor
for 1 µF and predict the new period and duty cycle before
powering up. If you have a scope, look at a base waveform: the
exponential ramp and the sudden kick below ground at switch-over
are the whole mechanism, visible. Note the base is driven
negative by several volts each cycle — within the 2N3904's
emitter-base rating here at 5 V supply, but the reason this
circuit at higher supplies needs base protection diodes.

### Schmitt-trigger RC

Right panel: one Schmitt inverter (Chapter 2), a resistor from
output to input, a capacitor from input to ground. Output high
charges the capacitor through R1 until it crosses the upper
threshold; the inverter flips, output low discharges it to the
lower threshold; repeat. The hysteresis that made the Schmitt
trigger a good switch is what makes this a reliable oscillator:
the thresholds are far apart, so noise cannot double-trigger it.

With R1 = 10 kΩ and C1 = 100 nF, RC = 1 ms. The 74HC14's
thresholds are typically VT+ ≈ 2.5 V and VT− ≈ 1.6 V at a 4.5 V
supply (specified at 4.5 V, not 5 V — a datasheet-reading lesson
in itself), scaling roughly with the rail, which puts the period
at about 0.8 × RC, roughly 1.2 kHz at 5 V. The guaranteed
threshold windows are wide (VT+ anywhere from 1.55 V to 3.13 V at
4.5 V), so the exact figure varies from chip to chip. That imprecision is the species trait: fine for a
beeper, a debounce clock, a charge pump; hopeless as a timebase.
The capacitor waveform is a rounded triangle between thresholds,
which, buffered, is a usable triangle wave.

### The 555, honorary oscillator

The 555 timer is this same idea with the thresholds brought
inside and made precise: two comparators watching a capacitor
charge between one-third and two-thirds of the supply, a
flip-flop remembering which way it is going. It deserves — and
gets — its full treatment in Chapter 11, where it clocks the
counter bench. Here, just file it correctly: a relaxation
oscillator with good manners.

### Ring oscillators

![Ring oscillator: three inverters in a loop](../images/ch05-osc-ring.svg)

Wire an odd number of inverters in a loop. There is no consistent
assignment of logic levels — chase a 1 around the ring and it
comes back a 0 — so the loop chases itself forever, each gate's
propagation delay setting the pace: f ≈ 1 / (2 × N × tpd) for
N inverters. Three 74HC04 gates at 5 V, tpd of order 10 ns each,
oscillate at of order 10–20 MHz, the exact figure depending on
supply, temperature and loading. That dependence is the point:
chip designers put ring oscillators on silicon as process and
temperature monitors, because the ring reports exactly how fast
the transistors on that die, at that voltage, in that weather,
actually are. It also ties Chapter 2's propagation delay to
Chapter 9's carry-chain race: delay is not an abstraction, it is
a frequency you can measure. Even numbers of inverters, by
contrast, latch — that is a flip-flop, Chapter 10's business.

## RC sine oscillators

A sine oscillator is an amplifier first: a linear stage
(Chapter 4) whose feedback network passes exactly one frequency
with the right phase, and whose amplitude limiting is gentle.
RC networks suit audio frequencies, where inductors would be
bulky and lossy.

![Wien-bridge and phase-shift sine oscillators](../images/ch05-osc-sine.svg)

### Wien bridge

Left panel, the workhorse. The feedback network to the
non-inverting input is a series RC (R3, C1) over a parallel RC
(R4, C2). At one frequency, f = 1/(2πRC), the network's phase
shift is exactly zero and it passes one-third of the output back.
Barkhausen then demands an amplifier gain of exactly 3 — set by
R2/R1 = 20 kΩ/10 kΩ, gain 1 + 2 = 3 — no more, no less. With
R = 16 kΩ and C = 10 nF, f ≈ 1/(2π × 16 kΩ × 10 nF) ≈ 1 kHz.

Exactly 3 is a knife edge: component tolerances guarantee the
real circuit is never exactly there, so practical Wien
oscillators start with gain slightly above 3 and let an
amplitude-dependent element pull it back to 3. Here, two
antiparallel 1N4148 diodes across part of the feedback path
begin to conduct as amplitude grows, lowering the effective
feedback resistance and the gain. The classic alternative is a
small incandescent lamp whose filament resistance rises as it
warms — Hewlett-Packard's first product, the HP200A audio
oscillator of 1939, used exactly that, and the lamp's thermal
slowness makes it a beautifully gentle limiter. A JFET used as a
voltage-controlled resistor, servoed by a rectifier watching the
output, is the modern version of the same idea.

**Bench test:** build it on ±9 V, listen through the Chapter 4
bench amplifier (quietly), and scope the output. Measure the
frequency against the 1 kHz prediction; component tolerance
will explain the difference. Then remove the diodes and watch
the sine grow until the op-amp clips — amplitude limiting by
rail, the ugly kind — and put them back. Vary R3 and R4 together
(a dual-gang pot is the traditional tuning control) and the
frequency follows 1/R.

### Phase-shift

Right panel: an inverting amplifier (180° from the inversion)
with three RC sections in the feedback path, each contributing
60° at the oscillation frequency, totalling the other 180°.
The sections load each other, so the arithmetic gives
f = 1/(2πRC√6) and a required gain magnitude of 29 — with
R = 10 kΩ, C = 10 nF, f ≈ 650 Hz, and Rf/R = 300 kΩ/10 kΩ = 30,
just enough to start. Amplitude limiting is usually left to
clipping or a diode pair, so distortion is worse than a good
Wien bridge; the circuit's virtue is simplicity and that it
works with a single transistor stage, which is how it was built
for decades. It is also a fine demonstration that phase shift
is a budget you can spend in instalments.

## LC oscillators

At radio frequencies the RC network gives way to the **tank**:
an inductor and capacitor exchanging energy, resonating at
f = 1/(2π√(LC)), with Q set by the inductor's losses. The tank
is the frequency-determining element and the feedback network in
one; the transistor's job is to replace the energy the tank
loses each cycle, in phase, like pushing a swing.

![LC oscillator gallery: Colpitts, Hartley, Clapp, Armstrong](../images/ch05-osc-lc-gallery.svg)

All four panels use the same common-base stage (base biased by
R1/R2 and held at AC ground by Cb, feedback into the emitter)
so the differences are purely in the tank. With L = 10 µH and
C = 100 pF, f = 1/(2π√(10 µH × 100 pF)) ≈ 5.0 MHz. The tank's
characteristic impedance √(L/C) ≈ 316 Ω sets the scale of
currents and voltages in it.

- **Colpitts** — the tap is capacitive: C1 and C2 in series
  across the tank, their junction feeding the emitter. The
  series combination (200 pF ∥-series 200 pF = 100 pF) sets the
  frequency; the ratio C1:C2 sets the feedback fraction. The
  most common LC oscillator in modern equipment, because
  capacitors are stable, cheap and available in tight tolerances.
- **Hartley** — the tap is inductive: L1 and L2 in series (one
  tapped coil, in practice), C across the whole. The collector
  drives the top of the tank through a feed resistor. Tuning by
  varying C is easy; the tapped coil is the awkward part to buy,
  which is why the Colpitts usually wins now.
- **Clapp** — a Colpitts with C3 in series with the inductor.
  Make C1 and C2 large (1 nF here) so they swamp transistor
  capacitances, and let the smaller C3 (120 pF) dominate the
  frequency. The result is the most frequency-stable of the
  three against transistor and supply variations — the choice
  when an LC oscillator must behave.
- **Armstrong** — the original: tank in the collector, a
  separate **tickler coil** L2 magnetically coupled to L1
  feeding energy back to the emitter. Phase depends on which
  way round the tickler is wound; get it backwards and the
  feedback is negative and nothing oscillates, which is a rite
  of passage. Edwin Armstrong's 1912 circuit is also the seed
  of regeneration and the superheterodyne; the topology is old
  because it works.

**Bench test:** build the Colpitts. At 5 MHz a scope (Appendix F)
shows it directly; measure frequency, then touch the tank with a
finger and watch it pull — your body's capacitance is now part
of C. Shorten leads and watch the frequency move; at these
frequencies layout *is* a component. If it will not start, check
the feedback fraction (C1:C2 ratio) and the bias current before
blaming the theory: loop gain below 1 at startup is the usual
culprit, and it is Barkhausen's first condition failing quietly.

## Crystal oscillators

A quartz crystal is a mechanical resonator that happens to have
electrical terminals: a slice of quartz, piezoelectrically
coupled, ringing at a frequency set by its dimensions with a Q
of tens of thousands or more. Electrically it behaves like a
series LC with a very small capacitance and very low loss, in
parallel with the capacitance of its electrodes and package. It
has two resonances close together — series, where its impedance
is minimum, and parallel, slightly higher, where it looks
inductive — and most oscillator circuits, including the one
below, run it in the inductive region between them, where it
plays the role of a very high-Q inductor in a Colpitts-like
tank.

![Pierce crystal oscillator with load capacitors](../images/ch05-osc-pierce.svg)

The **Pierce oscillator** is the Colpitts with the crystal as
the inductor and a logic inverter as the amplifier. Rf biases
the unbuffered inverter (74HCU04 — the U matters: a buffered
74HC04 has extra gain stages inside and makes a poor linear
amplifier) into its linear region, where it is a respectable
inverting amplifier. C1 and C2 are the Colpitts divider and,
with stray capacitance, form the crystal's **load capacitance**:
CL = (C1×C2)/(C1+C2) + Cstray. A crystal specified for
CL = 18 pF with about 5 pF of stray wants C1 = C2 ≈ 27 pF, as
drawn. Get CL wrong and the frequency is off by parts per
million — irrelevant for blinking, decisive for a clock or a
radio. Rs limits the current through the crystal: crystals have
a maximum **drive level**, typically of order 100 µW, and
overdriving one ages it, shifts it, or fractures it. The output
is taken from the inverter, through a buffer before anything
loads it — probing the crystal pins directly adds capacitance
exactly where it hurts most.

This is the circuit inside nearly every digital system,
including the microcontroller clock module of Chapter 12 and the
counters of Chapter 10; it is taught here once and applied there.
Chapter 11 covers the clock-specific details — startup time,
which for a high-Q crystal can be milliseconds to seconds, and
why a crystal that starts on the bench may not start cold.

> **Recognition box — overtones, TCXO, OCXO.** Above roughly
> 30 MHz crystals are run on an overtone (usually the third),
> with the tank selecting that mode and suppressing the
> fundamental; get the selection wrong and it starts on the
> wrong mode, a classic fault. A TCXO adds temperature
> compensation for stability of order 1 ppm; an OCXO puts the
> crystal in a small oven for another order or two. GPS
> receivers discipline an oscillator against satellite time.
> All of them are the Pierce circuit with better manners.

## Controlled oscillators

An oscillator whose frequency a voltage can steer is a **VCO**.
The steering element is usually a varactor diode (Chapter 1's
voltage-variable capacitor) in the tank: reverse bias sets its
capacitance, capacitance sets frequency. Every FM transmitter,
every tunable radio local oscillator, and every clock-recovery
circuit contains one.

A **phase-locked loop** closes a feedback loop around a VCO:
a phase detector compares the VCO (usually divided down) against
a reference, a loop filter smooths the error, and the resulting
voltage steers the VCO until the phases lock. The output is a
frequency exactly related to the reference — multiplied,
divided, or cleaned of jitter — with the crystal's stability and
the VCO's agility. The CD4046 is the classic one-chip
demonstration (phase comparators plus VCO in a DIP); modern
systems bury the same loop inside every clock generator and
radio synthesizer chip. One section does not make a PLL
designer, but the block diagram — detector, filter, VCO,
divider — is worth recognising on sight, because it is feedback
(Chapter 4) wrapped around oscillation (this chapter) in the
service of Chapter 11's clocks.

## Gotchas

- **Will not start.** Loop gain below 1 at startup: weak device,
  wrong feedback fraction, lossy tank, bias point where gm is
  small. Design for loop gain comfortably above 1 and let
  limiting settle it; an oscillator that barely starts on the
  bench will not start cold, hot, or on a low battery.
- **Starts on the wrong mode.** Overtone crystals, LC tanks with
  parasitic resonances, long leads adding their own inductance.
  The loop oscillates where phase and gain line up *best*, not
  where you intended.
- **Layout is a component.** Decoupling capacitors at the device,
  ground leads short, tank components close together. At
  megahertz, a centimetre of wire is an inductor you did not
  draw.
- **Clipping is not limiting.** If the sine's tops are flat, the
  amplitude control is the supply rail and the distortion is
  whatever that costs. Gentle limiting (diodes, lamp, AGC) is
  the difference between an oscillator and a buzzer.
- **Probing changes the answer.** Probe capacitance on a tank or
  crystal node pulls frequency and can stop a marginal
  oscillator. Buffer, or probe through a small capacitor, and
  distrust the third digit.
- **Supply pushing and drift.** Frequency moves with supply,
  temperature and ageing. Quote an oscillator's frequency with
  its conditions, like every other number in this book.

## Summary

- Barkhausen: loop phase a whole number of turns, loop gain at
  least 1 to start; limiting settles it to exactly 1.
- Relaxation oscillators charge toward a threshold: astable
  pair, Schmitt RC, 555, ring. RC sets the period, Q is low,
  stability is modest, usefulness is enormous.
- Sine oscillators are linear amplifiers with frequency-selective
  feedback: Wien bridge (gain exactly 3, f = 1/2πRC), phase-shift
  (180° in three instalments, gain 29).
- LC tanks resonate at 1/(2π√(LC)); Colpitts, Hartley, Clapp and
  Armstrong differ in how the feedback tap is made.
- A crystal is a mechanical resonator with Q in the tens of
  thousands; the Pierce circuit runs it with an unbuffered
  inverter, load capacitors chosen from the crystal's specified
  CL, and drive level respected.
- VCOs steer with varactors; PLLs wrap feedback around a VCO to
  lock it to a reference.

## Extensions

- Make the astable asymmetric (R3 = 10 kΩ, R4 = 100 kΩ), predict
  the duty cycle, and verify. Then drive a buzzer instead of an
  LED and find the component values for a 440 Hz tone — and
  notice what the waveform does to the timbre.
- Build the Wien bridge with a dual-gang potentiometer for R3/R4
  and a lamp limiter instead of diodes. Compare distortion by
  ear against the diode version.
- Build the Colpitts at 5 MHz, then convert it to a Clapp by
  adding C3, and measure frequency pulling when you touch the
  tank or vary the supply 4–6 V. Numbers, not impressions.
- Put the Pierce oscillator's output into the Chapter 10 counter
  chain and divide 16 MHz down to 1 Hz. Count the stages; that
  is Chapter 11's clock, already working.

## References

Datasheet values verified December 2026; indexed in
[datasheets/manifest.md](../datasheets/manifest.md).

1. Texas Instruments, *SN74HC14 Hex Schmitt-Trigger Inverters*,
   SCLS085L — thresholds VT+ ≈ 2.5 V, VT− ≈ 1.6 V typical at
   4.5 V, with wide guaranteed windows.
2. Texas Instruments, *TL07xx Low-Noise, FET-Input Operational
   Amplifiers*, SLOS080W (revised July 2025) — Wien and
   phase-shift amplifier.
3. Paul Horowitz and Winfield Hill, *The Art of Electronics*,
   3rd edition (2015) — oscillators, crystal circuits and PLLs
   at full depth.
4. Texas Instruments, *SN74HCU04 Hex Inverters* (unbuffered),
   SCLS079E (revised March 2004) — the Pierce amplifier.
5. Texas Instruments, *CD4046B CMOS Micropower Phase-Locked
   Loop*, SCHS043B (revised July 2003), still Active.
6. Ron Mancini and Richard Palmer, *Sine-Wave Oscillator*, Texas
   Instruments SLOA060 (March 2001) — Wien bridge gain/limiting
   measured, including the lamp and JFET-AGC examples.
