# Chapter 19 — Impedance and transmission lines

Status: draft

## Purpose

Here is the chapter where the digital world is proven a lie.

Not a malicious lie — a useful one. For eighteen chapters we
have drawn wires as lines on a schematic and treated them as
perfect: same voltage everywhere, instantly, for free. At bench
speeds on a breadboard that is true enough to build a computer
on, and we did. But in the real world every piece of wire is a
capacitor — two conductors with insulation between them — and
every piece of wire is an inductor, because current in it makes
a magnetic field (Chapter 13). Drive it slowly and those facts
sleep. Drive it fast and they wake up: edges reflect off the
ends of cables, a ground lead rings like a bell, a clock trace
radiates, and the clean square wave from Chapter 10 turns out
to have been an analog signal all along, wearing a costume.

Everything is analog underneath. This chapter is about the
underneath: **impedance**, the frequency-dependent opposition
to current; **transmission lines**, what a wire becomes when
it is long compared with the edge you push down it; and
termination, the art of ending a line so the energy stops
instead of bouncing.

A confession about mathematics, because it shapes the chapter:
this subject is hard to do honestly with no complex numbers at
all, and a little complex arithmetic is genuinely needed. So
we will use exactly a little — `j`, the square root of −1,
as a bookkeeping symbol for "90 degrees out of phase" — and
keep every calculation bench-sized. No control-theory course
hides in these pages. One small map, the s-plane, appears as
a tangent because it makes filters and resonance readable at
a glance; you may admire it and move on.

## Prerequisites

- Chapter 5: resonance, Q, the LC tank and its
  characteristic impedance √(L/C)
- Chapter 13: inductance, V = L dI/dt, and the closing
  electromagnetic wave, travelling at c
- Chapter 18: RC filters, poles in passing, the anti-alias
  corner
- Appendix F: the oscilloscope, probes, and why its ground
  clip is not optional

## You will need

- Arduino Nano (Chapter 14) or any fast logic output; a
  74HC14 Schmitt inverter (Chapters 2 and 7) makes a fine
  edge sharpener
- A long cable: 10–15 m of 50 Ω coax (RG-58) if you have it,
  or a long twisted-pair/network cable; BNC or plain ends
- Resistors: 47 Ω, 100 Ω, 220 Ω, 1 kΩ; a 100 nF capacitor
- Oscilloscope (Appendix F) — this chapter's builds are
  things you *watch*, and the scope is the witness
- A function generator with a 50 Ω output for the
  quantitative builds (a Nano pin works qualitatively —
  see the current warning in Build 1); scope ground spring

Safety is the book's usual promise: every build here is
low-voltage logic into cable. The one hazard is the scope
ground clip, as always — Appendix F rules.

## Impedance: resistance with a phase

A resistor opposes current the same at every frequency and
delays nothing: voltage and current rise together. Capacitors
and inductors oppose current too, but with a twist — they
store energy and hand it back, so their voltage and current
peaks arrive at different times. That frequency-dependent
opposition is **reactance**, measured in ohms like resistance,
and the combination of resistance and reactance is
**impedance**, written Z.

The two reactances, with f in hertz, C in farads, L in henries:

```text
capacitor:  Xc = 1/(2πfC)      falls as frequency rises
inductor:   XL = 2πfL          rises as frequency rises
```

Worked numbers, because these two lines run the whole
chapter. The 100 nF decoupling capacitor you have soldered
across every chip since Chapter 7 is 1.59 kΩ at 1 kHz,
15.9 Ω at 100 kHz, and 1.59 Ω at 1 MHz. It is a wall to
audio and a near-short to the fast edges a logic chip
actually draws current in — which is why it works, and why
it must sit at the pins: lead inductance in series with it
is the other reactance, and 10 nH of lead is already 0.63 Ω
at 10 MHz and 6.3 Ω at 100 MHz. The 10 µH inductor from
Chapter 5's tank is 6.28 Ω at 100 kHz, 62.8 Ω at 1 MHz and
628 Ω at 10 MHz. Same part, different resistor at every
frequency:

![Reactance of 100 nF and 10 µH against frequency](../images/ch19-imp-reactance.svg)

