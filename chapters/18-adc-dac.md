# Chapter 18 — Analog-to-digital and digital-to-analog conversion

Status: draft

## Purpose

Every chapter so far has lived on one side of a border. Logic
chapters dealt in numbers; amplifier chapters dealt in volts that
vary smoothly. This chapter is the border crossing, in both
directions: an **analog-to-digital converter** (ADC) turns a
voltage into a number, and a **digital-to-analog converter** (DAC)
turns a number back into a voltage.

Chapter 14 already used the ATmega328P's ADC and noted the DAC
that isn't there. Chapter 17's DE0-Nano carries an 8-channel
12-bit ADC chip (ADC128S022) we never touched. Now we take the
converters themselves apart — and because no converter works
alone, the chapter starts with the circuit that guards the
border: the operational amplifier, finally given the full
treatment Chapter 4 promised when it showed you the differential
pair and called it the doorway.

## Prerequisites

- Chapter 1: diodes, including the photodiode
- Chapter 3: drivers, PWM defined, why pin current is budgeted
- Chapter 4: differential pairs, feedback, the TL071 on the
  author's bench
- Chapter 8: binary weights — an adder's place values become a
  DAC's
- Chapter 14: the ATmega ADC, GPIO, I²C and SPI

## You will need

- Arduino Nano (Chapter 14) and a 10 kΩ potentiometer
- MCP6002 dual op-amp, DIP-8 (below), 100 nF decoupling capacitor
- Resistors: 10 kΩ and 20 kΩ (several), 100 kΩ, 1 MΩ, 27 kΩ,
  13 kΩ, 1 kΩ, 470 Ω; capacitors 100 nF, 200 nF (or two 100 nF),
  100 pF, 1 µF; an LED
- A photodiode (any visible-light type) for the transimpedance
  build
- Multimeter; oscilloscope (Appendix F) helps but is not required

## The op-amp: the analog front door

Chapter 4 built the idea from transistors: a differential pair
with a tail current source, a current-mirror load, a follower
output, a compensation capacitor. Package that with supporting
cast and you have an **operational amplifier** — op-amp — drawn as
a triangle with two inputs and one output. The name is a fossil
from analog computers, where these blocks performed mathematical
operations; the block outlived the computer.

Two rules run everything in this section. They are approximations,
and the rest of the section is about where they bend:

1. **With negative feedback, the op-amp drives its output until
   the two inputs are (nearly) equal.** The input difference is
   the error signal; enormous open-loop gain means a tiny error
   suffices.
2. **The inputs draw (nearly) no current.** Whatever current a
   feedback network carries arrives through resistors, not into
   the input pins.

From those two, every standard configuration falls out with
Ohm's law and Chapter 4's feedback arithmetic. Figure 1 is the
working set.

![Four op-amp configurations](../images/ch18-adc-opamp-configs.svg)

**Buffer (voltage follower).** Output tied straight back to the
inverting input, so rule 1 forces OUT = IN. Gain of one sounds
useless until you ask about impedance: the input draws almost no
current (high impedance in), the output holds its voltage while
supplying milliamps (low impedance out). That is exactly what an
ADC input wants to see, for reasons the sampling section makes
concrete. It is also what a DAC output wants before it drives a
load.

**Non-inverting amplifier.** The input drives the + pin; a divider
Rf/R1 samples the output back to the − pin. Rule 1 sets the −
pin equal to IN, so the divider current is IN/R1 and the output
is that current through Rf+R1: gain = 1 + Rf/R1. Worked: a sensor
that swings 0–0.4 V into an ADC that wants 0–4 V needs gain 10,
so R1 = 10 kΩ and Rf = 90 kΩ (91 kΩ is the standard value;
gain 10.1, close enough to calibrate in software).

**Inverting amplifier.** The + pin is grounded, so rule 1 holds
the − pin at ground potential while current flows through it —
a **virtual earth**. Input current IN/Rin has nowhere to go but
through Rf (rule 2), so OUT = −IN × Rf/Rin. The minus sign is
real: this configuration inverts, which matters for audio and
not at all for a sensor you calibrate. Its input impedance is
Rin, not the op-amp's — the price of the topology.

