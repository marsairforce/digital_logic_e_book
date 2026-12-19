# Chapter 4 — Audio amplifiers

Status: draft

## Purpose

Chapter 1 taught us to slam a transistor fully on or fully off and
to avoid the region in between, because in between is where the heat
is. This chapter deliberately lives there.

An amplifier biases a transistor part-way on — idling, like a car
engine at a red light — so that a small wiggle at the input becomes
a larger copy at the output. Audio is the friendliest place to learn
it: the signal is slow, the result can be heard, and distortion
announces itself without an instrument. Your ears are the first
oscilloscope you own, and for this chapter they are a good one.

Everything here is built from Chapter 3 ingredients: followers,
current sources, the Sziklai pair. The new ideas are only three:
where to idle the transistor, how to trade gain for predictability
(feedback), and how long each output device should conduct (the
amplifier classes). The KiCad sources for the schematics live in
`schematics/` (`ch04-amp-*.kicad_sch`), as usual.

## Prerequisites

- Chapter 1: transistor regions, gain, saturation, heat, and the
  diode material at the front of the chapter
- Chapter 3: followers and current boosters (Recipe 4), constant
  current sources (Recipe 5)

## You will need

- A 12 V supply for the gain-stage experiments; ±9 V (two 9 V
  batteries in series, centre tap as ground, works beautifully) for
  the output stage; 9 V for the bench amplifier
- 2N3904 and 2N3906 transistors, a few of each; 1N4148 diodes
- An LM386N-3 audio amplifier IC (8-pin DIP) for the bench build
- Resistors and capacitors as drawn; a 10 kΩ potentiometer
- A small 8 Ω loudspeaker and a pair of 64 Ω headphones you do not
  mind experimenting on
- A signal source: phone or computer headphone output, turned well
  down, or a function generator if you have one
- A multimeter; an oscilloscope if you have one (Appendix F)

## Living in the middle: curves, load line, Q point

A switch has two states and the datasheet gives you two numbers.
An amplifier lives everywhere in between, so we need the map of
"in between": the **output curves**. For a BJT, plot collector
current against collector-emitter voltage, one curve per base
current. For a MOSFET, drain current against drain-source voltage,
one curve per gate voltage.

![BJT and MOSFET output curve families with a load line and Q point](../images/ch04-amp-iv-curves.svg)

