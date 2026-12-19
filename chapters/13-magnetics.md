# Chapter 13 — Magnetics: inductors and transformers

Status: draft

## Safety first: what this chapter will and will not do

Every earlier chapter kept a promise: low voltage only, battery or
bench supply, nothing touching mains electricity. This chapter is
about the components that live on the other side of that promise —
transformers step mains voltage down, variacs adjust it, ignition
coils turn 12 V into tens of thousands of volts — so the promise
needs restating precisely before we start, not quietly bending.

**Mains electricity can kill you.** Not "hurt", not "give you a
shock": kill, at currents a household outlet delivers without
noticing. A transformer does not make mains safe to experiment
with; it is one component in a system of insulation, earthing,
fusing and enclosure that together make a finished product safe.
This book teaches none of that system, so this book does not ask
you to build any of it.

So here is the deal for this chapter:

- **Everything you build stays low-voltage.** The bench work uses
  DC from your usual supply, or isolated low-voltage AC — the 12 V
  AC output of a finished, enclosed wall transformer, or a function
  generator. The dangerous side of those supplies stays inside
  their enclosures, where the manufacturer put it.
- **Mains transformers, variacs, ignition coils and current
  transformers are recognition only.** You will learn what they
  are, how they work, and why they are dangerous, so that you can
  identify them and respect them. There are no instructions here
  for wiring anything to mains, opening mains equipment, or
  energising a loose mains transformer, and that omission is
  deliberate, not an oversight to fill in from a video.
- **A loose transformer is only ever fed low voltage in this
  chapter**, from the isolated source above, with its windings
  identified from its datasheet or label. If you cannot identify
  the windings, that transformer does not go on the bench.
- The oscilloscope rules of [Appendix F](../appendices/F-oscilloscope.md)
  apply with full force: the ground clip goes on circuit ground
  and nowhere else, and nothing mains-referenced ever gets probed.

Understood? Then magnetics is the most fun chapter in the book.
It is where the flywheel of the Preface grows up, where a coil of
wire becomes a gearbox for voltage and current, and where the
whole subject escapes the bench entirely and becomes radio.

## Purpose

The Preface introduced the inductor as a flywheel for current and
then, honestly, mostly left it there: digital logic uses few
deliberate inductors. But the flyback diode of Chapter 3 Recipe 3
was guarding one, the LC tank of Chapter 5 was ringing with one,
every relay and motor you will ever switch is one, and every power
supply you will ever plug in is built around its two-winding
cousin, the transformer.

This chapter pays that debt. You will learn where magnetism comes
from, what inductance really is, why cores saturate and how to
read that failure on a scope, how a transformer trades voltage
for current and reflects impedance, what isolation does and does
not mean, and how to recognise the whole family — from a planar
transformer printed on a circuit board to a generator step-up
transformer the size of a house. Surprise: transformers are not
just a 1980s toy line and TV series. They are, quietly, most of
the electrical world.

The KiCad sources for the schematics live in `schematics/`
(`ch13-magnetics-*.kicad_sch`), as usual.

## Prerequisites

- Preface: the inductor as flywheel, the flyback diode
- Chapter 1: diodes, transistor switching, ratings with conditions
- Chapter 3, Recipe 3: inductive loads and the flyback diode
- Chapter 5: LC resonance, f = 1/(2π√(LC))

## You will need

- Your usual 5 V supply, current-limited if it can be
- An isolated low-voltage AC source: a 12 V AC wall transformer
  (a finished enclosed unit; you use only its low-voltage output
  leads) or a function generator. The wall transformer's label
  must say its output is AC — a 12 V DC adapter is not a
  substitute, however similar it looks. Measure its actual
  output voltage before trusting the label: unregulated adapters
  sit noticeably high with no load connected
- A 470 µH radial inductor rated around an amp — the worked
  example uses Bourns' RLB0914-471KL (470 µH ±10 %, 560 mA rated
  current, 1.0 A saturation current, 1.3 Ω maximum DC resistance)
- A small two-winding transformer whose windings you can identify
  from its datasheet or label, turns ratio somewhere between 2:1
  and 20:1 — a small audio or low-voltage power type is ideal
- A logic-level MOSFET (IRLZ44N from Chapter 3), a 1N4007 or
  Schottky diode, resistors including a 100 Ω load resistor
  rated 2 W or better (it dissipates Vs²/100, which is 1.44 W
  if the full 12 V ever appears across it — a standard ¼ W part
  would cook) and a low-value sense resistor around 0.47 Ω,
  also suitably rated: it dissipates about 0.47 W at 1 A and
  would see about 1.9 W at Build 2's 2 A supply limit, so use a
  2 W or better part there too, not a ¼ W one. Plus a 100 nF
  capacitor
- A multimeter that reads AC volts; an oscilloscope (Appendix F)
  turns two of the three bench builds from inference into
  watching

## Current makes magnetism

Run current through a straight wire and a magnetic field circles
the wire. That is the whole of magnetism's origin story in
electronics: no current, no field; reverse the current, reverse
the field. The direction is given by the **right-hand rule**:
point your right thumb along conventional current (positive to
negative, as this book always draws it) and your fingers curl in
the direction of the magnetic field lines.

Wind the wire into a coil and each turn's field adds to its
neighbours'. Inside the coil the field lines run one way, through
the middle, and return around the outside — the shape of a bar
magnet, because that is what you have built: an electromagnet,
with a north pole at the end the field lines leave. Grip the coil
with your right fingers curling in the direction of current flow
and your thumb points to north. A compass needle near a
current-carrying coil will swing to prove all of this, and it is
worth doing once: magnetism stops being a formula and becomes a
thing your circuit *does* to the room.

Two quantities describe the field, and keeping them apart pays
for itself all chapter:

- **H, the magnetising force**, is what your winding applies. It
  is set by ampere-turns — current times number of turns — spread
  over the length of the magnetic path, and measured in amperes
  per metre (A/m). Double the current or double the turns, double
  H. H is the effort.
- **B, the flux density**, is what the material does with that
  effort: how much magnetic flux is actually squeezed through
  each square metre of core, measured in teslas (T). Total flux
  Φ (phi) is B times area, measured in webers. B is the result.

