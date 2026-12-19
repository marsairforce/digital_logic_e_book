# Chapter 1 — Transistors as switches

Status: draft
Source material: [notes/transistor_theory.md](../notes/transistor_theory.md)

## Purpose

Everything in this book stands on one idea, so we will take it slowly
and get it exactly right: a transistor is an analogue device, and
digital logic is what happens when we refuse to let it be one. Drive a
transistor fully off or fully on and it stops being an amplifier and
becomes a switch — a switch with no moving parts, controlled by a signal
far smaller than the one it switches.

But a transistor is not where the story starts. It starts one step
earlier, with a single p-n junction: the **diode**. Diodes do logic in
Chapter 6, protect transistors in Chapter 3, clamp signals, rectify
power, emit light, tune radios and stand guard over every inductive
load in this book. So this chapter begins with the junction and the
diode, properly, and only then puts two junctions together and calls
the result a transistor.

After this chapter you can read a diode's I–V curve, pick a small
bipolar transistor or MOSFET from a datasheet, calculate what it needs
to switch a real load, and build the switch without cooking anything.

## Prerequisites

- The Preface refresher: voltage, current, resistance, Ohm's law, power,
  and what a p-n junction is

## You will need

- A 5 V supply
- A red LED and resistors (sized in the worked example below)
- One small NPN transistor (MMBT3904, or a through-hole 2N3904 to start)
- One small N-channel MOSFET (2N7002 family, or a through-hole BS170)
- A few diodes if you have them: a 1N4148 small-signal diode and a
  1N400x rectifier cover most of the measuring below; a Schottky diode
  (1N5817 or BAT54) makes the comparison interesting
- A multimeter, ideally with a diode-test range

## Theory

### The in-between place we avoid

A transistor has, loosely speaking, three conditions:

- **Off.** No control signal, no current through the load. The
  transistor is an open switch.
- **Fully on.** As much control signal as the device usefully wants.
  Current flows, the voltage left across the transistor is small, and
  the transistor is a closed switch.
- **In between.** The transistor is partly on: significant voltage
  across it *and* significant current through it at the same time.

The in-between is where amplifiers live — a radio or audio signal rides
through it, faithfully enlarged. It is also where heat is made, because
power is voltage times current (P = V × I), and only in between are both
large at once. A switch visits the in-between briefly on every change of
state and hurries out the other side. Keep that picture in mind; it
explains both why digital circuits run cool and why they warm up as they
switch faster.

What "fully on" is called, and exactly where the in-between lies,
depends on which kind of transistor you are holding. This is the single
most confusing piece of vocabulary in the subject, so each kind gets its
own careful treatment below.

### First, one junction: the diode

The Preface introduced doping: p-type silicon has holes looking for
electrons, n-type silicon has surplus electrons looking for somewhere
to go. Put the two side by side in one crystal and something
inevitable happens at the boundary. Electrons near the junction fall
into holes near the junction. Both disappear as free carriers, leaving
behind a thin region with almost no mobile charge at all — the
**depletion region** — and the fixed dopant ions on either side set up
an electric field across it. That field is a barrier. It stops the
process that created it, and the junction settles into equilibrium:
a built-in voltage across the depletion region, no net current, and a
device that cares deeply about which way you push.

That device is a **diode**. It has two terminals: the **anode** (the
p side) and the **cathode** (the n side). The schematic symbol is an
arrowhead pointing at a bar, and conventional current flows the way
the arrow points: anode to cathode. On a real part, a stripe marks
the cathode end. Learn that stripe now; half of all diode mistakes
are a part soldered in backwards.

![A p-n junction with no bias, forward bias and reverse bias](../images/ch01-pn-junction.svg)

Now push on it.

**Forward bias** — anode positive relative to cathode — lowers the
barrier. The depletion region narrows, holes and electrons are
injected across the junction in growing numbers, and current flows.
Not linearly: exponentially. Each extra increment of voltage
multiplies the current by a fixed factor, which is why the forward
curve has a "knee" rather than a threshold. There is no magic voltage
below which a silicon diode is off and above which it is on; there is
a current that doubles roughly every 18 mV and grows tenfold roughly
every 60 mV at room temperature, starting from almost nothing. The
familiar "0.7 V diode drop" is just where that exponential crosses
the milliampere range for a typical small silicon diode. At microamps
the same diode drops nearer 0.5 V; at an amp, nearer 1 V. A diode
drop is always a drop *at a stated current*, and any circuit that
forgets this will be surprised.

**Reverse bias** — cathode positive — raises the barrier and widens
the depletion region. Majority carriers are pulled away from the
junction and essentially no current flows: a small **leakage** current
of nanoamps to microamps, depending on the part and the temperature.
Keep raising the reverse voltage and eventually the field across the
depletion region is strong enough to tear carriers loose in an
avalanche. Current rises sharply at the **breakdown voltage**. For an
ordinary diode that is a limit to stay away from; for a Zener diode,
below, it is the whole point.

![Diode current against voltage: reverse breakdown, leakage, the forward knee, and the forward exponential on a log scale](../images/ch01-diode-iv.svg)

The curve is worth reading slowly, because every semiconductor device
in this book has a curve like it, and Chapter 4's amplifiers are
designed on curves of exactly this kind. Three regions, three
personalities:

- **Reverse:** nearly an open circuit, until breakdown.
- **Forward, below the knee:** nearly an open circuit the other way,
  but creeping — microamps matter when the circuit is a high-impedance
  node or a battery that must last years.