**Differential amplifier** (recognition): two input resistors, a
matched divider on the + side, output proportional to the
difference. Resistor matching sets how well common signals
cancel; Chapter 4's hum-rejection story in resistor form. Buy
the matched network or the instrumentation amplifier chip
(a precision differential amp in one package) when
the difference is small and the common signal is large.

### Comparator versus op-amp

Remove the feedback and rule 1 has nothing to work with: any
input difference, however small, slams the output to one rail or
the other. That is a **comparator** — a one-bit ADC, and the
decision element inside flash and SAR converters. An op-amp *can*
be used as a comparator, and Figure 1's fourth panel does, but
know the trade: op-amps are compensated for stability in
feedback, so they slew slowly out of saturation and some dislike
large input differences. Dedicated comparators (LM393 and kin)
are faster and often have open-collector outputs for logic
levels. For a light-switch threshold, either serves.

The panel adds **hysteresis**: a large resistor Rhys feeds a
little of the output back to the + input, so the trip point
depends on which way you arrived. With a 10 kΩ/10 kΩ divider
setting 2.5 V and Rhys = 100 kΩ, the thresholds sit near
2.62 V rising and 2.38 V falling (output swinging 0–5 V) —
about a quarter volt of "make up your mind," the same Schmitt
idea as Chapter 2's gate, built from an op-amp. Without it, a
slow input near threshold chatters.

### The reality: rails, slew, offset

The ideal rules assume the output can go anywhere. It cannot:

- **Output swing.** "Rail-to-rail" is a datasheet claim, not a
  law. The MCP6002 (below) gets within about 25 mV of either
  rail into 10 kΩ, typical. The LM358, the classic single-supply part,
  reaches ground happily but stops about 1.5 V short of the
  positive rail — on 5 V it tops out near 3.5 V, so as an ADC
  buffer it can never report full scale, and as a comparator its
  3.5 V high leaves poor noise margin against 5 V logic thresholds. The TL071 from Chapter 4 needs
  volts of input headroom at the negative rail and output
  headroom at both rails and a supply of at
  least about 10 V total in its classic form: a fine audio
  op-amp on ±15 V, the wrong part for single-5 V ground-referenced
  work.
- **Input common-mode range** is the matching trap at the input:
  the range both inputs may occupy while the part still behaves.
  LM358 includes ground, stops 1.5 V below the top rail. TL071
  includes the top rail, stops volts above the bottom.
  MCP6002 is rail-to-rail in and out. Read this line of the
  datasheet before the gain-bandwidth headline.
- **Slew rate** caps how fast the output can move, in V/µs,
  regardless of small-signal bandwidth. MCP6002: 0.6 V/µs
  typical. LM358: 0.3 V/µs. TL071: about 13–20 V/µs depending
  on revision — the datasheet and product page disagree, which
  is itself the lesson: quote the document you checked.
- **Gain-bandwidth product** (GBW) says gain × bandwidth is
  roughly constant: a 1 MHz part (MCP6002) gives gain 10 to
  about 100 kHz, gain 100 to about 10 kHz. Plenty for sensors,
  a real limit for audio at high gain.
- **Input offset voltage** is the input difference the part
  *thinks* it sees with inputs shorted: millivolts, multiplied
  by your gain. MCP6002 guarantees ±4.5 mV maximum; LM358
  ±7 mV; TL071C ±10 mV. At gain 100 that is 0.45–1.0 V, depending on the part,
  of output error from a "perfect" amplifier. Precision costs
  money precisely here.

### Choosing the part

Checked at DigiKey Canada on 2026-12-20 (prices and stock move):

| Part | Supply | In/out to rails? | GBW | Offset max | DigiKey CA |
| --- | --- | --- | --- | --- | --- |
| **MCP6002** (dual, CMOS) | 1.8–6.0 V | Yes / yes | 1 MHz | ±4.5 mV | $0.72, in stock |
| LM358 (dual, bipolar) | 3–30 V | Ground only / no | 0.7 MHz | ±7 mV | $0.53, DIP out of stock that day |
| TL071 (single, JFET) | ~10–30 V classic | Top only / no | 3 MHz | ±10 mV (C) | $0.82, 3,244 in stock |