In air, result is proportional to effort, with a tiny constant of
proportionality: B = µ₀H, where µ₀ (mu-nought, the permeability
of free space) is about 1.257 × 10⁻⁶ H/m. Push H = 1000 A/m
through air — a respectable winding — and B is 1.26 mT, about
twenty-five times Earth's magnetic field and not much use to
anyone. Wrap the coil around iron or ferrite instead and the
material's own atomic magnets line up with your field and
multiply it by hundreds or thousands. That multiplier is the
**relative permeability**, µr: B = µ₀µrH, until, as we will see,
the material runs out of magnets to align.

## Inductance: the flywheel, quantified

The Preface called the inductor a flywheel for current. Here is
the flywheel's one equation, the mirror image of the capacitor's:

- Capacitor: I = C × dV/dt — current is what it takes to change
  the voltage.
- Inductor: **V = L × dI/dt** — voltage is what it takes to
  change the current.

L is the **inductance**, in henries (H); our world runs on
microhenries and millihenries. Read the equation as a stubbornness
rating: apply 5 V across a 470 µH inductor and the current ramps
at dI/dt = V/L = 5 / 470 µH ≈ 10.6 mA per microsecond. It cannot
jump; after 94 µs it reaches 1 A, and not an instant sooner. That
ramp — linear, predictable, set by volts and henries — is the
single most useful fact in power electronics. Every switching
converter, every ignition coil, every relay driver lives on it.

The energy stored in the field at current I is **½LI²**, the
mirror of the capacitor's ½CV². Our 470 µH at 1 A holds
½ × 470 µH × 1² = 235 µJ. Small — but interrupt that current in
a microsecond and the inductor will generate whatever voltage
V = L dI/dt demands to keep it flowing: 470 µH × 1 A / 1 µs =
470 V. That is Chapter 3's flyback spike with numbers on it, and
why the diode across the relay coil is not optional decoration.

Against AC, an inductor presents **reactance**, XL = 2πfL,
rising with frequency where a capacitor's falls. The same
470 µH is 0.18 Ω at 60 Hz (nearly a short — remember this when we
talk about transformers and DC), 30 Ω at 10 kHz, and 295 Ω at
100 kHz. Reactance is not resistance: an ideal inductor returns
every joule it borrows each cycle, storing and handing back, and
the current lags the voltage by a quarter cycle. Real inductors
have winding resistance and core losses that take their cut, and
choosing one is largely about those imperfections, below.

In series with a resistor, current rises exponentially with time
constant **τ = L/R** — note the division, where RC multiplies.
470 µH with 100 Ω gives τ = 4.7 µs: after one time constant the
current is 63 % of its final value, after five, arrived. The
bench build below measures L exactly this way.

| | Capacitor | Inductor |
| --- | --- | --- |
| Stores energy in | electric field | magnetic field |
| Energy | ½CV² | ½LI² |
| Resists change in | voltage | current |
| Governing equation | I = C dV/dt | V = L dI/dt |
| Reactance | 1/(2πfC), falls with f | 2πfL, rises with f |
| Time constant | RC | L/R |
| Blocks | steady DC | steady AC (increasingly) |
| Failure when abused | reversed electrolytic vents | core saturates, current runs away |

## Cores, saturation and the B–H loop

An air-core coil never saturates and never surprises you, but its
inductance per turn is pitiful. A ferromagnetic core — iron,
silicon steel, ferrite — multiplies inductance by guiding the
flux and adding its own aligned domains. Inductance grows with
the *square* of turns, L = AL × N², where **AL** is the core's
inductance factor, quoted by core makers in nanohenries per turn
squared. A Ferroxcube EFD20 core in 3C95 ferrite, for example,
has AL ≈ 1540 nH/turn² (±25 % is a typical tolerance for an
ungapped core like this, so treat the arithmetic as nominal):
10 turns gives 154 µH, 17 turns about
445 µH, 20 turns 616 µH. That square law is why transformer
windings are counted so carefully, and why one extra turn is
never a small change on a few-turn winding.

The catch is in the B–H curve. Plot B against H as you drive a
core up and down and you do not get a straight line; you get a
loop:

![B–H hysteresis loop with saturation, remanence and coercivity](../images/ch13-magnetics-bh-loop.svg)

Walk around it. From zero, B climbs steeply — permeability in the
thousands — then bends at the knee and flattens at **Bsat**, the
saturation flux density, where every domain is aligned and the
core has nothing left to contribute. Beyond the knee, extra H
buys only the air slope, µ₀: permeability has collapsed toward
1, and with it, inductance. Reduce H back to zero and B does not
return to zero; it stops at the **remanence** Br, the flux the
core remembers. Push H negative to the **coercivity** Hc and B
finally crosses zero, then saturates the other way. The loop's
area is energy turned into heat every cycle, per unit volume —
**hysteresis loss**, paid at whatever frequency you cycle the
core.

Saturation is not damage; it is a cliff edge in behaviour. An
inductor driven past its knee stops being the inductance on its
label, current ramps ever faster under the same voltage, and
whatever is switching it — transistor, diode, fuse — meets
currents nobody budgeted for. The figure below is that story
twice: current against time under a constant 5 V, and inductance
against current, for a 470 µH part whose saturation region sits
around 1 A. It is an illustrative model, drawn from a smooth
invented L(I) curve to show the shape of the behaviour — not a
measurement, and not datasheet behaviour of the Bourns part
named in this chapter. In particular, the model's knee is not
tied to that part's Isat definition; where a real part's
inductance has fallen by the stated percentage is a datasheet
footnote, as the next section insists.

![Inductor current ramp bending into saturation, and inductance falling with current (illustrative model)](../images/ch13-magnetics-saturation-ramp.svg)

Core materials are chosen by where they sit in this picture:

- **Air** (and plastic, wood, ceramic formers): µr = 1, never
  saturates, no hysteresis loss, feeble inductance. Radio coils
  and any inductor that must stay linear at large current.
- **Ferrite**: a ceramic of iron oxide with other metals, µr in
  the thousands, but Bsat only a few hundred milliteslas,
  around 0.3–0.55 T. Ferroxcube's
  3C95 power ferrite, for instance, saturates near 530 mT at
  25 °C and only about 410 mT at 100 °C — saturation falls as the
  core heats, so design for the hot number. Ferrite's saving
  grace is high electrical resistivity: eddy currents (below)
  stay small, so it works from tens of kilohertz to megahertz.
  This is the material of switch-mode power supplies.