Read the BJT panel first. Each curve rises steeply, then flattens:
once Vce is past a few tenths of a volt, collector current is set
almost entirely by base current, Ic ≈ β × Ib, and barely cares
about Vce. That flat country is the **active region**, and it is
where amplifiers live. The steep wall at the left is **saturation**
(the switch's "on"), and the bottom axis, Ib = 0, is **cutoff**
(the switch's "off"). Chapter 1's two states are the edges of this
map; the amplifier works the middle.

The MOSFET panel has the same geography with the names swapped,
which has confused generations of students, so say it plainly: a
MOSFET's flat region is called **saturation** (the current has
saturated — more Vds does not bring more current), and its steep
left-hand region is the **linear** or triode region, where it
behaves like a resistor. A BJT amplifier and a MOSFET amplifier
both idle in the flat region; only the label differs. When someone
says "saturate the transistor" about a switch and "bias it in
saturation" about a MOSFET amplifier, they mean opposite corners
of the map.

Now add the circuit. A collector resistor to +12 V constrains the
transistor: every milliamp of collector current drops voltage
across the resistor, so Vce + Ic × (Rc + Re) = 12 V, always. On
the curve map that constraint is a straight line — the **load
line** — from (12 V, 0 mA) at cutoff to (0 V, 2.1 mA) at
saturation for the 5.7 kΩ total drawn. The transistor must sit
somewhere on that line, and where it sits with no signal is the
**quiescent point**, the Q point: its idle. Biasing is choosing
the Q point. Put it in the middle of the active region and the
signal can swing up and down the load line, crossing curve after
curve, before it falls off either edge into clipping.

That picture is the whole chapter in one drawing. Gain is how far
along the load line a given input wiggle moves you. Clipping is
running out of load line. The amplifier classes, later, are just
different choices of where on the load line to idle — including,
for Class B, right at the cutoff end.

One more number from the curves. In the active region a BJT's
collector current responds to base-emitter voltage exponentially
(it is a diode junction, Chapter 1), and the slope is the
**transconductance**, gm = Ic / VT, where VT ≈ 25 mV at room
temperature. At Ic = 1.4 mA, gm ≈ 54 mS: one millivolt more on the
base, 54 µA more collector current. Equivalently the emitter looks
like a small resistance re = 1/gm = 25 mV / Ic ≈ 18 Ω. That 18 Ω
will set the gain of our first stage, and it is not a component
you can buy — it comes free with the physics, and it moves with
current and temperature. Much of amplifier design is arranging
real resistors to swamp it.

## Gain stages

![Common-emitter gain stage and differential pair](../images/ch04-amp-gain-stages.svg)

### The common-emitter stage, with numbers

Left panel: the classic. The base is biased by a divider, 47 kΩ
over 10 kΩ from 12 V, putting the base at 12 × 10/57 ≈ 2.1 V.
The emitter sits one diode drop below, ≈1.4 V, across 220 Ω +
820 Ω = 1.04 kΩ, so the emitter — and roughly the collector —
current is 1.4 V / 1.04 kΩ ≈ 1.4 mA. That is the Q point marked
on the curves. The divider draws 12 V / 57 kΩ ≈ 210 µA, fifteen
times the base current (Ic/β ≈ 14 µA at β = 100), so the base
voltage is set mostly by the resistors, not by the transistor's
mood. That ratio — divider current at least ten times base
current — is the rule that makes bias repeatable from one 2N3904
to the next. Mostly, not exactly: the base current still loads
the divider and pulls the base down by about a tenth of a volt,
so on the bench expect Ic nearer 1.3 mA and Vce around 4.5 V
rather than the first-pass figures. The correction is small
precisely because the divider is stiff; with a megohm divider it
would run the show.

Notice what the emitter resistor does. If the transistor warms up
and tries to conduct more, the emitter voltage rises, Vbe falls,
and the increase is opposed. That is **feedback**, the local,
one-resistor kind, and it is why this stage idles at the same
current on a cold morning and a warm afternoon. Chapter 5 is
about feedback's unruly sibling; here it is the housekeeper.

The signal enters through C1, which blocks DC (the source does
not get to argue about the bias) and passes audio. The wiggle at
the base appears at the emitter, across the unbypassed 220 Ω plus
the transistor's own re ≈ 18 Ω, so the emitter current wiggles by
Vin / 238 Ω, and that current wiggle, flowing in the 4.7 kΩ
collector resistor, makes the output wiggle. Gain ≈ −Rc / (Re +
re) = −4700 / 238 ≈ −20. The minus sign is real: push the base
up, the collector goes down. The stage inverts, which will matter
in Chapter 5. C3 bypasses the 820 Ω for AC — at 100 Hz its
reactance is about 34 Ω, negligible beside 820 Ω — so the 820 Ω
sets the DC bias without eating the AC gain. Split emitter
resistor, part bypassed: a small, deliberate compromise between
gain and stability, and you will see it everywhere.

Input impedance is the divider (47 kΩ ∥ 10 kΩ ≈ 8.2 kΩ) in
parallel with what the base presents, β × 238 Ω ≈ 24 kΩ, for
about 6 kΩ total. C1 into 6 kΩ rolls off below
1/(2π × 6 kΩ × 1 µF) ≈ 26 Hz; C2 into a 10 kΩ load rolls off
below about 16 Hz. Both are under the music, which is the point:
size coupling capacitors so their corner is a decade below the
lowest frequency you care about, then stop thinking about them.

How far can it swing? From the Q point, Vce can fall about 4 V
before saturation, so roughly ±4 V peak at the collector before
clipping, needing about 200 mV peak at the input at a gain of 20.
Feed it more and the tops flatten — first one side, then both,
because the Q point is not perfectly centred. That asymmetry is
diagnostic: symmetric clipping means centred bias, one-sided
clipping means the Q point is off. Your ears hear both as
harshness long before a meter complains.

**Bench test:** build it, power it from 12 V, and measure before
listening: base ≈2.0 V, emitter ≈1.3 V, collector ≈5.9 V (the
divider-loading correction above; a high-β sample sits a little
closer to the first-pass 2.1 / 1.4 / 5.6 V). If those three
numbers are in that neighbourhood, the stage is right. Then feed it
music at low level through C1 and listen at OUT through a
high-impedance headphone or into the bench amplifier below. It
will be quiet and a bit thin — it is a voltage amplifier, not a
power amplifier, and it cannot drive a speaker. That is the next
sections' job.

### The common-source stage

Swap the BJT for a MOSFET and the same drawing works: gate biased
by a divider, source resistor for feedback, drain resistor for
gain. Two differences matter. The gate takes no DC current, so
the divider can be megohms and the input impedance is enormous —
but the threshold voltage of a BS170 spreads from 0.8 V to 3.0 V
(Chapter 3), so a divider that biases one sample at 1 mA may
leave the next nearly off. The source resistor's feedback is not
optional decoration here; it is what makes the bias survivable
across that spread. And MOSFET gm at a milliamp or two is much
smaller than a BJT's — tens of mS is BJT territory; a small MOSFET
might give a few mS — so common-source gain from the same
resistors is lower. MOSFETs win at the output, where current is
the point; BJTs still win at small-signal voltage gain per milliamp.
Real amplifiers use each where it is strong.

### Followers: gain of one, on purpose

The emitter follower of Chapter 3 Recipe 4 is an amplifier with
voltage gain just under 1, and it earns its place by trading
voltage for current: high impedance in, low impedance out. Every
output stage below is a follower or a pair of them. The Sziklai
pair from Recipe 4c reappears there too, wearing its audio hat:
as a complementary feedback pair it makes a follower with one
junction drop instead of the Darlington's two, which is exactly
what a Class AB output stage wants.

### The differential pair: the doorway to the op-amp

Right panel: two transistors, emitters joined, sharing a tail
current source (Recipe 5's circuit, doing honest work). The tail
fixes the *sum* of the two collector currents. Raise IN + and Q1
takes more of the tail; Q2 gets less; Q2's collector voltage
rises. Lower IN + and the reverse. Only the *difference* between
the inputs matters — a wiggle applied to both together (hum
picked up equally on both leads, say) mostly cancels. That
rejection of the common signal is why differential pairs are
everywhere precision matters.

With a 2 mA tail, each side idles at 1 mA, gm ≈ 40 mS, and the
gain from differential input to Q2's collector is about
gm × Rc / 2 ≈ 94; take the output between both collectors and it
is gm × Rc ≈ 188. Add a current-mirror load, a follower output,
and a compensation capacitor and you have built an op-amp — which
is a whole subject of its own, and not this chapter's. The point
here is smaller: the op-amp on your bench is not magic, it is this
pair with supporting cast, and its inputs behave the way they do
because of the circuit above. The author's bench amplifier, below,
uses a TL071 op-amp to drive its output stage; now you know what
is inside the triangle.

### Feedback in plain language

Feedback means returning a sample of the output to the input and
subtracting. If the forward gain is A and the returned fraction
is B, the closed-loop gain is A / (1 + A×B). When A×B is large,
that is ≈ 1/B: the gain is set by the feedback network — two
resistors, stable and boring — and not by the transistor. You
trade raw gain, which is cheap, for predictability, low
distortion, and controlled impedance, which are not. The emitter
resistor above is feedback with B set by 220 Ω against the
collector load. A complete power amplifier wraps feedback around
the whole thing, output back to input, and lets the loop clean up
after every stage inside it — including the crossover distortion
we are about to meet. The one warning, saved for Chapter 5: if
the returned signal arrives with the wrong sign at some frequency,
the amplifier becomes an oscillator. Every amplifier is an
oscillator that has not yet found its frequency; layout and
compensation are how you keep it that way.

## Output stages and amplifier classes

A voltage amplifier makes a bigger copy of the signal. An output
stage makes a *stronger* copy: same voltage, enough current to
move a speaker cone. Classes are named by **conduction angle** —
how much of each waveform cycle each output device conducts for.

![Conduction angle waveforms for Classes A, B, AB, C and D](../images/ch04-amp-conduction-angles.svg)

| Class | Conduction | Idle (Q point) | Best efficiency | Distortion mechanism | Actually used for |
| --- | --- | --- | --- | --- | --- |
| A | 360° | mid-load-line, large standing current | 25% resistive load, 50% with transformer/choke | gentle, mostly even-order; clips softly | small stages, some audiophile power amps, heaters with delusions |
| B | 180° each | at cutoff, zero standing current | π/4 ≈ 78.5% at full swing | crossover notch at hand-over | almost nothing pure; the ideal AB approximates |
| AB | just over 180° | small standing bias | below B, roughly 50–70% practical | small crossover residue, cleaned by feedback | nearly all linear audio power amplifiers |
| C | well under 180° | beyond cutoff | approaches 100% as angle → 0, power → 0 too | total, unless load is tuned | RF transmitters into a resonant tank |
| D | switched | fully on or fully off (Chapter 1) | 100% ideal, >90% practical | filter and dead-time artefacts, not crossover | phones, TVs, subwoofers, most modern audio |

**Class A** is the common-emitter stage grown up: idle in the
middle, conduct always, waste most of the supply as heat even in
silence. Its virtue is that the device never switches off, so
there is no hand-over to get wrong. **Class B** splits the work:
an NPN follower takes the positive half-cycle, a PNP the negative,
each idling at exactly zero current. Efficient — and at the
crossing, neither device is on until the signal exceeds a diode
drop, leaving a dead notch in every cycle: **crossover
distortion**, worst at low volume, exactly where you listen most.
**Class AB** biases both devices slightly on, a few milliamps of
standing current, so the hand-over overlaps and the notch fills
in. That is the practical compromise inside almost every linear
amplifier ever sold, including the LM386 below.

**Class C** conducts in short gulps into a tuned LC load; the
tank rings through the gaps and rebuilds the sine, the way a
pushed swing keeps moving between pushes. Wonderful for an RF
carrier of fixed frequency, useless for music, which refuses to
be one frequency. It belongs to the radio chapters' world, but
you should recognise it: high efficiency figures in transmitter
specs are Class C (or D, E, F) talking.

**Class D** is Chapter 1 with a stopwatch. The output MOSFETs
switch fully on and fully off, hundreds of thousands of times a
second, with pulse width encoding the audio; an LC filter averages
the pulses back into music.

![Class D block diagram](../images/ch04-amp-class-d-block.svg)

A switch dissipates almost nothing in either state (Chapter 1's
6 mW arithmetic), so efficiency above 90% is routine and the
heatsink shrinks or vanishes. The costs are real: the filter must
keep switching energy out of the speaker and out of the radio
next door, dead time between the two switches adds its own
distortion, and the whole thing is an RF noise source that must
be layout-disciplined. The amplifier in a phone is Class D. So,
increasingly, is the one in a living room.

> **Recognition box — Classes E, F, G, H.** E and F are RF
> switching classes that shape the voltage and current waveforms
> so they never overlap, chasing the last percent of efficiency
> in transmitters. G and H are audio tricks that switch or slide
> the supply rails to follow the signal, so a Class AB stage
> wastes less voltage headroom. You will meet the letters in
> datasheets; none of them changes the story above.

## A Class AB output stage you can build

![Class AB complementary output stage with diode bias](../images/ch04-amp-output-stage.svg)

Two followers, Q1 (2N3904) for the positive half, Q2 (2N3906)
for the negative, emitters joined through 10 Ω resistors to the
output. The bias string — R1, two 1N4148 diodes, R2 — holds the
bases about two diode drops apart, so both transistors idle
slightly on: Class AB. The string current is
(18 − 1.4) V / 9.4 kΩ ≈ 1.8 mA. The 10 Ω emitter resistors are
the peace treaty: they make the idle current settable and stable
instead of a thermal argument between two junctions, at the cost
of a little output swing.

Worked values, ±9 V into 64 Ω headphones: the output can swing
roughly ±7 V peak before the followers run out of room, which is
7² / (2 × 64) ≈ 0.38 W of sine-wave power — far more than
headphones want — at a peak current of 7/64 ≈ 110 mA, inside the
2N3904's 200 mA rating with margin. Idle dissipation is the
18 V rail-to-rail times whatever idle current you measure; at
5 mA that is 90 mW shared between two transistors, warm at most.

**Bench test:** power it with no input and measure the voltage
across R3 + R4 together; divide by 20 Ω for the idle current.
Expect a few milliamps; if it is tens of milliamps, or climbing
as the transistors warm, switch off and think — that is thermal
runaway introducing itself (see Gotchas). Then feed music through
C1 and listen. Finally, the experiment this chapter exists for:
temporarily replace the diode string with a wire link between the
bases (Class B, zero bias) and listen at low volume. The gritty,
torn quality on quiet passages is crossover distortion, and now
you have heard the thing the bias string is for. Put the diodes
back.

To drive an 8 Ω speaker instead, the same topology wants bigger
transistors: a BD139/BD140 complementary pair (80 V, 1.5 A,
TO-126; specify the STMicroelectronics parts — onsemi's BD140 is
discontinued) on a heatsink, emitter resistors around 0.47 Ω,
and a bias arrangement you can trim. That is a real amplifier
project, and the honest next step after this chapter; the bench
build below gets you loud sooner.

## Bench build: an LM386 amplifier

![LM386 bench amplifier schematic](../images/ch04-amp-bench-amp.svg)

The LM386 is a complete Class AB power amplifier in an 8-pin DIP:
differential input pair, gain stage, complementary output,
internal bias, output self-centring at half the supply. It has
been in production for decades and TI still lists it Active
(LM386N-1/-3/-4, PDIP-8). Everything in this chapter is inside
it; the external parts are the ones the chapter taught you to
expect. Build it and measure it; then the discrete stage above
stops being theory and becomes the same circuit with the lid off.

**Ingredients:** LM386N-3; 10 kΩ potentiometer (R1, volume);
C1 1 µF input; C2 10 µF gain; C3 10 µF bypass; C4 100 µF supply
decoupling (plus a 100 nF ceramic in parallel, close to the chip);
C5 250 µF output (220 µF is the nearest common value; mind the
polarity, positive toward pin 5); R2 10 Ω and C6 47 nF Zobel;
8 Ω speaker; 9 V supply.

**Method:** wire as drawn. Pin 2 (−IN) to ground, signal into
pin 3 (+IN) through C1, R1 as the volume control to ground.
Pin 6 to +9 V, pin 4 to ground, C4 across the supply at the
chip. Pin 7 bypassed by C3. Output pin 5 through C5 to the
speaker; R2 + C6 from pin 5 to ground. C2 between pins 1 and 8
sets the gain — see below; leave it out for the first power-up.

**Worked values:** with pins 1 and 8 open the gain is 20
(26 dB); with 10 µF between them, 200 (46 dB); a resistor in
series with C2 gives anything between (TI's example: 1.2 kΩ
for gain ≈ 50). Start at gain 20: 50 mV RMS in gives 1 V RMS
out, which into 8 Ω is 125 mW — the output level at which TI
specifies 0.2% typical THD (that figure is measured at a 6 V
supply; on 9 V the same output sits further from clipping).
The headline number needs its conditions read aloud: the familiar "700 mW" belongs to the
LM386N-3 at 9 V into 8 Ω at **10% THD**, which is not hi-fi, it
is a square wave with ambitions. The N-1 grade is specified
325 mW typical at 6 V, also at 10% THD; the N-4 is the
higher-voltage grade (5–18 V recommended, against 4–12 V for
N-1/N-3). Quiescent current is 4 mA typical at 6 V. Input
resistance is about 50 kΩ, and — print this on the inside of
your eyelids — the absolute maximum input voltage is only
±0.4 V. This is not an op-amp input; do not feed it line level
without the volume control doing its job. C5 into 8 Ω corners
at 1/(2π × 8 × 250 µF) ≈ 80 Hz, so deep bass rolls off; that is
the price of a single supply and a coupling capacitor, and a
bigger C5 is the cure. The Zobel (R2 + C6) gives the output a
resistive load at high frequencies where the speaker's inductance
makes it anything but, and keeps the amplifier stable.

**Bench test:** power up with no input, volume down. Measure
pin 5: about half the supply, ≈4.5 V on 9 V. Measure supply
current: a few milliamps. Then music, volume up slowly. Measure
gain with a known input if you have a generator; find the
clipping point by ear or scope; feel the chip at full volume —
warm is fine, hot means the speaker is not 8 Ω or something is
oscillating. Try C2 in and out and hear what 20 dB of extra gain
does to hiss and to your volume control's useful range. That
trade — gain you do not need is noise you did not ask for — is
gain staging, and it applies to every amplifier you will ever
build.

### The author's bench

The amplifier on the author's bench is the discrete version of
this chapter: a TL071 JFET-input op-amp (the differential pair
above, factory-built; a few MHz of gain-bandwidth and of order
10–20 V/µs slew rate, exact figures depending on maker and
package) providing voltage gain and the feedback loop, driving a
bipolar Class AB output stage of the kind drawn above, all in a
tin. It is mentioned as a destination, not a recipe: the LM386
build is the reader's amplifier, and the discrete output stage is
the bridge between them. Build both and you have built, in
pieces, the tin.

## Gotchas

- **Thermal runaway.** Vbe falls about 2 mV/°C (Chapter 1). A
  hotter output transistor conducts more at the same bias
  voltage, gets hotter, conducts more. Emitter resistors and
  thermally coupling the bias diodes to the output transistors
  (same heatsink, touching) are the standard defences. An idle
  current that climbs while you watch it is this, happening.
- **Oscillation.** Enough gain plus enough phase shift in the
  feedback path equals Chapter 5, uninvited, often at a frequency
  you cannot hear. Symptoms: hot output devices, hiss, distortion
  that makes no sense. Cures: supply decoupling at the chip,
  short leads, the Zobel network, and not removing compensation
  capacitors because they look optional.
- **Hum and grounding.** Audio signals are millivolts; mains hum
  needs only a ground loop or a long unshielded input lead to
  move in. One ground point, input leads short and twisted or
  shielded, supply decoupling close. If it hums with the input
  shorted, it is the supply or the layout, not the source.
- **Power-supply rejection is finite.** Ripple on the rail
  reaches the output divided by the PSRR (the LM386 manages
  about 50 dB typical with the pin-7 bypass fitted). A wall-wart
  with 100 mV of ripple is a hum generator with a datasheet.
- **Speakers are not resistors.** An "8 Ω" speaker is 8 Ω at
  some frequencies, 30 Ω at resonance, and inductive above that.
  Headline watts are measured into resistors, at stated THD, at
  stated supply — read all three conditions or none.
- **Class D filters are part of the amplifier.** Running a
  Class D output unfiltered into a speaker (or long leads) radiates
  the switching waveform and can cook tweeters. The LC filter is
  not an accessory.

## Summary

- Bias is choosing the Q point on the load line; the active
  region is the flat country between saturation and cutoff —
  noting that MOSFETs call that flat country "saturation".
- gm = Ic / 25 mV and re = 25 mV / Ic set small-signal gain;
  real resistors (emitter degeneration) swamp them into
  predictability. That is local feedback.
- Common-emitter/common-source stages make voltage gain,
  followers trade it for current, differential pairs amplify
  only the difference — and are the front door of every op-amp.
- Feedback trades cheap raw gain for distortion, bandwidth and
  impedance you can specify with resistors.
- Classes are conduction angles: A always on and hot, B half
  each with a crossover notch, AB the biased compromise, C
  pulsed into a tank for RF, D switched and filtered.
- The LM386 is this chapter in a DIP; its headline watts need
  their THD and supply conditions read aloud.

## Extensions

- Measure the common-emitter stage's gain at several frequencies
  and find where C1, C2 and C3 start to matter. Plot it; that is
  a Bode plot, and you have earned the word.
- Put a trimmer in the Class AB bias string, set idle currents
  of 0, 1, 5 and 20 mA, and listen to the same quiet passage at
  each. Find where your ears stop caring, and what the extra
  milliamps cost in heat.
- Build the BD139/BD140 version for an 8 Ω speaker, with a
  heatsink and a Vbe-multiplier bias transistor thermally bonded
  to it. You are now designing power amplifiers; Douglas Self's
  book (below) is the next shelf.
- Compare the LM386 at gain 20 and gain 200 for hiss with the
  input shorted. Then work out the gain staging of a phone
  headphone output (about 1 V RMS full scale) into each.

## References

Datasheet values verified December 2026; indexed in
[datasheets/manifest.md](../datasheets/manifest.md).

1. Texas Instruments, *LM386 Low Voltage Audio Power Amplifier*,
   SNAS545D (May 2004, revised August 2023) — gain, output power
   conditions, application circuits.
2. Texas Instruments, *TL07xx Low-Noise, FET-Input Operational
   Amplifiers*, SLOS080W (revised July 2025) — TL071/TL072;
   note maker/package dependence of AC figures.
3. STMicroelectronics, *BD135–BD140 Complementary Low Voltage
   Transistor*, Rev. 5 (May 2008) — BD139/BD140 ratings.
4. onsemi, *2N3904*, 2N3904/D Rev. 3 (October 2024), and
   *2N3906*, 2N3906/D Rev. 4 (February 2010).
5. Douglas Self, *Audio Power Amplifier Design*, 6th edition,
   Focal Press (2013) — architecture, classes, output stages.
6. Paul Horowitz and Winfield Hill, *The Art of Electronics*,
   3rd edition (2015), Chapters 2 and 4 — transistors and
   op-amps at full depth.