This chapter builds with the **MCP6002**: rail-to-rail on a
single 5 V rail is what converter front ends want, it is cheap,
and it is buyable in DIP-8. Respect its 6.0 V maximum supply —
no headroom over four fresh alkalines. The LM358 remains a fine
comparator and motor-drive part where its 3.5 V ceiling does not
matter. The TL071 stays where Chapter 4 put it: audio, on split
rails.

### Transimpedance amplifier: current in, volts out

Some sensors do not produce a voltage; they produce a current.
Chapter 1's photodiode is the type specimen: light frees charge
carriers, and the diode passes a current proportional to
illumination — microamps in room light, nanoamps in the dark,
with almost no voltage across it if you hold it at zero bias.

The **transimpedance amplifier** (TIA) is the inverting
configuration with the input resistor replaced by the sensor.
The virtual earth holds the photodiode at zero volts (so its
dark current — the current it passes unlit — stays minimal; its junction capacitance is near maximum at zero bias, which the feedback capacitor below must tame), every nanoamp of
photocurrent flows through Rf, and:

```text
Vout = Iphoto × Rf
```

Worked: Rf = 100 kΩ turns 10 µA of photocurrent into 1.0 V —
a comfortable ADC signal. A dimmer scene at 100 nA gives 10 mV,
where offset voltage starts to matter; raise Rf to 10 MΩ and
the same 100 nA gives 1 V, at the price of bandwidth and noise.
Gain here is measured in ohms — trans-impedance — and choosing
Rf is choosing where your light range lands on the ADC's scale.

The small capacitor Cf across Rf is not decoration. The
photodiode's junction capacitance (Chapter 1 again) at the
virtual-earth node adds phase shift in the feedback loop, and
without Cf many TIAs oscillate or ring. Cf = 100 pF across
100 kΩ also sets a clean low-pass corner near
1/(2π·100 kΩ·100 pF) ≈ 16 kHz. Rule of thumb: if your TIA
output looks furry on the scope, Cf is too small; if it is
sluggish, Cf is too big. Current-output DACs, below, ask for
exactly this circuit with the DAC in the photodiode's place.

### Filter circuits: deciding what reaches the converter

A filter is a frequency-dependent divider, and the op-amp
versions buy a stiff output that drives the next stage without
the RC network's values shifting under load. (The inverting
forms still load the source through Rin; buffer first if the
source is delicate.) One single-supply warning covers both
inverting panels: they invert around the + input's voltage, so
with + grounded a positive sensor signal tries to go below
ground and clips. Bias + at mid-rail — a **virtual ground** —
whenever the signal is ground-referenced on one 5 V rail, and
subtract the bias in software or with the ADC's differential
input. Figure 2 collects
the working set; all are single-pole (6 dB/octave) unless noted.

![Transimpedance amp and active filters](../images/ch18-adc-tia-filters.svg)

**Active low-pass.** The inverting amp with Cf across Rf: at DC
the gain is −Rf/Rin; above fc, the corner frequency, = 1/(2π·Rf·Cf) the capacitor
progressively shorts the feedback and gain falls. Rf = 100 kΩ,
Cf = 100 nF gives fc ≈ 16 Hz — a sensor smoother. Rf = 10 kΩ,
Cf = 10 nF gives fc ≈ 1.6 kHz — an audio anti-alias or
reconstruction stage. This one circuit, placed before an ADC
and after a DAC, is half the practical content of the sampling
section.

**Active high-pass.** Swap the capacitor to the input: Cin in
series, Rin to the virtual earth. DC is blocked outright;
above fc = 1/(2π·Rin·Cin) gain is −Rf/Rin. Rin = 10 kΩ,
Cin = 1 µF gives fc ≈ 16 Hz — AC coupling that strips sensor
drift and DC offset while passing the signal. Remember the
output centres on the + input's voltage, so the virtual-ground
bias above is what keeps both half-cycles inside the rail.