- **Silicon (electrical) steel**: iron with a few percent
  silicon, Bsat around 1.5–2.0 T, three or four times ferrite's.
  But it conducts, so changing flux drives eddy currents in the
  core itself; the cure is laminations — thin insulated sheets,
  the striped stack you see in a mains transformer's core — and
  even so it belongs at mains frequency and a little beyond.
- **Powdered iron and similar distributed-gap materials**: iron
  particles in a binder, each particle separated by a microscopic
  gap. Permeability is modest (tens to a few hundred) and
  saturation is *soft* — inductance sags gradually instead of
  falling off a cliff. Much loved for converter inductors that
  carry large DC current.

Two more core ideas complete the kit. An **air gap** — a
deliberate slit in a ferrite core — drops the effective
permeability, raises the current at which saturation bites, and,
counter-intuitively, is where most of the stored energy lives:
energy density in a field is B²/2µ, and µ is smallest in the gap.
At B = 0.3 T the gap stores about 36 mJ per cubic centimetre.
Gapped cores are how flyback transformers and converter inductors
store real energy without saturating; remember this in the
gallery. And every ferromagnetic material has a **Curie
temperature** above which it stops being magnetic at all —
3C95's is at least 215 °C. A core run that hot has already failed
by other means, but the datasheet number is a reminder that
magnetism is a property of matter, with matter's limits.

## Choosing an inductor at the point of use

An inductor datasheet leads with inductance and then presents
three current-flavoured numbers that beginners routinely confuse.
They are different limits, and a design must respect all of them:

- **Saturation current, Isat**: the DC current at which
  inductance has fallen by some stated amount. *Stated* is doing
  the work in that sentence — makers variously define it at 10 %,
  20 % or 30 % drop, and the footnote is part of the number, as
  this book keeps insisting. Isat is about peaks: your current
  waveform's highest instant must stay comfortably below it, or
  the inductance you designed with is not there when you need it.
- **Rated (RMS) current, Irms**: the continuous current that
  heats the part by some stated temperature rise. This is about
  averages and heat: the RMS value of your waveform, all day,
  every day.
- **DC resistance, DCR**: the winding's plain copper resistance.
  It drops voltage (I × DCR), burns power (I² × DCR), and at DC
  it is the only thing limiting current once the ramp finishes.

Worked example, our bench part: Bourns' RLB0914-471KL is 470 µH
±10 %, rated 560 mA, Isat 1.0 A, DCR at most 1.3 Ω. Run it at
its rated 560 mA DC and the winding drops up to 0.73 V and
dissipates up to 0.41 W — in a part the size of a thumbnail, that
is the temperature rise the rating is budgeting for. In a
converter switching between 0.4 A and 0.8 A, the RMS current is
about 0.61 A (over the thermal rating, marginal) while the 0.8 A
peak sits below Isat (magnetically fine): one limit passed, one
failed, and only reading both numbers tells you. Note also the
self-resonant frequency and Q in a full datasheet: above
self-resonance the part is a capacitor wearing an inductor's
label, and Q says how much of each cycle's stored energy is lost
in resistance and core.

## Two coils, one core: the transformer

Put a second winding on the same core and the flux your first
winding makes now threads the second. Changing flux induces a
voltage in any winding it threads — Faraday's law, V = N dΦ/dt —
so the same dΦ/dt appears in both windings, scaled by their
turns. That is **mutual inductance**, and a pair of windings
sharing a core on purpose is a **transformer**. The winding you
drive is the **primary**, the one that delivers power the
**secondary**; the names describe the job in a given circuit, not
the part, and many transformers can be run either way at low
voltage.

The ideal transformer's whole behaviour is one number, the
**turns ratio**:

- Voltage scales with turns: Vs/Vp = Ns/Np.
- Current scales inversely: Is/Ip = Np/Ns. Power out equals
  power in (ideal); the transformer is a gearbox, trading voltage
  for current, creating neither.
- Impedance scales with the *square*: a load Z on the secondary
  looks like Z × (Np/Ns)² from the primary. This **reflected
  impedance** is the transformer's party trick and half its
  usefulness.

Worked example. A 10:1 transformer fed with our 12 V AC bench
source delivers 1.2 V. Hang a 100 Ω load on the secondary: it
draws 12 mA and dissipates 14.4 mW. From the primary, that load
looks like 100 Ω × 10² = 10 kΩ, and the primary current is
12 V / 10 kΩ = 1.2 mA — a tenth of the secondary current, as the
gearbox promises. Now a purely hypothetical piece of
arithmetic, labelled as such because it must not become a bench
experiment: run that same transformer backwards (1:10) and
12 V in would become 120 V AC on the secondary. Do not do this
on the bench. The point of the numbers is the warning — *low
voltage in does not guarantee low voltage out* — which is why
the safety section insists on identified windings and known
ratios before anything is energised. In this chapter we step
down or stay near 1:1 on the bench, and leave step-up ratios to
the recognition sections.

The impedance square law earns its keep in audio: to match a
1000 Ω source to an 8 Ω loudspeaker you need an impedance ratio
of 125:1, hence a turns ratio of √125 ≈ 11.2:1. The speaker
still looks like 8 Ω to itself; the source sees its 1000 Ω. No
resistor could do that without burning most of the power.

Two more pieces of transformer vocabulary. The **dots** on a
schematic mark the ends of the windings that are in phase: drive
the dotted primary end positive and the dotted secondary end goes
positive too. Dots matter the moment windings are paralleled,
seriesed, or used in feedback and push-pull stages. And a
**centre tap** is a connection at a winding's midpoint, giving
two half-windings — the classic route to split supplies and
full-wave rectification, and, in the gallery below, the node
where Ethernet injects power.

One absolute rule falls straight out of V = N dΦ/dt: **a
transformer cannot pass DC.** Steady current makes steady flux,
dΦ/dt is zero, secondary voltage is zero — and meanwhile the
primary is just its winding resistance across your supply, with
the core driven into saturation for good measure. The 470 µH
inductor that was 0.18 Ω at 60 Hz is the warning label: at DC,
magnetics are nearly short circuits. Every transformer
application is therefore an AC application, whether the AC is
60 Hz mains, 100 kHz in a switch-mode supply, or a 1 MHz data
signal.

