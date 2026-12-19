# Chapter 5 — Oscillators

Status: skeleton — approved for drafting 2026-12-19; text not yet
written.

## Purpose

An amplifier with the right feedback stops copying its input and
starts singing on its own. This chapter is about that boundary:
how oscillation starts, what sets the frequency, what limits the
amplitude, and how the many oscillator topologies differ.

Chapter 11 later applies a few of these circuits to digital
clocks. This chapter explains the species; Chapter 11 puts selected
species to work.

## Prerequisites

- Chapter 2: thresholds, Schmitt triggers and regeneration
- Chapter 3: transistor switching and current sources
- Chapter 4: gain, bias, feedback and the linear region

## Theory to write

### Why oscillation happens

- Positive feedback, loop gain and phase: the Barkhausen
  conditions in bench language.
- Startup from noise, amplitude limiting, and why a real
  oscillator neither dies away nor grows forever.
- Frequency stability, Q, supply pushing, temperature drift and
  the fridge-light problem of probing the circuit you are trying
  to measure.

### Relaxation oscillators

- Two-transistor astable multivibrator: the classic cross-coupled
  pair, timing capacitors and LED-flasher arithmetic.
- Schmitt-trigger RC oscillator.
- The 555 as an honorary oscillator, with the deep treatment left
  to Chapter 11.
- Ring oscillators: an odd number of inverters and a propagation
  delay, tying back to Chapter 2 and forward to Chapter 9's
  carry-chain race.

### RC sine oscillators

- Phase-shift oscillator.
- Wien-bridge oscillator and amplitude stabilisation.
- Why sine oscillators are amplifiers first and oscillators second.

### LC oscillators

- Tank circuits, resonance and Q.
- Colpitts, Hartley, Clapp and Armstrong/tickler topologies:
  one gallery, drawn consistently, with the feedback path marked.
- Where each topology is used and what spoils it.

### Crystal oscillators

- The crystal as a very high-Q resonator; series and parallel
  resonance in plain language.
- Pierce oscillator, load capacitance and drive level, coordinated
  with Chapter 11 so the circuit is taught once and applied there.
- Overtone operation, TCXOs and oven-controlled oscillators as a
  recognition box.

### Controlled oscillators

- Voltage-controlled oscillators and varactor tuning.
- Phase-locked loops as systems: phase detector, loop filter, VCO
  and divider, without pretending one section makes a PLL designer.

## Bench builds to write

- Two-transistor astable driving LEDs, with period measured against
  the RC arithmetic.
- One RC sine oscillator measured for frequency, amplitude and
  distortion by eye and ear.
- One LC or crystal oscillator build if it can be made reliable
  from commodity parts; otherwise a measured author's-bench example
  with the failure modes stated honestly.

## Gotchas to cover

- Oscillators that will not start, and oscillators that start on
  the wrong mode.
- Layout, supply decoupling and ground leads as components.
- Amplitude limiting by clipping: square waves wearing a sine
  oscillator's clothes.
- Crystal drive level and load capacitance; probing the oscillator
  pins changes the answer.

## Figures to draw

- Feedback loop diagram with gain and phase marked.
- Astable, Schmitt RC and ring oscillator schematics.
- Phase-shift and Wien-bridge schematics.
- LC topology gallery: Colpitts, Hartley, Clapp, Armstrong.
- Pierce oscillator with load capacitors marked.

## References

To be added during drafting, manufacturer application notes and
standard texts first.