**Notch filter.** Sometimes one frequency is the enemy: 60 Hz
mains hum in Canada, picked up by every long lead. The passive
**twin-T** network — R, R with 2C to ground; C, C with R/2 to
ground — cancels exactly at its notch frequency f0 = 1/(2πRC) and passes
everything else, at the price of a gentle slope and component
matching. For 60 Hz: C = 100 nF wants R ≈ 26.5 kΩ (27 kΩ
standard lands near 59 Hz; trim or accept). Buffer it with the
op-amp so the next stage's load does not spoil the null. A
notch is a scalpel, not a wall: it removes hum at 60 Hz and
leaves 120 Hz harmonics for the low-pass to handle.

**Sallen-Key** (recognition): two RC sections into a
non-inverting amp, giving a two-pole (12 dB/octave) low- or
high-pass with gain set by the feedback divider and Q — the
sharpness of the corner — set by component ratios and gain. It is the
standard upgrade when one pole is not steep enough, which for
anti-alias duty it often is not. The design tables are in every
manufacturer's filter handbook; the topology is worth
recognising on sight.

Filters before the ADC are **anti-alias** filters; filters
after the DAC are **reconstruction** filters. Same circuits,
opposite directions, one theorem underneath — next section.

## Sampling: the theorem and the trap

An ADC does not measure a waveform; it measures instants. The
**sample rate** fs is how many instants per second. Between
samples, the signal does whatever it wants, unwitnessed.

The **Nyquist–Shannon sampling theorem** states the bargain:
sample faster than twice the highest frequency present, and the
samples determine the waveform exactly. Sample slower, and high
frequencies **alias** — they impersonate lower frequencies, and
no processing afterwards can tell the impostor from a real
signal. Figure 3 shows both: a 3 Hz sine sampled at 20 Hz is
faithful; sampled at 4 Hz the very same samples describe a
1 Hz sine that was never there. Wagon wheels rolling backwards
on film are aliasing you have already seen.

![Sampling and aliasing](../images/ch18-adc-sampling-aliasing.svg)

Practical consequences, in order of how often they bite:

1. **Filter before you sample.** The anti-alias low-pass must
   remove everything above fs/2 *before* the ADC, because after
   sampling the impostors are indistinguishable. A single RC
   pole is a gentle slope, so real designs sample much faster
   than twice the signal and let the filter roll off in the
   gap: audio at 44.1 kHz for 20 kHz signals is the famous
   compromise; sensor work sampling at 100 Hz for a 1 Hz signal
   is the comfortable one.
2. **The reference is the ruler.** An ADC reports
   code ≈ 2^N × Vin/Vref, saturating at 2^N − 1. If Vref is the 5 V rail, rail noise
   and sag become measurement error — Chapter 14's warning. A
   stable reference (the ATmega's internal 1.1 V, or an external
   reference chip) trades range for honesty.
3. **Resolution is not accuracy.** **Resolution** N bits sets
   the step size, one **LSB** (least significant bit):
   5 V/1024 ≈ 4.9 mV for the ATmega. **Quantization** — rounding
   each sample to the nearest step — bounds the error at
   ±½ LSB, giving an ideal full-scale-sine signal-to-noise ceiling near
   6.02N + 1.76 dB: about 62 dB at 10 bits, 98 dB at 16.
   **Accuracy** is worse than resolution: the ATmega guarantees
   ±2 LSB absolute accuracy, so the last bit or two is weather,
   not climate. Averaging many samples buys back real bits when
   the noise is random and the signal is slow — oversampling,
   the sigma-delta trick done in software.

### Sample-and-hold, and why source impedance matters

Inside most ADCs, a switch connects the input to a small
capacitor — 14 pF on the ATmega — for a brief **acquisition**
window, then disconnects and converts the held charge. That
capacitor must charge to the input voltage through whatever
resistance drives it, in microseconds. Microchip's guidance:
keep source impedance under about 10 kΩ, or the capacitor
arrives undercharged and the reading sags toward the previous
channel's voltage. A 100 kΩ potentiometer at mid-travel presents
25 kΩ — borderline. The fixes are this chapter's cast: buffer
the source with an op-amp, or hang a capacitor (10–100 nF) on
the ADC pin as a charge reservoir for slow signals, accepting
that it also low-passes the input — which, per the anti-alias
rule, you wanted anyway.

### Four architectures