## Isolation: the other half of the transformer

A transformer couples power and signal with no wire between
primary and secondary. That absence is **galvanic isolation**,
and it is as important as the turns ratio. The secondary circuit
can float at whatever potential its own connections set; current
cannot flow from primary to secondary through the transformer
(only the tiny capacitive leakage every real device has). This
is why the bench build's secondary needs no shared ground with
the primary, why audio transformers break hum-causing ground
loops, and why the output of a properly built mains supply is
safe to touch while its input is lethal: the isolation barrier
inside is doing that work.

Isolation is a property of construction, not of the schematic
symbol. What stands between the windings is insulation —
enamel, tape, bobbin walls, potting — and the distances across
surfaces (**creepage**) and through air (**clearance**) between
primary-side and secondary-side conductors. Safety standards
specify those distances and test the result with a **hipot**
(high-potential) test: a specified voltage, often kilovolts,
applied across the barrier for a specified time. When a
datasheet says "1500 Vrms isolation", it is quoting such a test,
not inviting you to run the part at 1500 V. Recognition-level
understanding is the goal here: isolation ratings are real,
they are engineered, they are the reason finished equipment is
safe — and improvising your own barrier is exactly what this
chapter does not teach.

Isolation's partner concept is **safety earth**: the third pin
on a mains plug, bonded to exposed metalwork so that a fault
inside blows a fuse instead of making the case live. Earth and
isolation are different mechanisms — one provides a deliberate
fault path, the other provides no path at all — and real
equipment uses both. Your bench circuits, floating at 5 V from
an isolated supply, need neither, which is precisely the
comfortable position this book intends to keep you in. Appendix
F's ground-clip rule is the same lesson from the instrument
side: a USB scope's ground is usually mains earth through the
computer, so clipping it anywhere but circuit ground *creates*
the connection isolation was preventing.

## Real transformers: where the ideal leaks

The ideal transformer is a gearbox; the real one is a gearbox
with a flywheel, a spring and friction. Four non-idealities
explain nearly everything a real transformer does that surprises
beginners:

- **Magnetising inductance.** The primary is an inductor even
  with the secondary unloaded, and it draws **magnetising
  current** to swing the core flux each cycle. An unloaded
  transformer is not an open circuit; it idles, drawing a mostly
  reactive current. Too few turns, too small a core, too low a
  frequency or too much voltage, and the flux swing reaches
  saturation each cycle: magnetising current spikes, the part
  buzzes, heats, and may take a fuse with it. The governing
  relation for a sine wave is V = 4.44 × f × N × A × Bmax —
  voltage, frequency, turns and core area together set the peak
  flux density. A laminated core of 10 cm² with 500 turns at
  60 Hz reaches Bmax = 1.5 T at about 200 V; the same core at
  50 Hz reaches it at 167 V, which is why a transformer designed
  for 60 Hz can run hot and unhappy on 50 Hz mains, and why
  frequency is a rating, not a suggestion. Conversely, a ferrite
  core of just 1 cm² with 10 turns at 100 kHz handles 89 V at
  Bmax = 0.2 T. Frequency is size: raise f a thousandfold and
  the core shrinks to a thumbnail. That one equation is the
  entire reason switch-mode supplies are small.
- **Leakage inductance.** Not all flux threads both windings.
  The stray part behaves as a small inductor in series with each
  winding, dropping voltage under load, limiting short-circuit
  current, and ringing with capacitances when switches snap off.
  In a flyback converter it is the spike that snubbers exist to
  tame; in an audio transformer it is one of the things that
  rolls off the treble.
- **Winding resistance (copper loss).** Each winding's DCR
  drops voltage in proportion to load current — the transformer's
  output sags from its no-load value, called **regulation** —
  and burns I²R heat. A small mains transformer's secondary
  might read 12 V unloaded and 10.5 V at rated load; both
  numbers are honest, at different conditions, as always.
- **Core loss.** Hysteresis (the B–H loop area, times frequency)
  plus **eddy currents** — currents induced in the core material
  itself, fighting the flux change and heating the core.
  Laminations and ferrite's resistivity exist to strangle eddy
  currents. Core loss is present whenever the transformer is
  energised, loaded or not, which is why an idle wall transformer
  is warm: it is paying hysteresis and eddy rent sixty times a
  second.

Add switch-on **inrush**: energise a transformer at the wrong
point in the AC cycle, with remanent flux helping, and the core
saturates for the first few cycles, drawing a brief, enormous
current. It is why big transformers thump, why fuses for them
are slow-blow, and why the lights dip when certain equipment
starts. Recognition, again — but now you know the mechanism.

## Converters: magnetics with a switch

Chapter 3's flyback diode was protecting a transistor from an
inductor. Switching converters promote that arrangement to a
power supply: switch current into an inductor or transformer,
let the field collapse through a diode into a capacitor, repeat
tens or hundreds of thousands of times a second, and regulate by
adjusting the timing. Recognition level is enough here — a
power-supplies chapter is parked for another day — but four
shapes are worth naming because you will meet them in every
teardown:

![Boost converter: switch, inductor, diode, output capacitor](../images/ch13-magnetics-boost.svg)

- **Buck** (step-down): switch, inductor, diode (or second
  switch), capacitor. The inductor smooths chopped input into a
  lower DC voltage. Every point-of-load regulator on a modern
  board.
- **Boost** (step-up), drawn above: switch on, current ramps in
  L1 storing energy; switch off, the inductor insists its
  current continue, pushing through D1 into C1 at a higher
  voltage. With 5 V in, L1 = 47 µH and a 5 µs on-time, current
  ramps ΔI = V×t/L = 0.53 A per cycle. Ideal duty cycle for
  12 V out is 1 − 5/12 ≈ 58 %. Note D1's job has changed since
  Chapter 3: there the diode was a bodyguard, conducting only at
  switch-off to save the transistor; here it is the main road,
  carrying the output current every cycle. Same physics, bigger
  job — and its recovery speed and current rating now matter
  every cycle, which is why Schottky diodes live here.