- **Forward, above the knee:** a voltage clamp with attitude. The
  voltage moves slowly while the current moves enormously, which is
  why a diode in series with a supply drops a fairly predictable
  voltage, and why a diode across a supply, with nothing to limit
  current, destroys itself trying to clamp it.

The idealised mathematics is the Shockley diode equation:

$$I = I_S \left( e^{V/(nV_T)} - 1 \right)$$

You do not need to wield it daily, but two numbers inside it are
worth meeting. $V_T$, the thermal voltage, is about 26 mV at room
temperature; it is where the "60 mV per decade" comes from
($V_T \times \ln 10 \approx 60$ mV). And $I_S$, the saturation
current, is absurdly small — femtoamps to picoamps for a small silicon
diode — which is why the exponential needs roughly 0.6 V before it
reaches currents you can measure with a bench meter. Real diodes add
bulk resistance in series, so at high current the curve bends away
from the exponential and the drop keeps climbing. Temperature moves
the whole curve: at a fixed current, a silicon diode's forward drop
falls by roughly 2 mV for every degree Celsius it warms. That is a
nuisance in a voltage reference and a gift in a thermometer, and it is
why two diodes in parallel do not share current politely — the warmer
one drops less voltage, takes more current, and gets warmer still.

The slope of the curve at your operating point is the diode's
**dynamic resistance**: roughly $V_T / I$, about 26 Ω at 1 mA and
2.6 Ω at 10 mA, before bulk resistance adds its share. It is why a
diode clamp gets stiffer the harder you drive it, and why a Zener's
dynamic resistance, below, is specified at a stated current.

Two more properties, both of which return later wearing working
clothes:

- **Junction capacitance.** The depletion region is an insulator
  between two conductors, which is to say a capacitor, and its width
  changes with reverse voltage — so its capacitance changes too,
  typically picofarads, falling as reverse bias rises. Usually this is
  a parasitic to be minimised. In a varactor diode it is the product.
- **Recovery.** A forward-conducting diode has injected carriers
  stored near the junction. Reverse the voltage and that charge must
  be swept out before the diode blocks, so for a brief **reverse
  recovery time** current flows backwards. Nanosecond-scale in a
  small-signal diode, microseconds in a lazy rectifier — and the
  reason rectifier diodes make poor high-frequency switches.

#### Measuring a diode

Your multimeter's diode-test range pushes a small known current
through the part and displays the resulting voltage. Forward, a
silicon diode reads roughly 0.5–0.8 V depending on the meter's test
current; a Schottky reads lower; an LED reads higher and may glow
faintly. Reversed, the meter should show open circuit. That one test
identifies the cathode, distinguishes silicon from Schottky from LED,
and finds dead parts. It does not tell you the current rating, the
reverse voltage rating, or whether the part is fast enough — for
those, the datasheet, as always.

A better measurement, and a good first use for the oscilloscope of
Appendix F if you have one: put the diode in series with a resistor
across 5 V, and measure the voltage across each. Change the resistor
to change the current by factors of ten and watch the diode voltage
creep by roughly 60 mV per decade. You are tracing the I–V curve by
hand, one point at a time.

#### The diode family

"Diodes" is a family name, like "transistors". The members differ in
what the junction is made of, how it is doped, and which property the
designer chose to optimise. These are the ones this book uses or
points at:

| Kind | What it is | Typical drop | Where it earns its keep |
| --- | --- | --- | --- |
| Small-signal (1N4148) | Small, fast silicon junction | ~0.7 V at mA | DTL logic (Chapter 6), clamping, detection, steering signals |
| Rectifier (1N400x) | Big, slow, tough silicon junction | ~0.8–1 V at A | Power supplies, flyback protection across relays and motors (Chapter 3) |
| Schottky (1N5817, BAT54) | Metal–semiconductor junction, majority-carrier only | ~0.3–0.45 V | Low-loss rectification, reverse-polarity protection, fast clamping; leakier and lower reverse voltage than silicon |
| Zener / avalanche | Doped to break down cleanly at a chosen voltage | 2.4 V and up, in reverse | Voltage references, clamps, gate protection (Chapters 3–4) |
| LED | Junction that emits light as carriers recombine | ~1.8–3.3 V by colour | Indicators everywhere in this book; the drop is set by the photon energy |
| Photodiode | Junction run as a light sensor, usually reverse-biased | — | Light measurement; leakage current proportional to light |
| Varactor (varicap) | Junction doped for a wide capacitance swing | — (reverse-biased) | Voltage-tuned oscillators and filters (Chapter 5) |
| PIN | Wide intrinsic region between P and N | ~0.7 V | RF switches and attenuators: a resistor controlled by DC bias at radio frequencies |
| TVS / ESD | Avalanche device built to absorb transients | clamps at its rated voltage | Surviving spikes on power and signal lines |
| Constant-current | A JFET-like structure that limits its own current | — | LED drive without a resistor calculation; the NSI50010 of Chapter 10 is one |

Representative numbers, from the datasheets in the references, show
how different the family members are. A 1N4148 is specified at no more
than 1.0 V forward at 10 mA, with 4 ns reverse recovery and at most
4 pF of capacitance. A 1N4007 rectifier drops typically 0.93 V (1.1 V
maximum) at a full amp and blocks 1000 V in reverse. A 1N5817 Schottky
drops at most 0.45 V at 1 A — but blocks only 20 V, leaks up to 1 mA
in reverse at room temperature, and carries about 125 pF of junction
capacitance. A current varactor, the SMV2025, offers 4.2–5.1 pF at
2 V reverse bias falling to 1.0–1.25 pF at 18 V. Same symbol on the
schematic; utterly different animals. (Ordering suffixes matter, too:
onsemi's current 1N4007 is the lead-free 1N4007G; the plain 1N4007 is
listed discontinued.)