![ADC architectures](../images/ch18-adc-adc-architectures.svg)

- **Flash**: 2^N − 1 comparators against a resistor ladder, all
  deciding at once. Fastest possible — oscilloscope front ends,
  gigasamples — and the comparator count doubles per bit, so
  resolution stays modest and power stays rude.
- **SAR** (successive approximation): a DAC inside the ADC
  binary-searches the input, one bit per step, N steps per
  conversion. The microcontroller default: the ATmega's 10-bit
  SAR converts in 13 ADC clocks, about 104 µs at Arduino's
  125 kHz ADC clock, roughly 9,600 samples a second at full
  resolution. Chapter 8's binary weights, searching.
- **Sigma-delta (ΔΣ)**: a one-bit converter sampling at
  megahertz, with feedback shaping quantization noise out of
  the band of interest, then digital filtering and decimation —
  filtering then keeping every Mth sample — down to a slow, very precise result. 16–24 bits at tens to
  thousands of samples a second: weigh scales, audio, precision
  sensors. The anti-alias filter gets easy because the
  oversampling ratio is enormous.
- **Dual-slope**: integrate the input for a fixed time, then
  time how long a reference takes to discharge it back. Slow,
  and beautifully immune to component drift — the classic
  bench-multimeter converter, where accuracy per dollar is the
  whole game.

### External converters: when the built-in one is not enough

Two buyable step-ups, checked 2026-12-20:

| Part | What | Interface | DigiKey CA | Catch |
| --- | --- | --- | --- | --- |
| MCP3008 | 10-bit SAR, 8 channels, 200k samples/s at 5 V | SPI | $5.01, in stock, DIP-16 | No more resolution than the ATmega; you buy channels, speed, external reference |
| ADS1115 | 16-bit ΔΣ, 4 channels, programmable-gain amplifier (PGA), 8–860 samples/s | I²C | $14.36, in stock, surface-mount only | No DIP — breakout board; inputs must never exceed supply + 0.3 V whatever the PGA range claims |

The DE0-Nano's ADC128S022 (12-bit, SPI) is the same lesson on
the FPGA side: converters live wherever the analog signal is,
and speak the buses of Chapter 14.

## DACs: numbers back into volts

### R-2R ladder: the buildable DAC

Binary weights again. An **R-2R ladder** uses only two resistor
values: series R between nodes, 2R legs from each node to a
bit (0 V or 5 V), 2R termination to ground at the far end.
Each bit's contribution halves as you move away from the output
end, because each node looks back into a resistance of exactly
R — the ladder's quiet piece of arithmetic — so:

```text
Vout = Vref × code / 2^N        (4-bit: 5 V × code/16)
```

![R-2R ladder DAC](../images/ch18-adc-r2r-ladder.svg)

With R = 10 kΩ the ladder's output impedance is 10 kΩ, the
step is 5/16 ≈ 313 mV, and a GPIO pin driving a leg supplies
at most about 5 V/20 kΩ = 250 µA — nothing, by Chapter 14's
budget. Resistor *matching* sets accuracy: 1% resistors give a
clean 4-bit ladder and a visibly imperfect 8-bit one, which is
why integrated DACs laser-trim their ladders. Buffer the output
with the op-amp before driving anything hungrier than a
multimeter.

### PWM DAC: the one you already own