- **Flyback**: a gapped-core transformer used as a coupled
  inductor. Switch on, energy stores in the gap (the secondary
  diode is reverse-biased; nothing reaches the output); switch
  off, the field collapses and delivers the energy to the
  secondary. Energy per cycle is ½LpIp²: a 470 µH primary
  ramped to 1 A stores 235 µJ, and at 50 kHz, delivering all of
  it each cycle, that is about 12 W — the scale of a phone
  charger, which is exactly where flybacks live. The flyback
  "transformer" is really an energy-storage inductor with a
  second winding; the gap is what lets it store energy without
  saturating.
- **Forward**: a true transformer, transferring energy to the
  secondary *while* the switch is on, with extra provision to
  reset the core flux each cycle so it does not walk into
  saturation. Higher power than flyback, more parts.

The thread back to Chapter 3 is direct: Recipe 3's diode across
a relay coil is a flyback converter with one cycle, delivering
its stored energy to a diode drop instead of a load. Once you
see that, every switching supply is a relay driver that learned
timing.

## The variac trap

Chapter 1 introduced the varactor with a warning: "not to be
confused with a variac, which is a mains autotransformer and
belongs to Chapter 13". This is that chapter, so here is the
variac, recognised and respected.

A variac is a **variable autotransformer**: one single winding
on a toroidal core, with a sliding brush contact that taps the
winding at a chosen point. Turn the knob and the output voltage
varies smoothly from zero to (usually) slightly above mains
voltage. It is a lovely instrument for bringing up repaired
equipment gently, and it contains a trap that has bitten
generations of technicians: **an autotransformer does not
isolate.** Primary and secondary are the same winding; the output
shares a direct connection with the mains. A variac turned down
to 12 V output is *not* a 12 V isolated supply. Precisely:
neither output lead is isolated from the mains, so the output
must be treated as mains-referenced. The common lead sits near
earth potential only if the building wiring is correct — neutral
and earth properly bonded, no reversed or faulty connections —
and that can never be assumed from the bench; the other lead
carries the tapped fraction of mains voltage on top of whatever
the common lead is doing. Turned down is not safe low voltage.
Equipment powered from a variac is mains-referenced equipment,
scope ground clips and fingers must treat it accordingly, and
the only cure is a separate isolating transformer, which is
mains work this book does not teach.

The autotransformer idea itself is sound and useful where
isolation is not required: one winding means less copper, less
core, better regulation than a two-winding transformer of the
same rating, which is why autotransformers appear in voltage
conversion and motor starting. The variac is simply its variable
form. Recognise the big knob, the brush, the single winding —
and never mistake "turned down" for "safe".

## A gallery of transformers

Transformers are one idea — windings sharing flux — stretched
over many orders of magnitude of power and frequency, from
signal transformers handling milliwatts to generator step-ups
handling hundreds of megavolt-amperes, and from 50/60 Hz iron
to ferrite running at megahertz. This gallery is for flipping
through: find the kind you have just met in the wild, read its
entry, and know what it is doing there. It runs from grams to
hundreds of tonnes. They exist; we won't touch most of them;
they are all transformers, and the turns-ratio physics of the
bench build above is the physics of every one.

| Kind | Core | Frequency | What it's for | Where you've met one |
| --- | --- | --- | --- | --- |
| Planar / PCB | Ferrite, clamped over board | 100 kHz–MHz | Isolated DC-DC conversion | Modern GaN power supplies |
| Pulse | Ferrite toroid | kHz–MHz pulses | Gate drive, signal isolation | Ethernet jack, motor drives |
| Audio | Laminated steel / nickel alloy | 20 Hz–20 kHz | Impedance matching, isolation | Microphone inputs, DI boxes |
| Ferrite power | Ferrite E, ETD, PQ shapes | 20 kHz–1 MHz | Switch-mode supplies | Every phone charger |
| Flyback | Gapped ferrite | 20–200 kHz | Energy storage + isolation | Chargers, standby supplies |
| Toroidal power | Tape-wound steel ring | 50/60 Hz | Mains step-down, low stray field | Audio amplifiers, bench supplies |
| EI laminated | Stacked E and I laminations | 50/60 Hz | Mains step-down | Wall transformers, older equipment |
| Variac | Toroidal, one winding + brush | 50/60 Hz | Variable AC voltage | Repair benches |
| Ignition coil | Laminated iron, open-ish core | Single pulses | 12 V to tens of kV spark | Every petrol engine |
| Current transformer | Steel or ferrite ring, split or solid | 50/60 Hz (and up) | Measuring large currents | Clamp meters, switchboards |
| Pole pig | Laminated steel in oil tank | 50/60 Hz | Distribution step-down | The grey can on the pole |
| Substation | Laminated steel in oil tank | 50/60 Hz | Transmission to distribution | The fenced yard with radiators |
| Generator step-up | Laminated steel in oil tank | 50/60 Hz | Generator to transmission grid | Beside every power station |

**Planar / PCB transformers.** The newest entry, and the
wildest: the windings are not wire at all but copper traces in a
printed circuit board, spiralled layer over layer, with a small
flat ferrite core clamped or screwed through slots in the board.
It sounds like a joke and it is the future arriving early.
Gallium-nitride (GaN) transistors switch efficiently at hundreds
of kilohertz to megahertz — far beyond comfortable silicon
territory — and at those frequencies V = 4.44 f N A Bmax says
the core can be tiny and the turns few enough to print. PCB
windings are repeatable to the micron, cool well, and never need
a winding machine; their enemies are parasitic capacitance
between those broad overlapping traces and plain copper
resistance. Grams in weight, megahertz in operation, and the
same Faraday's law as everything below.

**Pulse transformers.** Small ferrite toroids that pass pulses,
not power: driving a MOSFET gate that floats at a wild potential,
triggering thyristors, coupling digital signals across an
isolation barrier. Their design currency is the volt-second
product — how much V×t a pulse can apply before the core
saturates and the pulse droops. The ones you have definitely
met are hiding in every Ethernet port: each twisted pair couples
through a 1:1 pulse transformer (the "magnetics" in the jack),
providing the 1500 Vrms isolation the Ethernet standard requires
between cable and circuitry, rejecting common-mode noise, and —
through centre taps — carrying Power-over-Ethernet DC. A 1:1
transformer that changes nothing but the ground reference, and
the network would not be safe without it.