Three of those deserve a sentence each now, because their names cause
trouble later.

A **Schottky diode** is not a p-n junction at all: it is a metal
contacted directly to n-type silicon, and current is carried by
electrons alone, with no stored minority charge. Hence the lower drop
and the near-absent recovery time — and hence also higher reverse
leakage and generally lower reverse-voltage ratings. It is the right
diode when every tenth of a volt counts and the wrong one when leakage
or voltage is the constraint.

A **Zener diode** is an ordinary junction doped so that reverse
breakdown happens at a precise, repeatable voltage and does no damage
provided the current is limited by a resistor. Run it backwards at a
few milliamps and it holds its voltage like a small, imperfect
battery. Below about 5 V the mechanism is true Zener tunnelling;
above it, avalanche; the datasheet calls both "Zener voltage" and so
does everyone else. Its dynamic resistance and temperature drift are
why it is a reference for a bench circuit and not for a metrology lab.
A BZX84C5V1, for example, is specified at 4.8–5.4 V at 5 mA, with
dynamic resistance up to 60 Ω at that current — and up to 480 Ω down
at the 1 mA knee, which is why a Zener starved of current makes a
soft, disappointing reference.

A **varactor** — also called a varicap, and not to be confused with a
variac, which is a mains autotransformer and belongs to
Chapter 13 — is a junction used purely as a voltage-controlled
capacitor. Reverse-bias it harder, the depletion region widens, the
capacitance falls. Put it in an LC tank and the resonant frequency
follows a control voltage: that is how radios tune electronically,
and Chapter 5 will use it.

And the **PIN diode** is the one that sounds like a typo. Its wide
undoped (intrinsic) region makes it behave, at radio frequencies,
like a resistor whose value is set by a DC bias current — so a DC
signal can switch or attenuate an RF signal without moving parts.
This book points at it rather than builds with it; RF switching is
beyond our ladder, but you should recognise the name when a datasheet
or a radio schematic uses it. The numbers are startling the first
time: a Skyworks SMP1352 PIN diode presents roughly 11 Ω of RF
resistance at 1 mA of bias and roughly 1 Ω at 100 mA, with only
0.35 pF of capacitance when reverse-biased off.

A **TVS diode** deserves one warning. Its headline voltage is a
stand-off voltage — the voltage it ignores — not the voltage it
clamps to. An SMBJ5.0A stands off 5.0 V, starts breaking down at
6.4–7.1 V, and at its rated 65 A pulse current may let the line reach
9.2 V. That is excellent protection for a 5 V rail feeding tolerant
parts and no protection at all for a part that dies at 6 V. Read the
clamping voltage at the current you actually fear.

And the **constant-current diode** is barely a diode: the NSI50010
used later in this book is a self-biased transistor structure in a
two-terminal package, regulating 7–13 mA (10 mA nominal) once it has
roughly 1.8 V of overhead. It is in the family table because it sits
in a circuit where a diode sits and is bought where diodes are
bought — a reminder that package and pin count do not tell you what
is inside.

#### The band gap, and why LEDs have colours

One idea sits underneath everything above, and it is worth naming
before the transistor arrives: the **band gap**. In a single atom,
electrons occupy discrete energy levels, and when one falls from a
higher level to a lower one it emits a photon of exactly the energy
difference — which is why an element's emission spectrum is a set of
sharp lines at specific wavelengths, not a smear. Here is hydrogen's,
from the author's Periodic Lab application (data: NIST Atomic Spectra
Database):

![Hydrogen emission spectrum in Periodic Lab: sharp lines, the strongest at 656.3 nm in the red](../images/ch01-periodic-lab-spectrum.png)

In a crystal, billions of atoms sit close enough that their discrete
levels broaden into **bands** of allowed energies, separated by a gap
of forbidden energies. The lower **valence band** is full; the upper
**conduction band** is where electrons are free to move and carry
current; the energy needed to promote an electron across the gap is
the band gap, $E_g$. Doping, from the Preface, is the art of placing
extra levels inside that gap so carriers are available without paying
the full promotion price. Heat and light can pay it too: a photon
with at least $E_g$ of energy can lift an electron across, which is
the photodiode and the solar cell; an electron falling back across
can emit that energy as a photon, which is the LED.

Photon energy and wavelength are locked together:

$$E \text{ (eV)} \approx \frac{1240}{\lambda \text{ (nm)}}$$

So the red hydrogen line in the screenshot, 656.3 nm, is a 1.89 eV
photon — and a red LED, emitting near that wavelength, needs roughly
1.9 V across it before it conducts usefully. That is not a
coincidence or a rule of thumb; it is energy conservation. Each
electron crossing the junction can give up at most the energy the
supply handed it, $eV$, and the photon it emits costs $E_g$. Blue
light near 450 nm costs 2.76 eV, hence blue and white LEDs dropping
around 3 V; infrared at 940 nm costs 1.32 eV, hence IR LEDs dropping
around 1.2–1.4 V. The LED row of the family table is this equation
wearing colours.

