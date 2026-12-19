# Chapter 4 — Audio amplifiers

Status: skeleton — approved for drafting 2026-12-19; text not yet
written.

## Purpose

Chapter 1 taught us to slam a transistor fully on or fully off and
to avoid the region in between. This chapter deliberately lives
there.

An amplifier biases a transistor part-way on, so a small change at
the input becomes a larger copy at the output. Audio is the
friendliest place to learn it: the signal is slow, the result can
be heard, and distortion announces itself without an instrument.

## Prerequisites

- Chapter 1: transistor regions, gain, saturation and heat
- Chapter 3: followers, current boosters and constant-current
  circuits
- The diode and p-n junction material at the front of Chapter 1

## Theory to write

### I–V curves and the load line

- BJT output curves: collector current against collector-emitter
  voltage for stepped base current.
- MOSFET output curves: drain current against drain-source voltage
  for stepped gate voltage.
- Cutoff, saturation and the active/linear region on the curves,
  not just in words.
- The load line and quiescent point: choosing where the transistor
  idles, and how far the signal can swing before clipping.

### Gain stages

- Common-emitter and common-source voltage amplifiers: biasing,
  gain, input and output impedance, coupling and bypass capacitors.
- Emitter and source followers as impedance transformers.
- Differential pairs as the doorway to the op-amp, without turning
  this into an op-amp chapter.
- Feedback in plain language: trading gain for predictability.

### Output stages and amplifier classes

Classes are named by how long each output device conducts during
one cycle of the waveform:

- **Class A** — conducts for the whole cycle. Simple, linear,
  hot and inefficient.
- **Class B** — each device conducts for half the cycle.
  Efficient, with crossover distortion at the hand-over.
- **Class AB** — a small standing bias keeps both devices slightly
  on. The practical audio compromise.
- **Class C** — conducts in short pulses into a tuned load.
  Efficient for RF carriers; not an audio amplifier.
- **Class D** — output devices switch fully on and off under pulse
  width modulation, and a filter reconstructs the audio. The
  transistor-as-switch story from Chapter 1, running fast.
- Classes E, F, G and H: a short recognition box only, unless RF
  power amplification earns more room later.

For each class: conduction angle, bias point on the load line,
typical efficiency, distortion mechanism, and where it is actually
used. A waveform strip showing conduction angle belongs here.

## Bench build to write

A small headphone or loudspeaker amplifier that can be built,
biased, measured and listened to. The author's TL071-plus-bipolar
Class AB tin amplifier is the bench example; the reader build must
stand on its own from commodity parts.

Measurements: quiescent current, gain, clipping point, supply
current, heat, and what crossover distortion sounds like when the
bias is deliberately removed.

## Gotchas to cover

- Bias that drifts with temperature; thermal runaway.
- Oscillation in a circuit that was supposed to amplify.
- Power-supply rejection, grounding and hum.
- Speaker loads are not resistors; headline watts are not watts.
- Class D output filters and why the switching waveform must not
  reach the speaker — or the radio next door.

## Figures to draw

- Diode, BJT and MOSFET I–V curve families in one consistent style.
- Load lines with Class A, B, AB and C bias points.
- Conduction-angle waveform strip.
- Gain stage, follower, complementary output stage and Class D
  block/schematic figures.

## References

To be added during drafting, manufacturer datasheets and standard
texts first.