**Audio transformers.** The hi-fi elder statesmen. A microphone
or line transformer matches impedances (the 1000 Ω to 8 Ω square
law above), balances signals, and breaks ground loops. Good
ones are big and expensive for a reason you can now compute: at
20 Hz the magnetising inductance must present a reactance well
above the source impedance or it shunts the bass away. Against
600 Ω that means Lm well above 600/(2π×20) ≈ 4.8 H — henries,
not millihenries — which means many turns on a generous core of
high-permeability nickel alloy, wound carefully so leakage
inductance and winding capacitance do not strangle the treble.
Bass is bought with iron and copper; there is no cleverness
discount.

**Ferrite power transformers.** The switch-mode workhorse:
E, ETD, PQ and pot cores of power ferrite, switching at tens to
hundreds of kilohertz. Higher frequency is the whole trick —
from V = 4.44 f N A Bmax, doubling f halves the turns-times-area
needed for the same voltage, so a 100 kHz supply's transformer
is a fraction the size of a 60 Hz one of the same power, even
though ferrite's Bsat is a quarter of steel's. The limits move
elsewhere: core loss climbs with frequency, and copper suffers
skin effect, current crowding to the wire's surface, answered
with litz wire and foil windings.

**Flyback transformers.** Covered with the converters above:
gapped ferrite, energy stored in the gap, delivered on the
off-stroke. Recognise them by the gap (sometimes visible as a
spacer between core halves), the chunky primary, and the
company they keep — a switch transistor on one side, a fast
diode on the other.

**Toroidal power transformers.** A ring of tape-wound steel,
windings threaded around it: the doughnut in audio amplifiers
and bench supplies. The closed ring keeps flux contained, so
stray field and hum pickup are low, and efficiency is high. The
price: no air gap and low reluctance mean switch-on inrush can
be savage, and winding one requires passing the wire through the
hole every turn, which is why they cost more than EI types.

**EI laminated mains transformers.** The classic: E-shaped and
I-shaped steel laminations stacked alternately around a bobbin,
the heavy cube in every wall transformer and older piece of
equipment. Cheap, rugged, tolerant of abuse, and sized by
60 Hz physics — which is to say, big and heavy for its watts.
Recognition only in this book: the primary side is mains, and
the enclosure it came in was part of the safety system.

**Variacs.** The variable autotransformer of the trap section
above: one winding, a brush, no isolation. In the gallery
because you will meet one on any repair bench and must know what
it does not do.

**Ignition coils.** A flyback transformer in automotive dress,
and an autotransformer in many designs, with primary and
secondary sharing a connection. The primary — a few hundred
turns of heavy wire, a few millihenries — is ramped from 12 V to
several amps (the dwell), storing ½LI² of energy; the switch
(points, in the old world; a transistor under ECU control now)
snaps open, the primary voltage kicks to a few hundred volts,
and the secondary, with a turns ratio of order 1:50 to 1:100,
delivers tens of kilovolts — typically 15–30 kV — to jump the
spark plug gap. Capacitor-discharge ignition (CDI) instead dumps
a charged capacitor into the primary for a faster, hotter spark.
Either way: recognition only, and treat every lead as guilty;
the secondary can kill and the primary kick bites hard.

**Current transformers (CTs).** A transformer run as a current
gearbox: the primary is often a single turn — the conductor
itself passing through a ring core — and the secondary, with
hundreds of turns, delivers a scaled copy of the current, 5 A
or 1 A at full scale, into a **burden resistor** that turns it
back into a measurable voltage. A 100:5 CT with a 0.1 Ω burden
gives 0.5 V at 100 A primary. Split-core versions hinge open to
clamp around a conductor, which is how a clamp meter reads
current without breaking the circuit. And the safety rule that
must be recognised even if you never wire one: **never
open-circuit a CT secondary while the primary carries current.**
A current transformer will drive its secondary voltage as high
as it takes to push the scaled current through whatever is
connected; disconnect the burden and "whatever" is the
insulation, the terminals, or you, at kilovolts. The burden is
not a load the CT tolerates; it is part of the CT.

**Pole pigs.** The grey cylindrical can on the utility pole,
and the last transformer between the grid and your house.
Inside the oil-filled steel tank: a laminated core and windings
stepping distribution voltage — 7200 V is a common North
American primary — down to 120/240 V centre-tapped secondary,
a 30:1 ratio across the full 240 V secondary (60:1 to either
120 V half). Ratings run from about 10 kVA to a few hundred
kVA; a 25 kVA unit delivers about 104 A on its 240 V secondary
while drawing about 3.5 A at 7200 V, which is the entire
argument for distributing at high voltage in one worked example.
The oil insulates and cools; the bushings on top are the
creepage-and-clearance lesson at kilovolt scale; the fused
cutout beside it is the protection. Admire from the ground.

**Substation transformers.** The fenced yard of tanks,
radiators and bushings where transmission voltage (hundreds of
kilovolts) becomes distribution voltage (thousands). Ratings in
tens to hundreds of MVA, oil-filled, with cooling fins or
radiator banks — sometimes fans and pumps — because even at
99.5 % efficiency, 100 MVA throughput means half a megawatt of
heat to shed. Tap changers adjust the ratio in small steps to
regulate voltage as load changes. Same B–H loop, same copper
and core loss, same inrush; only the consequences are scaled.

**Generator step-up (GSU) transformers.** The top of the
family: beside every power station, taking a generator's output
at tens of kilovolts — 13.8 kV, 22 kV — and stepping it up to
transmission voltage, 230 kV, 345 kV, 765 kV. A 300 MVA unit at
345/13.8 kV is a 25:1 transformer carrying about 500 A on its
high-voltage side and over 12,000 A on its low-voltage side,
weighing in the region of two hundred tonnes with its oil. The
largest run to many hundreds of MVA and hundreds of tonnes,
moved by special rail cars and multi-axle trailers, drained of
oil for the journey. And it obeys V = N dΦ/dt, saturates if
overfluxed, hums at twice mains frequency from magnetostriction
— the core physically flexing with the field — exactly as the
wall transformer on your bench does. From a printed spiral of
copper weighing grams to a house-sized tank weighing hundreds
of tonnes: one family, one equation.

## Bench builds

Three builds, all inside the safety deal: DC or isolated
low-voltage AC, identified windings, current limits respected.

### Build 1 — Measure an inductance two ways