Silicon's band gap is 1.12 eV, corresponding to about 1100 nm —
infrared, beyond the red end of the screenshot. Worse, silicon's gap
is **indirect**: the electron and hole sit at different momenta, so
recombination must also involve a lattice vibration to conserve
momentum, making light emission vanishingly unlikely. That is why
silicon makes superb transistors and hopeless LEDs, why LED materials
are compound semiconductors like gallium arsenide (1.42 eV, direct
gap) and gallium nitride (3.4 eV, direct, the blue/white LED
material), and why the 0.7 V knee of a silicon diode is smaller than
its 1.12 V band gap: the built-in barrier of a doped junction is the
band gap minus the doping offsets on each side. The diode curve you
traced above is, at bottom, a picture of electrons being pushed over
a barrier whose height the band gap set.

#### Why this comes first

Every later chapter spends diodes. Chapter 3 puts one across every
relay coil and uses a Schottky to survive a reversed battery.
Chapter 6 builds a logic family — DTL — out of diodes doing the logic
and one transistor doing the driving, and the stacked diode drops are
exactly the arithmetic of the I–V curve above. Chapter 7 meets the
clamp diodes hiding inside logic-chip inputs. And the transistor
itself, next, is two of these junctions sharing a thin base — with
the base-emitter junction behaving, to a first approximation, like
the diode you have just measured. The 0.7 V that keeps appearing in
base-drive calculations is this section's knee, wearing a transistor's
clothes.

### Bipolar transistors (BJT)

A bipolar junction transistor is built from two p-n junctions, and it
uses *both* kinds of charge carrier in the silicon — electrons and holes
— which is where "bipolar" comes from. It has three terminals:
**collector**, **base** and **emitter**.

There are two kinds:

- **NPN** — a p-type base sandwiched between two n-type regions. Current
  flows into the base and into the collector, and out of the emitter.
  The common, default kind — electrons are the faster-moving carriers,
  so NPN devices are typically a little quicker and cheaper.
- **PNP** — the mirror image: an n-type base between two p-type
  regions, with all currents reversed. Current flows into the emitter
  and out of the collector and base.

Here is that sandwich in cross-section:

![NPN bipolar transistor — simplified cross-section](../images/ch01-bjt-geometry.svg)

The sketch is a layer diagram, not a photograph of a real part: in a
planar device the same layers are laid out sideways across the chip
surface, but the order — and the thin base — is the same. The thinness
matters: most carriers injected from the emitter cross the base before
they can recombine there, which is what lets a small base current
control a much larger collector current.

From here on, the book draws the transistor, not the sandwich. The
schematic symbol is the first abstraction in this book: it keeps the
three terminals and the one fact that matters for a switch — which way
the emitter arrow points — and throws the geometry away.

![BJT schematic symbols — NPN and PNP](../images/ch01-bjt-symbols.svg)

The arrow lives on the **emitter**, and it points in the direction of
conventional current through the emitter: out of the device for NPN,
into it for PNP. That one arrow tells you which kind of BJT you are
looking at and which way its currents flow. The bar is the base; the
two slanted leads are collector (top) and emitter (bottom).

A BJT is **current-controlled**. A small current into the base permits
a much larger current from collector to emitter. The ratio is the
transistor's gain:

- hFE (also written β) = Ic / Ib — collector current divided by base
  current, in the common-emitter configuration

"Common-emitter" simply means the emitter is the terminal common to
both the input loop (base–emitter) and the output loop
(collector–emitter), which is the arrangement every switch in this
chapter uses.

The BJT's three conditions have precise names:

- **Cutoff** — no base current, no collector current: off.
- **Active (linear) region** — collector current is hFE times base
  current: the amplifying in-between.
- **Saturation** — base current is more than enough. The collector
  current is now limited by the load and the supply, not by the base,
  and the voltage across the transistor collapses to a small remnant,
  Vce(sat), typically 0.2–0.3 V. The transistor is fully ON.

Notice what saturation means here: we have *overdriven* the input on
purpose. A switch designer does not ask the base to supply Ic / hFE.
hFE varies wildly between individual parts, with current, and with
temperature. Instead we design for a **forced gain** of about 10 —
supplying roughly a tenth of the collector current into the base —
which guarantees saturation for any specimen of the part, on any day.
We will do exactly that in the worked example.

For completeness, the words you will meet in old texts: a saturated BJT
has both of its junctions forward-biased. That is the physical
definition hiding under the practical one above.

### MOSFETs

A MOSFET (Metal Oxide Semiconductor Field Effect Transistor) also has
three terminals, but the family resemblance ends quickly:

- **Source (S)** — where the carriers enter the channel
- **Drain (D)** — where they leave it
- **Gate (G)** — the control terminal, insulated from the channel by a
  thin layer of oxide

Here is the NMOS device in cross-section:

![NMOS transistor — simplified cross-section](../images/ch01-mosfet-geometry.svg)

Source and drain are two N wells in a P body, and they do not touch:
the gap between them is the channel region, and the gate sits above it,
separated by oxide. In the enhancement-mode devices this book uses,
there is no channel until the gate makes one: a positive gate voltage
inverts the surface beneath it, forming a conductive N channel that
joins source to drain. The gate never touches the silicon — that
insulation is why it draws essentially no steady current.

The symbol makes the same trade — geometry for meaning:

![MOSFET schematic symbols — NMOS and PMOS, simplified three-terminal](../images/ch01-mosfet-symbols.svg)