Now the `j`. A capacitor's current peaks a quarter-cycle
*before* its voltage — current leads — and an inductor's
current peaks a quarter-cycle *after* — current lags. A
quarter-cycle is 90 degrees of phase, and multiplying by
`j` is the arithmetic of rotating by 90 degrees, so the
honest formulas carry it:

```text
capacitor:  Z = 1/(jωC) = −j/(2πfC)     ω = 2πf
inductor:   Z = jωL   = +j(2πfL)
resistor:   Z = R                        (no j: no phase shift)
```

That is the whole trick. `1/(jωC)` — say it with feeling,
it is the sound of the analog underneath — means "this many
ohms, with current leading voltage by 90 degrees." Series
impedances add like resistors, `Z = R + j(XL − Xc)`, and
the magnitude |Z| = √(R² + X²) is what a meter or a current
calculation wants. When XL and Xc cancel, the imaginary
part vanishes and only R remains: that is **resonance**,
Chapter 5's tank, f = 1/(2π√(LC)), where 10 µH and 100 pF
meet at 5.03 MHz with √(L/C) ≈ 316 Ω setting the scale of
the circulating current. **Q**, from Chapter 5, is the
sharpness of that meeting: reactance divided by the
resistance that wastes energy each cycle (that is series
resonance; Chapter 5's parallel tank peaks in impedance
instead, same cancellation, dual arithmetic — and its
√(L/C) is this chapter's Z0 = √(L′/C′) in lumped form).
High Q rings long; low Q forgets quickly. Real parts also
self-resonate: the plot above is ideal, and a real 100 nF
capacitor turns inductive above its self-resonant
frequency, which is the lead-inductance story again. Remember that sentence — it
is also the s-plane, below.

### Tangent: poles, zeros and the s-plane

Chapter 18's filters had corners; engineers call each corner
a **pole**. The name comes from a map. Write a circuit's
response as a fraction in the complex frequency s = σ + jω,
where σ is decay-or-growth and jω is oscillation. The
**poles** are the s values where the denominator vanishes —
the circuit's natural frequencies, the ways it wants to ring
or decay on its own. The **zeros** are where the numerator
vanishes — frequencies the circuit refuses to pass, like
Chapter 18's twin-T notch nulling 60 Hz.

![The s-plane: pole and zero locations and what they mean](../images/ch19-imp-splane.svg)

Read the map by location, no algebra required:

- A pole in the **left-half plane** (negative σ) decays:
  stable. An RC low-pass of 10 kΩ and 100 nF has
  one pole at s = −1/(RC), corner 159 Hz, and its step
  response settles and stays settled.
- A **conjugate pair** — mirror poles above and below the
  axis — rings as it decays: the LC tank, an underdamped
  two-pole filter. The further left, the faster the ringing
  dies; Q grows as the pair's distance from the origin
  outruns its distance from the axis.
- Poles in the **right-half plane** grow: a conjugate pair
  there is an oscillator starting up (Chapter 5,
  deliberately; amplitude limiting pulls the effective
  poles onto the axis for steady oscillation), a single
  real pole there is regeneration or latch-up. An amplifier
  that sings (Chapter 4) has wandered onto this map too.
- **Zeros** block: a conjugate zero pair *on* the jω axis
  nulls exactly one frequency — the entire twin-T trick.
  Zeros elsewhere merely dent the response.

That is the tangent. When a datasheet or a filter table
talks about pole placement, it is talking about this map,
and now you can read it. The rest of the chapter needs no
more of it.

## When a wire stops being a wire

A signal does not appear at the far end of a cable when you
apply it. It *travels*, at a substantial fraction of the
speed of light from Chapter 13: in typical coax and twisted
pair, about 0.66c to 0.85c depending on the insulation —
call it 5 ns per metre in solid-polyethylene coax or
twisted pair (0.66c), about 4 ns per metre in
foam-dielectric coax. The fraction is the cable's
**velocity factor**. Fifteen metres
of RG-58 is a 76 ns one-way trip. That delay was always
there; the question is whether your edge is slow enough not
to notice.

The comparison that matters is **rise time** — the 10% to
90% interval of the edge — **against travel time**, not
clock frequency. A 1 MHz square wave with 2 ns
edges is a fast signal wearing a slow repetition rate; its
significant frequency content reaches roughly 0.35/tr —
for 2 ns, about 175 MHz — whatever the counter says. The
working rule: if the one-way delay is more than about a
sixth of the rise time, treat the connection as a
transmission line. For a 2 ns edge in coax that is roughly
7 cm of cable. Seven centimetres. The ideal digital world does not survive
contact with a fast driver and a modest wire, which is why
this chapter exists and why the next chapter, PCB design,
is mostly this chapter made physical.

Below that threshold, lumped thinking works: the wire is a
little capacitance to charge, Chapter 3's driver arithmetic
applies, and life is simple. Above it, the wire must be
thought of as a **transmission line**: a distributed
structure, every metre carrying its own inductance and
capacitance, along which a wave travels, reflects, and
interferes with itself.

## Characteristic impedance: the line's own ohms

Push a step into a long cable and, for the first instants,
the cable does not know how it ends. It simply accepts
current at a ratio set by its construction: the
**characteristic impedance** Z0,

```text
Z0 = √(L′/C′)        v = 1/√(L′C′)
```

with L′ and C′ the inductance and capacitance *per metre*.
RG-58 coax runs about 250 nH/m and 100 pF/m, so
Z0 = √(250 nH / 100 pF) = 50 Ω and v = 2.0 × 10⁸ m/s,
the 0.66c above. Note what Z0 is not: it is not resistance.
Nothing dissipates in an ideal line; the 50 Ω is the ratio
of voltage to current in the travelling wave, energy in
transit, half electric in C′ and half magnetic in L′ —
Chapter 13's wave, guided. A DC ohmmeter centre-to-shield, far end open,
reads insulation, not 50 Ω, and the confusion between the
two is the first gotcha of the subject.

Geometry sets the number, which is why the standard values
are what they are: 50 Ω coax (radio, instruments), 75 Ω
coax (video, cable TV — a historical loss optimum),
100 Ω differential twisted pair (Ethernet; USB's 90 Ω
differential is its close cousin), roughly 50 Ω for a PCB trace over a ground plane
of typical proportions (next chapter). Z0 is a property of
the *pair* of conductors and their spacing and insulation —
change the spacing and you change the impedance, which is
why squashing a coax or untwisting a pair is an electrical
act, not a cosmetic one.

## Reflections: the bounce

When the travelling wave reaches the end of the line, the
load there either accepts energy at the line's ratio or it
does not. The mismatch reflects a wave back toward the
source, sized by the **reflection coefficient**:

```text
Γ = (ZL − Z0) / (ZL + Z0)
```

For resistive loads Γ (gamma) runs from −1 to +1, and the
three landmarks are worth memorising. Take a matched
source for this section — source impedance equal to Z0, so
the launched wave is half the sent step; the low-impedance
logic driver gets its own paragraph below. An **open end**
(ZL = ∞) gives Γ = +1: the reflected wave returns in phase
and the far-end voltage *doubles* the incident wave —
launched half plus reflected half makes the full step. A **short**
(ZL = 0) gives Γ = −1: the reflection inverts, cancels the
incident wave, and the far end stays at 0 V while current
doubles instead. A **matched load** (ZL = Z0) gives Γ = 0:
no reflection at all, the energy is absorbed, done. In
between, 25 Ω on a 50 Ω line gives Γ = −1/3, 100 Ω gives
+1/3, 150 Ω gives +1/2 — partial reflections, partial
ringing.

One subtlety makes the arithmetic honest: the source
launches only part of its step. A 5 V driver with 50 Ω
source impedance — its output resistance, the impedance
looking back into the driver — into a 50 Ω line launches
2.5 V, a divider between source and Z0, and the far end's
doubling at an open end restores the full 5 V, one
travel-time later. A low-impedance logic driver is the
opposite case: it launches nearly the full step, an open
end tries to double *that* toward twice the rail (input
clamp diodes object), and the returning reflection
re-reflects off the low source impedance and rings. That
is why fast logic so often "works" unterminated on short
lines and then overshoots, rings and double-clocks when
the cable grows: the reflection returns late enough to be
a second event.

![Far-end voltage for open, matched and shorted line ends](../images/ch19-imp-bounce.svg)

Reflections also happen mid-line, at every impedance
discontinuity: a connector, a via, a stub — a branch off
the main line, which is an open-ended line in parallel and
reflects accordingly. The **stub** rule follows from the
rise-time rule: keep stubs short against the edge, or do
not have stubs. Daisy-chain fast signals rather than starring them
(separately series-terminated point-to-point branches are
the legitimate exception);
the buses chapter will show this rule fossilised into
standards.

## Termination: ending the line on purpose

**Termination** is choosing an ending so Γ = 0 somewhere
that matters. Four schemes cover the bench and most of
industry:

![Four termination schemes: series, parallel, Thévenin, AC](../images/ch19-imp-terminations.svg)

- **Series (source) termination.** A resistor at the driver
  making driver + Rs = Z0. The launched step is half-size,
  doubles at the open receiver to full swing, and the
  returning reflection is absorbed in Rs. No DC current,
  one cheap resistor — the default for point-to-point logic,
  and the reason so many boards have a lonely 33 Ω resistor
  beside a clock pin. Its cost: receivers *along* the line
  see the half-step first and the completing increment
  when the reflection passes back, so it suits one receiver
  at the end.
- **Parallel (load) termination.** Z0 from line to ground
  at the receiver absorbs the wave outright. Clean edges
  everywhere along the line — full swing, because this
  scheme assumes a low-impedance driver, unlike the
  matched-source bounce figure above — but the driver pays
  DC current forever: 3.3 V into 50 Ω is 66 mA and 0.22 W
  in the resistor, per line. Radio and instrument inputs
  live here; logic buses count the cost carefully.
- **Thévenin termination.** Two 2Z0 resistors, one to Vcc
  and one to ground — named for the equivalent-circuit
  theorem that lets the divider be read as one Z0 resistor
  to a bias voltage. Their parallel combination is Z0, and
  the divider also biases the line: termination and
  idle-state in one network, the classic of older buses.
  Still DC current: 16.5 mA in the divider undriven, and
  the driver sources or sinks 33 mA holding either rail.
- **AC termination.** Z0 in series with a capacitor to
  ground: terminates the edge, blocks the DC. The capacitor
  is a reservoir that must hold its voltage through the
  longest run of one polarity; size it so the time constant
  Z0×C dwarfs that run (100 nF on 50 Ω is only 5 µs — a
  burst longer than that droops, and the termination
  droops with it, which is baseline wander).

Choosing is engineering, not taste: one receiver and no DC
budget, series; many receivers or a bus that must look
clean everywhere, parallel or Thévenin and pay; bursty
signals, AC. The next chapter routes these on a PCB; the
buses chapter shows each standard's answer.

## Coax, twisted pair, microstrip: recognition

Three geometries carry almost everything:

- **Coaxial cable** — centre conductor inside a braided or
  foil shield. The field lives between them, contained,
  which is why coax neither radiates nor receives much, and
  why your scope probe lead is coax. 50 Ω for instruments
  and radio, 75 Ω for video. The shield is the return path;
  it is a conductor in the circuit, not a wrapper.
- **Twisted pair** — two wires twisted around each other,
  100 Ω differential for Ethernet. The twist makes external
  fields couple equally into both wires and makes the pair's
  own radiation cancel; untwisting the last centimetres at a
  connector undoes both, measurably.
- **Microstrip** — a PCB trace over a ground plane, Z0 set
  by trace width, dielectric thickness and material. The
  plane is the return conductor, as real as the trace; next
  chapter's subject, and the reason "ground pour" is an
  electrical decision.

In all three, the return path is half the line. Current
that goes out must come back, and at speed it comes back
by the path of least *inductance* — hugging the outgoing
conductor — not least resistance. Break that path with a
slot in the plane or a long detour and the loop area, the
inductance and the radiation all grow. Most "mystery noise"
is a return path telling its story.

## Differential signalling: why two wires

Everything above was single-ended: one wire, ground as the
reference, noise invited to add itself to the signal.
**Differential signalling** sends the signal as the
*difference* between two wires, driven oppositely:

![Differential pair: noise couples equally, receiver subtracts](../images/ch19-imp-differential.svg)

The receiver subtracts. Noise that couples into both wires
equally — **common-mode** noise, which is most of what the
world emits — cancels in the subtraction, while the signal,
opposite on the two wires, doubles. The swing can therefore
be small (hundreds of millivolts) and still be read
reliably at speed; chosen well, that means less power and
radiation than a full-swing single-ended edge. Cancellation
is finite — balance and common-mode range set its limit. Termination sits *across* the pair — 100 Ω
for Ethernet-style pairs — absorbing the differential wave
where it arrives.

This is the single most important idea in modern
interconnect, and the buses capstone is its family album:
RS-485, USB, Ethernet, HDMI, PCIe are all differential
pairs wearing different connectors. When you see two wires
twisted, routed together, length-matched with squiggles,
you are looking at this section made copper.

**Eye diagram**, recognition only: overlay thousands of
received bit periods on a scope and the opening in the
middle — the eye — is the margin you have left, in volts
vertically and in time horizontally. Reflections, loss and
jitter (edge timing wobble) close it. At 1 Gbit/s a bit period is 1 ns, so the
whole eye is narrower than the rise times of Chapter 10's
logic; the diagram is how engineers *see* this chapter's
arithmetic. You will not need to measure one on this bench,
but you will recognise one in every datasheet from now on.

## Probing: your scope lead is a transmission line too

Appendix F taught the ground clip; this chapter explains
its temper. A 10 cm ground lead is roughly 100 nH of
inductance — about 63 Ω of reactance at 100 MHz — in series
with your measurement, resonating with the probe's input
capacitance — 100 nH against a 10× tip's 10–15 pF rings
around 130–160 MHz. The ringing you see on a fast edge is
often the *probe loop* ringing, not the circuit: shorten
the ground to a spring contact at the probe tip and watch
the "fault" vanish. Likewise a 1× probe's capacitance
(tens of picofarads) loads a fast node into a different
circuit; the 10× probe exists to be a lighter touch, its
lead a compensated, lossy probe cable rather than a
50 Ω line — a different bargain with the same physics. Measuring fast
things is itself an analog act. Everything is analog
underneath, including the witness.

## Bench builds

### Build 1 — Watch a reflection double

Wire it properly first, because the return path is half the
build: source output to the coax centre conductor, coax
shield bonded to source ground at the source end, scope
ground on the shield at whichever end you are measuring,
10× probe with the ground spring, not the flying lead.

Use the function generator's 50 Ω output as the source —
the matched source of the bounce figure — set to a slow
square wave, 100 kHz is plenty; it is the edge that
matters. Scope at the far end of 10–15 m of 50 Ω coax, far
end open. Expect: nothing, then a step to nearly the full
sent swing arriving about 5 ns per metre late — for 15 m,
roughly 76 ns after the source edge, which a second scope
channel on the source makes visible. The step *doubled* the
launched half: the open end returned the other half in
phase. Now clip 47 Ω across the far end: the step halves
and stays clean — matched, Γ ≈ 0, absorbed. Replace it
with a short: the far end sits at 0 V and sulks, exactly
as Γ = −1 promises. Three landmarks, one cable, ten
minutes. This is the chapter in one build.

No generator? A Nano pin through 47 Ω shows the same
shapes qualitatively, but mind the current: into a shorted
or matched far end the pin delivers tens of milliamps in
the high half-cycle, past its recommended rating, and its
own output resistance makes the step heights approximate.
Brief experiments, low duty cycle, or a proper line driver
— and believe the generator's numbers over the pin's.

### Build 2 — Termination experiment

Same cable and wiring, receiver end open, scope at the
*source* end. First drive the coax from a low-impedance
source with no series resistor — the generator switched to
its high-impedance output setting if it has one, or the
Nano pin directly, briefly. The returning reflection meets
a low source impedance, reflects again, and the source-end
waveform staircases and rings: the unterminated-bus
disease in miniature. Now restore series termination —
47 Ω at the source, or the generator's 50 Ω output — and
watch it clean up: the reflection comes home and dies in
the resistor. Then try parallel termination at the far end
instead (47 Ω to shield, low-impedance source) and note
the standing current the driver pays. You have now chosen
between the two classic answers with your own eyes.

### Build 3 — TDR by hand

**Time-domain reflectometry** is Build 1 read backwards:
launch a step from the matched 50 Ω source (47 Ω resistor
fitted, as Build 1), watch the source end, and the
returning reflection's delay tells you the distance to the
fault — distance = v × t/2, the 2 because the wave went
there and back — while its sign tells you open (+) or
short (−). With 15 m of coax, open at the far end, the
source-end step should complete about 152 ns after launch
(2 × 76 ns). Tee in a stub of known length and watch the
signature: a negative-going dip when the wave meets the
stub's Z0 in parallel with the line's, then the stub's own
open-end reflection returning one stub round-trip later.
Crush a section of cheap cable and the reflection goes
negative too — crushing raises capacitance per metre and
lowers the local Z0. Commercial TDRs are this build with
better edges and a ruler printed on the screen; cable
faults in walls are found exactly this way.

## Gotchas

- **Z0 is not DC resistance.** An ohmmeter cannot measure
  characteristic impedance; it reads insulation or copper.
  50 Ω coax is a wave ratio, not a resistor.
- **Clock rate is not edge rate.** A 1 MHz signal with 2 ns
  edges needs transmission-line respect; a 100 MHz sine
  might not. Rise time decides.
- **The return path is half the circuit.** Slots, detours
  and long ground leads are inductors you did not draw.
- **Stubs reflect.** A branch is an open-ended line. Keep
  stubs short against the edge or eliminate them.
- **Untwisting the pair** at the connector undoes the
  geometry that set Z0 and cancelled the noise.
- **Series termination serves one receiver** at the end of
  the line; taps along the way see half-steps and may
  double-clock.
- **Parallel termination bills the driver** in DC current
  and resistor watts, per line, forever. Budget it.
- **Probe ringing is not circuit ringing** until proven
  with a short ground spring. The witness has inductance.
- **Decoupling leads are inductors.** 1/(jωC) at the pins
  or it is decoration; Chapter 7's rule, now with ohms.

## Summary

- Every wire is a capacitor and an inductor; at speed the
  ideal digital world is a lie and everything is analog
  underneath.
- Impedance is resistance plus reactance with phase:
  Z = 1/(jωC) for a capacitor, jωL for an inductor, and
  `j` is the bookkeeping of 90 degrees.
- Resonance is reactances cancelling; Q is sharpness;
  poles in the left-half s-plane decay, conjugate pairs
  ring, right-half poles grow.
- A wire becomes a transmission line when its delay is a
  noticeable fraction of the rise time — centimetres, at
  modern edge rates.
- Z0 = √(L′/C′) is the wave's voltage-to-current ratio;
  velocity is 1/√(L′C′), a good fraction of c.
- Reflections follow Γ = (ZL − Z0)/(ZL + Z0): open +1 and
  doubling, short −1 and cancellation, matched 0 and
  silence.
- Termination — series, parallel, Thévenin, AC — is
  choosing where Γ becomes zero and what it costs.
- Differential pairs subtract common-mode noise away;
  termination across the pair; the buses chapter is their
  family album.
- The return path and the probe lead are part of the
  circuit. Measure like it.

## Extensions

- Measure your cable's velocity factor with Build 3 and a
  tape measure; compare against the 0.66–0.85 range.
- Put 220 Ω and then 1 kΩ at the far end of Build 1:
  Γ = +0.63 and +0.90, so with the matched source the
  far-end first steps land at about 0.81 and 0.95 of the
  sent step — Γ = 2×(Vfar/Vsent) − 1 recovers the
  coefficient from the heights.
- Drive a twisted pair differentially from two Nano pins
  in antiphase, each through 220 Ω to keep pin current
  honest, terminate across the pair with 100 Ω, and watch
  the difference on the scope's math channel with two
  matched short-ground probes sharing one ground point.
- Shorten the scope ground lead in stages on a fast edge
  and photograph the ringing dying; Appendix F will thank
  you.

## References

- Howard Johnson & Martin Graham, *High-Speed Digital
  Design: A Handbook of Black Magic* — the bench classic;
  reflections, termination and probing at full depth.
- Eric Bogatin, *Signal and Power Integrity — Simplified*
  — transmission lines and return paths, clearly told.
- Horowitz & Hill, *The Art of Electronics* (see
  Appendix D) —
  impedance, cables and termination in the margins of
  everything.
- Chapter 5 for resonance and Q, Chapter 13 for the wave
  itself, Chapter 18 for filter poles, Appendix F for the
  probe in your hand.
- Cable figures (RG-58 ≈ 50 Ω, 0.66c, ≈100 pF/m; twisted
  pair ≈ 100 Ω) are standard catalogue values for the
  types named; your cable's datasheet is the authority for
  your cable.