**By resonance.** Wire the 470 µH inductor in parallel with a
100 nF capacitor and drive the pair from a function generator
through a 1 kΩ resistor, scope or AC millivoltmeter across the
pair. Sweep frequency: the voltage peaks at resonance,
f = 1/(2π√(LC)) = 1/(2π√(470 µH × 100 nF)) ≈ 23.2 kHz.
Rearrange to solve for L from your measured peak and compare
with the label — expect agreement within the part's ±10 %
tolerance plus the capacitor's. No function generator? You
could try a 74HC14 Schmitt oscillator (Chapter 5) with the LC
as its timing network, but treat that as an untested experiment,
not a known substitute: this book has not verified that it
starts reliably with this LC pair or that its frequency reads
the resonance cleanly. Measuring whatever frequency it does
produce is Chapter 10 work.

**By time constant.** Drive the inductor in series with 100 Ω
from a square wave (a 555 or a microcontroller pin through a
transistor, Chapter 3 style) and watch the resistor voltage on
the scope: it is proportional to current. The exponential rise
has τ = L/R = 470 µH / 100 Ω = 4.7 µs — but include the
inductor's own DCR (up to 1.3 Ω, negligible here) and the
driver's resistance in R. Measure the time to reach 63 % of the
final value; L = τ × R. Two methods, one part, and a healthy
suspicion of any single measurement.

### Build 2 — Watch saturation happen

This is the saturation-ramp figure, live. Circuit: 5 V supply
(current limit set to about 2 A) to the 470 µH inductor, in
series with a 0.47 Ω sense resistor and an IRLZ44N MOSFET to
ground, gate driven by a 5 V pulse source — function generator,
555, or microcontroller; the IRLZ44N is logic-level, so 5 V on
the gate is a proper on — with a 10 kΩ pull-down resistor from
gate to source, so the MOSFET stays off if the pulse source is
disconnected or still booting, and a 1N4007 diode across the
inductor-and-sense-resistor series pair, cathode to the supply
side, to catch the flyback at switch-off (Recipe 3, earning its
keep). Scope across the sense resistor: 0.47 V means 1 A. The
sense resistor dissipates about 0.47 W at that 1 A, and would
see about 1.9 W if current ever reached the 2 A supply limit,
which is why the parts list asks for a 2 W or better part: the
low duty cycle below keeps average heating small, but the
rating is what stands between a slipped pulse width and a
cooked resistor.

Start with a 20 µs pulse at a low repetition rate — a few
hundred hertz, so average power stays trivial — and lengthen
the pulse slowly. The sense voltage ramps linearly at first:
dI/dt = V/L, about 10.6 mA/µs before resistance drops eat into
the 5 V. As current approaches the part's 1 A saturation
region, around 100 µs in, the ramp bends *upward*: inductance
is collapsing, so the same voltage ramps current faster. That
knee is the B–H loop's knee, seen from the circuit side. Stop
lengthening the pulse once the bend is clear; you are exploring
a cliff edge, not moving in. The diode, the current limit and
the low duty cycle are what make this a measurement instead of
a cremation — keep all three.

### Build 3 — Turns ratio and reflected load

![Turns-ratio bench: 12 V AC source, transformer, loaded secondary](../images/ch13-magnetics-transformer-bench.svg)

First, the guard against the one wiring mistake this build can
make. Identify from the datasheet or label which winding is the
intended higher-voltage winding, and feed *that* winding as the
primary: this build only ever steps down. Then prove the
identification at reduced voltage before the 12 V source goes
anywhere near it. Energise the intended primary at a few volts
only — a function generator (1 kHz suits an audio type; mains
frequency suits a power type), or a lower-voltage AC adapter —
and measure primary voltage Vp and secondary voltage Vs, both
AC volts, secondary unloaded. You must see Vs below Vp. If Vs
comes out *higher* than Vp, stop: switch off, you have the
windings the wrong way round, and feeding that arrangement
12 V would step the voltage up instead of down. Swap your
identification of the windings and repeat the reduced-voltage
check. Only once Vs < Vp is confirmed do you feed the primary
from the 12 V AC source — and check that source's label really
says AC output, not DC: a DC adapter would produce no secondary
voltage and would drive the core into saturation while cooking
the winding. Measure the actual Vp rather than trusting the
label, because an unregulated wall transformer sits high with
no load; the ratio Vs/Vp from your measured voltages is the
turns ratio Ns/Np, near enough.

Then connect the 100 Ω load and measure again: Vs sags a
little — winding resistance and leakage, the regulation of the
real-transformer section, in person. Before leaving the load
connected, check its dissipation, Vs²/100, against its rating:
at 12 V across it that is 1.44 W, which is why the parts list
specified a 2 W or better resistor. Measure primary current if
your meter allows, and check the gearbox: secondary current
Vs/100 Ω should be roughly the primary current times the
inverse ratio, plus the magnetising current that was there all
along. Finally, confirm isolation with the power off and the
meter on ohms: primary to secondary should read open circuit.
That open circuit, maintained by insulation you cannot see, is
the most important component in the chapter.

## From coils to waves

Everything so far has kept the magnetic field in a core, or at
least near a coil. Let the field go — oscillate the current fast
enough, in a structure shaped to launch rather than contain —
and the field detaches and travels. What travels is an
**electromagnetic wave**, and its portrait is one of the great
diagrams of physics:

![Electromagnetic wave: E and B fields at right angles, in phase, travelling together](../images/ch13-magnetics-em-wave.svg)

The electric field E oscillates in one plane, the magnetic
field B in the plane at right angles to it, the two in phase —
peaks together, zeros together — and the whole pattern travels
at right angles to both. Neither field is decoration on the
other: a changing E field generates a B field, a changing B
field generates an E field, and the wave is that mutual
regeneration, self-sustaining, needing no medium and no wires.
Maxwell's equations say the speed of that regeneration is fixed
by two constants of empty space: ε₀, the permittivity of free
space (about 8.854 × 10⁻¹² F/m, the constant from every
capacitor calculation), and µ₀, the permeability of free space
(about 1.257 × 10⁻⁶ H/m, the constant from this chapter's first
section). The wave speed is

c = 1/√(ε₀µ₀) = 1/√(8.854 × 10⁻¹² × 1.257 × 10⁻⁶)
  ≈ 3.00 × 10⁸ m/s.