The gate is the bar set apart from the channel: that gap *is* the
oxide, and it is why the gate draws no steady current. The arrow sits
on the source lead; it marks the body connection, tied to the source
inside the part. This book uses the **body-arrow convention**, the one
discrete datasheets and KiCad use: the NMOS arrow points *in*, toward
the channel, and the PMOS arrow points *out*, away from it — the arrow
follows the P-to-N direction of the body junction, just as a diode
arrow does. The PMOS is drawn source-up, the way it sits in a
high-side switch, so its arrow is on the top lead, pointing up and
out. One warning: some simplified symbols instead draw the arrow on
the source lead with the opposite sense (NMOS out, PMOS in). It is the
same device either way, so check which convention a datasheet is using
before reading the polarity off the arrow alone. This is the
simplified three-terminal symbol that discrete datasheets use, and
the one this book's KiCad sources keep. The rendered figures draw
the circled fuller form — segmented channel, body arrow, body diode
omitted — for a consistent presentation throughout. But even that
hides something. Here is the fuller symbol, with everything drawn in:

![MOSFET symbols — fuller form, body diode shown](../images/ch01-mosfet-body-diode.svg)

Three things the simplified symbol was hiding. The channel bar is
*segmented* — the breaks say enhancement-mode: there is no channel
until the gate makes one (a solid bar would mean depletion-mode, on
until the gate turns it off). The body connection is drawn out and
tied to the source, which is how three-terminal discrete parts are
built inside the package. And between source and drain sits a
**body diode**: the P–N junction between the body and the drain,
present in every discrete MOSFET whether the symbol draws it or not.
On an NMOS its anode is at the source side, so it conducts from
source to drain if the source is ever pulled about a diode drop
*above* the drain. On a PMOS the anode is at the drain, and it
conducts drain to source. In normal switching the diode is
reverse-biased and invisible — but "off" never means "blocks both
ways," and two later circuits are built on exactly this diode: the
reverse-polarity guard in Chapter 3, Recipe 6, and the BSS138 level
shifter in Chapter 7. When a MOSFET behaves as if a diode were wired
across it, that is because one is. For the wider symbol zoo — every
diode, transistor and gate variant on a few pages — see SparkFun's
[How to Read a Schematic](https://learn.sparkfun.com/tutorials/how-to-read-a-schematic/schematic-symbols-part-2),
also listed in Appendix D.

A MOSFET is **voltage-controlled**. Voltage on the gate creates an
electric field through that oxide, and the field opens or closes a
conductive channel between source and drain. Because the gate is
insulated, it draws essentially no steady current at all — in exchange,
it behaves like a small capacitor that must be charged and discharged
every time the device changes state. Both facts matter, and both are
used in the worked example.

Again there are two kinds:

- **N-channel (NMOS)** — turns on when the gate is made positive
  relative to the source. The default, faster, cheaper kind; normally
  used as a low-side switch, between the load and ground.
- **P-channel (PMOS)** — turns on when the gate is made negative
  relative to the source (that is, pulled *below* the source). The
  natural high-side switch, between the supply and the load.

### The saturation trap

> **Watch out:** "Saturation" means opposite things for the two kinds of
> transistor. This trips up working engineers, and most short
> explanations on the internet get one side or the other of it wrong.

For a **BJT**, *saturation = fully ON*, as above: input overdriven,
output voltage collapsed to Vce(sat).

For a **MOSFET**, the regions are these:

- **Cutoff** — gate voltage below the threshold: off, no channel.
- **Ohmic (triode) region** — gate driven well above threshold and the
  drain–source voltage small. The channel behaves like a low-value
  resistor, Rds(on). Voltage across the device is tiny. **This is a
  MOSFET switch fully ON.**
- **Saturation region** — the drain–source voltage has risen to roughly
  Vgs − Vgs(th) or beyond; the channel pinches off near the drain and
  the current becomes nearly independent of Vds. The device is in its
  amplifying in-between.

So a MOSFET switch is on in *ohmic*, off in *cutoff*, and passes through
*saturation* twice on every switching cycle — exactly the region a BJT
switch is aiming *for*. One word, two devices, opposite destinations.
Whenever this book says "saturated", it will say which device it means,
and so should any datasheet summary you read elsewhere.

Why MOSFETs won the switching world anyway is no mystery after Chapter
6. For now: near-zero control current while sitting still, and a
fully-on state characterised by a resistance instead of a fixed voltage
drop, which gets better — lower loss — the more modern the part.

### Reading the datasheet: the numbers that matter

The author's bench notes began as exactly this: a short list of small
parts actually investigated for LED driver modules, and the five numbers
per part that decided their fitness. Here they are, explained once and
used all book.

For BJTs:

- **Vceo** — the maximum collector–emitter voltage with the base open.
  A do-not-exceed rating. Design so your circuit voltage sits 20–50%
  below it.
- **Ic** — maximum continuous collector current. Your load should demand
  significantly less.
- **hFE** — DC gain in the active region. Read the conditions (it is
  quoted at a stated Ic) and remember the saturation lesson: design the
  switch with a forced gain near 10, not with this number.
- **Vce(sat)** — the voltage left across a fully-on transistor,
  quoted at a stated current. Your conduction loss is
  P = Vce(sat) × Ic — that is the heat you must get rid of.
- **Vbe(sat)** — the base–emitter voltage of a BJT driven into
  saturation, roughly 0.65–0.85 V for these silicon parts at 10 mA of
  collector current. It is the voltage you subtract from your drive
  signal when sizing the base resistor.

All values below are maxima unless marked typ, verified against the
manufacturer datasheets listed in the References (October 2026).

| Transistor 1 | Transistor 2 | Part Number | Package | Vceo | Ic | hFE | Vce(sat) | Vbe(sat) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NPN | (none) | MMBT3904 | SOT-23-3 | 40 V | 200 mA | 100–300 (at 10 mA) | 0.2 V (at 10 mA), 0.3 V (at 50 mA) | 0.65–0.85 V (at 10 mA) |
| NPN | NPN | MMDT3904 | SOT-363 | 40 V | 200 mA | 100–300 (at 10 mA) | 0.2 V (at 10 mA), 0.3 V (at 50 mA) | 0.65–0.85 V (at 10 mA) |
| PNP | (none) | MMBT3906 | SOT-23-3 | −40 V | −200 mA | 100–300 (at −10 mA) | −0.25 V (at −10 mA), −0.40 V (at −50 mA) | −0.65 to −0.85 V (at −10 mA) |
| PNP | PNP | DMMT3906 | SOT-363 | −40 V | −200 mA | 100–300 (at −10 mA) | −0.25 V (at −10 mA), −0.40 V (at −50 mA) | −0.65 to −0.85 V (at −10 mA) |
| NPN | PNP | BC846BPN | SOT-363 | 65 V | 100 mA | 200–450 (B grade, at 2 mA) | — | — |

The BC846BPN's saturation voltages are not reproduced here — they are in
its Nexperia datasheet (References). Note the part number: plain BC846
is a *single* NPN in SOT-23. The complementary pair in SOT-363 is the
BC846BPN.

Dual packages — two transistors in one SOT-363 — are not a curiosity.
Keep them in mind; when we build gates from discrete transistors in
Chapter 6, and complementary pairs after that, they are how the part
count stays sane.

For MOSFETs:

- **Vdss** — maximum drain–source voltage the part can block when off.
- **Id** — maximum continuous drain current. Treat with suspicion: it is
  quoted under thermal conditions your small board will not reproduce.
- **Vgs(th)** — the gate voltage at which the device *just barely*
  begins to conduct, passing microamps.

> **Watch out:** Vgs(th) is not a drive voltage. A part with a 2 V
> threshold is not "on" at 2 V in any sense a load would notice — it is
> on when the gate is driven to the voltage at which its Rds(on) is
> specified.

- **Rds(on)** — the channel's resistance when fully on, *always* quoted
  at a stated Vgs. Conduction loss is P = Id² × Rds(on). A part whose
  Rds(on) is specified at Vgs = 10 V will run hot, or barely turn on,
  driven from a 3.3 V microcontroller. This is the most-misread line in
  small MOSFET datasheets.
- **Qg** — total gate charge: how much charge must be shovelled in and
  out of the gate capacitor per switching cycle. It sets how hard your
  driving source has to work at speed: average gate current ≈ Qg ×
  switching frequency.

Threshold voltages below are given as the datasheet's min–max range
(typ where stated); on-resistances are maxima unless marked typ; gate
charges are totals (Qg). All verified against the manufacturer
datasheets in the References (October 2026).

| Transistor 1 | Transistor 2 | Part Number | Package | Vdss | Id | Vgs(th) | Rds(on) | Qg |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NMOS | (none) | BSS123 | SOT-23-3 | 100 V | 170 mA | 0.8–2.0 V (typ 1.7 V) | 6.0 Ω (typ 1.2 Ω) at Vgs = 10 V | 1.8 nC typ (max 2.5 nC) |
| NMOS | NMOS | 2N7002DW | SOT-363 | 60 V | 115 mA | 1.0–2.0 V | 7.5 Ω (typ 3.2 Ω) at Vgs = 5 V | not specified † |
| PMOS | (none) | BSS84 | SOT-23-3 | −50 V | −130 mA | −0.9 to −2.0 V | 10.0 Ω (typ 4.7 Ω) at Vgs = −5 V | 2.2 nC typ |
| PMOS | PMOS | BSS84AKS | SOT-363 | −50 V | −160 mA | −1.1 to −2.1 V (typ −1.6 V) | 7.5 Ω at Vgs = −10 V; 8.5 Ω at Vgs = −5 V | 0.35 nC (typ 0.26 nC) |
| NMOS | PMOS | NTJD4105C | SOT-363 | N: 20 V, P: −8 V | N: 630 mA, P: −775 mA | N: 0.6–1.5 V (typ 0.92 V), P: −0.45 to −1.0 V (typ −0.83 V) | N: 0.375 Ω (typ 0.29 Ω) at 4.5 V, P: 0.30 Ω (typ 0.22 Ω) at −4.5 V | N: 1.3 nC typ, P: 2.2 nC typ |

† Diodes Incorporated's 2N7002DW datasheet specifies gate capacitances
(Ciss typ 22 pF) but no total gate charge — an honest gap, and a useful
reminder that not every datasheet answers every question.

Two rows deserve a second look, because both correct common assumptions.
The NTJD4105C is an **asymmetric** pair: a 20 V N-channel beside an
8 V P-channel, not the matched ±20 V you might expect. And the BSS84AKS
is a real, distinct part — Nexperia's dual PMOS in SOT-363 — not a typo
for the single BSS84.

## Worked example: one LED, two switches

The author's LED modules are the smallest honest load there is: a red
LED, forward voltage about 2.0 V at working current, on a 5 V supply,
target current 20 mA. We will switch it twice: once with an NPN BJT
(MMBT3904), low-side, and once with an NMOS (2N7002 family). Same LED,
same resistor question, two different drives.

### The shared part: the LED resistor

The resistor absorbs whatever voltage the LED and the switch do not.

- BJT version: 5 V − 2.0 V (LED) − 0.2 V (Vce(sat) at our current)
  = 2.8 V across the resistor. R = V / I = 2.8 V / 0.020 A = **140 Ω**.
  The nearest preferred value, 150 Ω, gives 2.8 V / 150 Ω ≈ 18.7 mA.
  Good — slightly under target is the right side to land on.
- MOSFET version: the fully-on channel is a resistance, so its share is
  I × Rds(on) = 0.020 A × 7.5 Ω = 0.15 V. Then
  R = (5 V − 2.0 V − 0.15 V) / 0.020 A ≈ 142 Ω → the same **150 Ω**,
  giving ≈ 19 mA.

Same answer by two slightly different routes, which is the normal state
of affairs in electronics.

### Driving the BJT: the base resistor

A switch designer promises saturation with a forced gain of 10:

- Required base current: Ib = Ic / 10 = 20 mA / 10 = **2 mA**.
- Voltage across the base resistor, driven from a 5 V signal:
  5 V − 0.7 V (Vbe, from the Vbe(sat) range above) = 4.3 V.
- Rb = 4.3 V / 0.002 A = **2150 Ω** → use **2.2 kΩ**, delivering
  ≈ 1.95 mA.

Driven instead from a 3.3 V microcontroller pin, the same arithmetic
gives (3.3 V − 0.7 V) / 2 mA = 1300 Ω → **1.2 kΩ** (≈ 2.2 mA, a touch
more drive — fine). Note the pattern: the drive current is a real,
continuous cost. While that LED is on, 2 mA of the base current is
flowing for the privilege, summer and winter.

### Driving the MOSFET: almost nothing, carefully

The gate draws no steady current, so there is no base-resistor
calculation. Three small things replace it:

- A **gate resistor** (≈ 100 Ω) in series with the gate, not to set a
  current but to soften the edge as the gate capacitance charges, and
  to keep the gate from ringing with stray inductance.
- A **pull-down resistor** (≈ 100 kΩ) from gate to ground, so that
  during reset — when the driving pin is not yet configured and is
  effectively disconnected — the gate cannot float up and turn the
  load on uninvited. Remember this resistor. Chapter 2 is built on the
  trouble floating inputs cause.
- A line in the power budget anyway: the gate charge has to come from
  somewhere. Average gate current = Qg × frequency. Take the BSS123
  from the table (Qg typ 1.8 nC): switched at 100 kHz, that is
  1.8 × 10⁻⁹ × 100 × 10³ ≈ **180 µA** — still nothing. At 20 mA and
  human timescales, our LED driver will never notice. A motor driver
  at 20 kHz and amperes of load will notice very much, which is why
  gate drivers exist as a product category — and why Qg is in the
  table. (The 2N7002DW's own datasheet gives no Qg; see the table's
  footnote. Its gate capacitance, Ciss typ 22 pF, tells the same story
  at this scale.)

### The heat check

- BJT: Vce(sat) × Ic = 0.2 V × 20 mA = **4 mW**. Nothing.
- MOSFET: Id² × Rds(on) = (0.02 A)² × 7.5 Ω (the maximum, so the
  pessimistic case) = **3 mW**. Nothing.

Both parts are loafing, exactly as intended for a first build. The point
of doing the arithmetic when the answer is "nothing" is to have the
habit ready for the day it answers "too much".

## Bench build

Build both switches on the same breadboard, driving the same LED at the
same current:

1. NPN version, low-side: supply → LED → 150 Ω → collector;
   emitter → ground; 5 V signal → 2.2 kΩ → base.
2. NMOS version, low-side: supply → LED → 150 Ω → drain;
   source → ground; 5 V signal → 100 Ω → gate, with 100 kΩ from gate
   to ground.
3. Measure and write down, for each: the LED current, the voltage across
   the transistor (Vce or Vds), and the control current or voltage.
   Compare with the worked example. Expect the BJT's Vce(sat) near
   0.2 V, the MOSFET's Vds near 0.15 V, and both LEDs indistinguishable
   by eye — the differences live in the drive, not the load.

![BJT LED driver — NPN low-side switch](../images/ch01-bjt-led-driver.svg)

![MOSFET LED driver — NMOS low-side switch, with gate resistor and pull-down](../images/ch01-mosfet-led-driver.svg)

The KiCad sources for both figures live in `schematics/`
(`ch01-bjt-led-driver.kicad_sch`, `ch01-mosfet-led-driver.kicad_sch`),
so you can open them, poke at them, and make them your own.

## Gotchas

- **Treating 0.7 V as a law.** A diode drop is a drop at a stated
  current, on an exponential curve, moving with temperature. Stacked
  drops, paralleled diodes and precision references all punish the
  simplification.
- **Designing a BJT switch with headline hFE.** You get a transistor
  that is *probably* saturated, most days, for most specimens. Forced
  gain is cheaper than debugging.
- **Driving a MOSFET by its threshold voltage.** Vgs(th) is a
  barely-awake specification, not an on-switch. Check Rds(on)'s stated
  Vgs before believing it.
- **The floating gate.** A MOSFET gate left unconnected is a radio
  antenna connected to a very sensitive ear. The pull-down is not
  optional in real circuits.
- **Forgetting which saturation you mean.** If a forum post, video or
  book tells you a MOSFET switch "runs in saturation", it is applying
  BJT vocabulary to a MOSFET — the error this chapter's trap box exists
  to catch. The fully-on MOSFET is in its ohmic region.

## Summary

- A diode is one p-n junction: exponential forward conduction with a
  knee near 0.6–0.7 V for silicon at milliampere currents, leakage in
  reverse, breakdown if pushed, and a junction capacitance that a
  varactor turns into a feature. Schottky, Zener, LED, PIN and TVS
  devices are the same idea with different properties optimised.
- A transistor is an analogue device; a digital switch is a transistor
  driven to its two extremes — cutoff and fully on — passing quickly
  through the amplifying region between them.
- A BJT is current-controlled: collector current follows base current at
  hFE in the active region, and in **saturation** (fully on) the load,
  not the base, sets the current; design with a forced gain of ~10.
- A MOSFET is voltage-controlled: the insulated gate draws no steady
  current but must be charged, characterised by Qg. It is fully on in
  the **ohmic region**, with a resistance Rds(on) — "saturation" names
  its amplifying region, the opposite of the BJT's usage.
- Ratings are never bare numbers: hFE, Vce(sat), Rds(on) and Vgs(th)
  each mean something only with their stated conditions.
- The worked habit: drop the voltages, size the resistor, guarantee
  the drive, check the heat.

## Extensions

- Repeat the LED driver with a PNP or PMOS device as a high-side
  switch, and watch what happens to the control signal's reference:
  a PMOS turns on when its gate is pulled *down* to ground, which is
  both its convenience and its trap.
- Trace a diode's I–V curve by hand: series resistor, 5 V supply,
  current changed by factors of ten, diode voltage recorded each time.
  Then repeat with a Schottky diode and an LED, and compare knees.
- Pulse the MOSFET version faster and faster from a signal source and
  watch Vds with an oscilloscope: the brief journeys through the
  saturation region, invisible at LED speeds, become edges you can
  measure.

## References

All datasheet values in this chapter were verified against the
revisions below in October–December 2026, and are indexed in
[datasheets/manifest.md](../datasheets/manifest.md).

1. onsemi, *MMBT3904L — General Purpose Transistor, NPN Silicon*,
   publication MMBT3904LT1/D, Rev. 15 (September 2026).
2. Diodes Incorporated, *MMDT3904 — 40 V Dual NPN Small-Signal
   Transistor in SOT363*, DS30088 Rev. 19-2 (August 2026).
3. Diodes Incorporated, *MMBT3906 — 40 V PNP Small-Signal Transistor
   in SOT23*, DS30059 Rev. 23-2 (October 2025). (onsemi's equivalent
   document is MMBT3906LT1/D.)
4. Diodes Incorporated, *DMMT3906W — 40 V Matched Pair PNP Small
   Signal Transistor in SOT363*, DS30312 Rev. 13-2 (February 2018).
5. Nexperia, *BC846BPN — 65 V, 100 mA NPN/PNP general-purpose
   transistor*, product data sheet (accessed October 2026).
6. onsemi, *BSS123 — N-Channel Logic Level Enhancement Mode Field
   Effect Transistor*, BSS123/D, Rev. 10 (November 2021).
7. Diodes Incorporated, *2N7002DW — Dual N-Channel Enhancement Mode
   Field Effect Transistor*, DS30120 Rev. 8-2.
8. onsemi, *BSS84LT1/D — MOSFET, Power, Single P-Channel, SOT-23,
   −50 V*, Rev. 11 (January 2020).
9. Nexperia, *BSS84AKS — 50 V, 160 mA dual P-channel Trench MOSFET*,
   product data sheet Rev. 1 (23 May 2011).
10. onsemi, *NTJD4105C/D — MOSFET, Small Signal, Complementary,
    SC-88, 20 V / −8.0 V*, Rev. 3 (January 2025).
11. Paul Horowitz and Winfield Hill, *The Art of Electronics*,
    chapters on bipolar transistors and MOSFETs — the regions
    terminology and characteristics used here, at full depth.
12. onsemi, *Small Signal Diode — 1N91x, 1N4x48, FDLL914*,
    publication 1N914/D, Rev. 6 (September 2024) — 1N4148 forward
    voltage, leakage, capacitance and recovery figures.
13. onsemi, *1N4001–1N4007 — Axial Lead Standard Recovery
    Rectifiers*, publication 1N4001/D, Rev. 18 (June 2024) —
    rectifier forward drop and reverse ratings.
14. Diodes Incorporated, *1N5817–1N5819 — 1.0A Schottky Barrier
    Rectifier*, DS23001 Rev. 10-2 (April 2023) — Schottky drop,
    leakage and capacitance figures.
15. Skyworks Solutions, *SMV2025 Series — Surface Mount Silicon
    Hyperabrupt Tuning Varactor Diodes*, document 201431G
    (13 April 2026) — varactor capacitance figures.
16. Vishay, *BZX84-Series — Small Signal Zener Diodes*, document
    85763, Rev. 2.2 (13 February 2018) — Zener voltage and dynamic
    resistance figures.
17. Skyworks Solutions, *SMP1352 Series — Large Signal Switching
    Plastic-Packaged PIN Diodes*, document 200052Q (14 April 2026) —
    PIN RF resistance and capacitance figures.
18. Vishay, *SMBJ5.0A thru SMBJ188A — Surface-Mount TRANSZORB
    Transient Voltage Suppressors*, document 88392
    (9 January 2024) — TVS stand-off, breakdown and clamping figures.
19. onsemi, *NSI50010Y/D — Constant Current Regulator & LED Driver,
    50 V, 10 mA*, Rev. 3 (September 2025) — constant-current figures.