Chapter 3 defined PWM; Chapter 14's `analogWrite` is an 8-bit
PWM output looking for a filter. Average a 0–5 V square wave
with an RC low-pass and the average is the DAC output:
duty × 5 V. The trade is ripple against settling: 10 kΩ and
1 µF (fc ≈ 16 Hz) still leaves roughly a quarter-volt of
ripple at 50% duty from the Nano's ~490 Hz PWM, and settles in
about 50 ms. More capacitance or a higher PWM frequency is the
honest cure. Raise the PWM frequency (Chapter 14's timers) or
add the active low-pass from Figure 2 and both improve. This is
a legitimate DAC for LED brightness, fan speed and bias
voltages; it is not one for audio.

### Sigma-delta and current-output DACs

The mirror of the ΔΣ ADC: a high-rate one-bit stream whose
local average is the signal, smoothed by the reconstruction
filter. Most audio DACs and many microcontroller "DACs" work
this way — resolution traded for speed in the opposite
direction.

Many precision DACs output **current**, not voltage — an R-2R
ladder steering current into a virtual earth. The cure is the
transimpedance amp from Figure 2 with the DAC where the
photodiode was: Vout = −Iout × Rf. Recognising that circuit in
a datasheet's typical-application figure is worth more than
memorising any one part.

A buyable voltage-output example: **MCP4725**, 12-bit, I²C,
$2.04 at DigiKey Canada when checked, SOT-23 only (breakout
board again). Its reference is its supply pin, so supply noise
walks straight to the output — the reference lesson, third time
around — and its EEPROM remembers the code across power cycles,
which is either a feature or a surprise depending on whether
you read that far.

## Bench builds

Power everything from the Nano's 5 V rail. MCP6002 pin 8 to
+5 V, pin 4 to GND, 100 nF across the supply at the chip.
Half A is pins 1–3 (out, −, +), half B pins 5–7 (+, −, out).

### Build 1 — Buffer and comparator: trust, then verify

Wire half A as the Figure 1 buffer. Feed IN from the
potentiometer wiper, OUT to A0, and print `analogRead(A0)`
while also metering the wiper directly. They agree — the buffer
is invisible, which is the point. Now connect a
1 kΩ resistor from OUT to ground: the buffer holds its voltage
and supplies the milliamps itself. Move that load to the wiper
instead and the wiper voltage sags — the source, not the buffer,
is the weak link. That contrast is impedance, made visible.

Rewire half B as the comparator (OUT to an LED through
470 Ω, or to the multimeter) with hysteresis (10 kΩ/10 kΩ
divider, Rhys = 100 kΩ, IN to the − input). Sweep the pot
slowly and note the output flips near 2.62 V rising and
2.38 V falling — measure both, compare with the arithmetic.
Remove Rhys and creep through threshold: chatter, cured by
putting it back.

### Build 2 — R-2R DAC from GPIO

Build the R-2R ladder figure: R = 10 kΩ series, 20 kΩ legs
(two 10 kΩ in series if 20 kΩ is not in the box), D0–D3 to
Nano pins D2–D5, ladder output into the buffer, buffer OUT to
the multimeter and A0. Step the code 0–15 in a sketch and
tabulate: expect code × 313 mV, topping out at code 15 =
4.69 V, not 5 V — full scale minus one step is how DACs are
defined. D0 is the least significant bit; wire the pins in
that order or the table scrambles. Then count 0–15 repeatedly
at a few hertz and watch the staircase on the scope; add a
series 10 kΩ and 1 µF to ground after the buffer and watch
the steps round toward a ramp — reconstruction filtering,
live, with the settling-versus-ripple trade from the PWM
section.

### Build 3 — Photodiode TIA into the ADC

Wire Figure 2's TIA: photodiode cathode to the − input, anode
to ground, Rf = 100 kΩ, Cf = 100 pF, + input grounded, OUT to
A0. In room light expect a few hundred millivolts to a volt;
cover the diode and watch it fall toward the offset floor;
shine a phone torch and watch it climb — and clip at the rail
if your Rf is too brave. Log readings while slowly shading the
diode: you have built a light meter whose calibration is one
resistor. Swap Rf to 1 MΩ and repeat in dimmer light; note the
slower response as Cf's corner falls to about 1.6 kHz.

### Build 4 — ADC with anti-alias filter, aliasing on purpose

Potentiometer wiper through 10 kΩ into A0, 1 µF from A0 to
ground (fc ≈ 16 Hz). Sample at 100 Hz in a sketch — Nyquist
50 Hz, filter corner well below it — print the values, and
wiggle the pot fast: the filter rounds your violence into
something the sample rate can honestly report. (The 100 nF
reservoir capacitor from the sample-and-hold section, fc
≈ 159 Hz, would *not* suffice here: a single pole that close
to Nyquist barely attenuates the impostors.) Remove the
capacitor, feed A0 from a second Nano pin toggling at a few
hundred hertz, and watch the sampled values invent a slow
beat that is not in the signal. That beat is aliasing, and
the filter — sized against the sample rate, not by habit —
was the cure. Put it back.

## Gotchas

- **LM358 as a 5 V buffer** silently caps your ADC at about
  3.5 V of a 5 V scale. Rail-to-rail is a specification, not a
  vibe.
- **TL071 on a single 5 V rail** may not function at all, and
  certainly not near ground. Split rails or a different part.
- **MCP6002 above 6 V** is out of specification, however
  innocent four AA cells look.
- **No decoupling capacitor** at the op-amp: oscillation that
  looks like noise, cured by 100 nF at the pins.
- **Virtual earth is not ground.** Current flows into it;
  shorting it to ground breaks the circuit's arithmetic.
- **ADC input above Vref** does not damage most parts
  immediately — it reports full scale and lies. Above the
  supply by more than a diode drop, it damages. Clamp with
  Chapter 3's protection recipe when the source can misbehave.
- **Averaging hides aliasing, it does not cure it.** Filter in
  analog, then sample, then average.
- **R-2R with 5% resistors** at 8 bits: monotonicity — output rising at every code step — itself
  can fail. Match matters more than absolute value.

## Summary

- The op-amp is Chapter 4's differential pair with supporting
  cast; two ideal rules plus feedback derive buffer,
  non-inverting, inverting and differential configurations.
- Rails, common-mode range, slew, GBW and offset are where
  ideal meets datasheet; MCP6002 for single-5 V converter work,
  LM358 where its ceiling is harmless, TL071 on split rails.
- Transimpedance amps turn sensor current into volts;
  active low/high-pass and twin-T notch filters decide what
  frequency content reaches the converter.
- Sampling faster than twice the highest frequency, after an
  anti-alias filter, or aliases impersonate real signals.
- Resolution, quantization and accuracy are three different
  numbers; the reference is the ruler for all of them.
- Flash, SAR, sigma-delta and dual-slope trade speed against
  resolution; the ATmega's SAR is the worked example.
- R-2R ladders, filtered PWM and sigma-delta turn numbers back
  into volts; current-output DACs ask for a TIA.
- Every converter wants a buffer, a filter and a stable
  reference. The op-amp section was the converter section.

## Extensions

- Build the Sallen-Key two-pole low-pass and measure its
  steeper rolloff against Build 4's single pole.
- Oversample the ATmega ADC 16× and average: verify the
  noise floor falls by roughly two bits' worth.
- Drive the R-2R ladder from the FPGA board's GPIO headers
  (Chapter 17) with a Verilog counter: a DAC whose code is
  fabric.
- Read the DE0-Nano's ADC128S022 over SPI from the Nano:
  12 bits, eight channels, one bus you already speak.
- Make the twin-T notch adjustable and null your bench's
  actual hum peak on the scope.

## References

- Texas Instruments, TL07xx datasheet SLOS080W (rev. Jul 2025)
  — supply range, common-mode, slew; note the product page's
  differing slew headline.
- Texas Instruments, LM358 family datasheet SLOS068AB
  (rev. Oct 2024) — common-mode includes ground, output stops
  ~1.5 V below the positive rail.
- Microchip, MCP6001/2/4 datasheet DS20001733L — 1.8–6.0 V,
  rail-to-rail in/out, ±4.5 mV offset maximum.
- Microchip, ATmega48A–328/P datasheet — ADC: 10-bit SAR,
  ±2 LSB absolute accuracy, 14 pF sample-and-hold, source
  impedance guidance, reference options.
- Texas Instruments, ADS1113/4/5 datasheet SBAS444E;
  Microchip, MCP3004/3008 datasheet DS21295D; Microchip,
  MCP4725 datasheet DS20002039E/F.
- DigiKey Canada listings checked 2026-12-20: MCP6002-I/P,
  LM358P, TL071CP, MCP3008-I/P, ADS1115IDGST,
  MCP4725A0T-E/CH — prices and stock in the tables are that
  day's, and will move.
- Horowitz & Hill, *The Art of Electronics* (Appendix D) —
  op-amp configurations, filters and converters at full depth.
- Chapter 1 for the photodiode, Chapter 4 for the differential
  pair and feedback, Chapter 14 for the ATmega ADC in situ.