That is the speed of light — because light is this wave, at a
frequency our eyes happen to detect. Maxwell computed it from
bench measurements of capacitors and coils and recognised the
number; it remains the most beautiful ambush in physics. The
wavelength follows from λ = c/f: at 100 MHz, in the FM band,
λ = 3.0 m; at 433 MHz, λ ≈ 69 cm; at 2.4 GHz, λ = 12.5 cm.
An antenna is a structure sized against those wavelengths to
launch or catch the wave efficiently — a quarter-wave whip at
433 MHz is about 17 cm of wire, and now you know why.

This is what every radio signal is: the spectrum allocations,
the bands, the modes — all of it is this diagram, at different
frequencies, launched by coils and conductors obeying the same
V = L dI/dt and Faraday's law as the bench builds above. The
transformer gallery ended at hundreds of tonnes; the subject
ends at the speed of light. Magnetics was never a side topic.

## Gotchas

- **DC into a transformer or inductor.** Steady current, no
  induced voltage, core saturated, current limited only by
  winding resistance. The most reliable way to cook magnetics.
- **Isat read without its footnote.** 10 % drop and 30 % drop
  are different currents wearing the same name. Peak current
  against Isat, RMS current against Irms, always both.
- **Frequency amnesia.** A transformer is rated at a frequency:
  60 Hz iron on 50 Hz, or a 100 kHz ferrite design run at
  20 kHz, saturates. V, f, N, A and Bmax travel together.
- **The variac that "only outputs 12 V".** Autotransformer, no
  isolation: neither lead is isolated, so treat the output as
  mains-referenced — the common lead is near earth only if the
  building wiring is correct, which cannot be assumed. Turned
  down is not safe low voltage.
- **Open-circuited current transformer.** The burden resistor
  is part of the device. Secondary open, voltage unbounded.
- **Scope ground clip as a second earth.** On any
  mains-referenced circuit — variac-fed equipment above all —
  the clip creates the fault. Appendix F rules, no exceptions.
- **Step-up surprises at low voltage.** A transformer run
  backwards steps up. Identified windings and known ratios
  before energising, even at 12 V.
- **Ignoring DCR.** 1.3 Ω in series with your load is a voltage
  drop and a heater. At DC it is the whole story.
- **Buzzing, hot, idle transformer.** Saturation, loose
  laminations, or core loss being paid at the wrong frequency.
  Warm is normal; too hot to hold is a message.

## Summary

Three takeaways, and they really are the chapter:

- **Turns ratios.** Voltage scales with Ns/Np, current
  inversely, impedance with the square. One number describes
  the gearbox from a 1:1 Ethernet pulse transformer to a 25:1
  generator step-up, and reflected impedance is why transformers
  match loudspeakers, antennas and power grids alike. Dots give
  phase; centre taps give midpoints; DC passes never.
- **Frequencies.** Frequency decides core size and material,
  through V = 4.44 f N A Bmax and through loss. At 60 Hz,
  steel laminations and kilograms; at 100 kHz, ferrite and
  grams; at megahertz, GaN switches and windings printed on the
  board. Reactance XL = 2πfL, hysteresis paid per cycle, eddy
  currents strangled by laminations or ferrite resistivity —
  every magnetics choice is a frequency choice first.
- **Permeability of cores.** µr is the multiplier between the
  effort you apply (H, ampere-turns) and the flux you get (B) —
  thousands in ferrite and steel, 1 in air, collapsing toward 1
  at saturation, where Bsat (about 0.3–0.55 T for ferrite,
  1.5–2.0 T for silicon steel, falling with temperature) sets
  the cliff edge. L = AL N², the B–H loop, hysteresis,
  remanence, gaps storing energy: all of it is permeability,
  behaving or failing to.

And underneath all three: V = L dI/dt, energy ½LI², isolation
as engineered absence of connection, and a safety deal that
keeps the bench at low voltage while the recognition sections
range as far as they like.

## Extensions

- Wind your own inductor: 20 turns of enamelled wire on a
  ferrite toroid or rod, measure it by both Build 1 methods,
  then add turns and verify the N² law against the core's AL.
- Repeat Build 2 with an air-core coil of similar inductance
  and confirm the ramp never bends — then compute how much
  bigger the air-core part is for the same henries, and what
  that says about why cores exist.
- Measure magnetising current: transformer primary on the 12 V
  AC source, secondary open, current measured. Then load the
  secondary in steps and separate load current from magnetising
  current in your notebook.
- Find the magnetics in equipment that is already open, or in
  battery-powered or other low-voltage equipment, and identify
  every transformer and inductor against the gallery; magnetics
  you can see from outside a closed case count too. The
  Ethernet jack's magnetics and a supply's flyback transformer
  are the usual finds. The boundary is the Preface's, unchanged:
  nothing here asks you to open anything mains-powered, so a
  sealed mains supply stays sealed — recognition from the
  outside only.
- Compute the quarter-wave antenna length for a frequency you
  listen to, and pace it out. Then ask what the coil in a
  crystal radio (Chapter 5's tank, grown up) is doing to a wave
  metres long with a ferrite rod centimetres long.

## References

Datasheet values verified December 2026; indexed in
[datasheets/manifest.md](../datasheets/manifest.md).

1. Bourns, *RLB0914 Series Radial Leaded Inductors* datasheet —
   470 µH part's rated current, saturation current and DCR.
2. Ferroxcube, *3C95 material specification* and EFD20 core
   data — initial permeability, Bsat ≈ 530 mT at 25 °C and
   ≈ 410 mT at 100 °C (10 kHz, 1200 A/m), Curie temperature,
   AL ≈ 1540 nH/turn².
3. Paul Horowitz and Winfield Hill, *The Art of Electronics*,
   3rd edition (2015) — inductors, transformers and switching
   converters at bench depth.
4. Robert W. Erickson and Dragan Maksimović, *Fundamentals of
   Power Electronics*, 2nd edition (2001) — magnetics design,
   saturation, and the converter topologies recognised here.
5. IEEE Std 802.3, Ethernet isolation requirements — 1500 Vrms
   for 60 s between cable and circuitry, met by the pulse
   transformers in the magnetics.
6. NIST, *CODATA Recommended Values of the Fundamental Physical
   Constants* (2022 adjustment) — ε₀, µ₀ and c.
7. David J. Griffiths, *Introduction to Electrodynamics* —
   electromagnetic waves and the derivation of c = 1/√(ε₀µ₀).
