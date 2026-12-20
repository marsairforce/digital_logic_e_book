# Chapter 3 — Transistor circuits cookbook

Status: draft

## Purpose

Chapter 1 used a transistor as a switch and Chapter 2 turned switches
into gates. This chapter answers the practical question left behind:
what else are all these transistors *for*?

It is a cookbook, not a ladder. Each recipe stands alone, begins with
its schematic, and can be found by thumbing through the chapter:
ingredients, method, worked values, substitutions, ways to burn it,
and a bench test. Read the recipes in order the first time if you
like; after that, raid it. Nothing later in the book depends on having
cooked every recipe, but almost every later chapter quietly uses one.

The cast, introduced as each recipe needs them: small NPN and PNP
bipolar transistors (2N3904 and 2N3906), enhancement-mode N-channel
and P-channel MOSFETs (BS170, BSS138, BSS84, and the logic-level
IRLZ44N for heavier work), one depletion-mode MOSFET (DN2530 or
LND150), and the diodes of Chapter 1 in their working clothes.
Surface-mount-only parts are called out honestly; a SOT-23 on a
breakout carrier is a perfectly respectable breadboard citizen.

## Prerequisites

- Chapter 1: diodes, BJT and MOSFET switching, base resistors, gate
  drive, saturation, heat
- Chapter 2: logic levels and what a gate output can drive

## You will need

- A 5 V supply; a 12 V supply for the motor and level-shift recipes
- 2N3904 (NPN) and 2N3906 (PNP) transistors, a few of each
- BS170 or BSS138 N-channel MOSFETs; a BSS84 P-channel MOSFET
- An IRLZ44N logic-level power MOSFET for the motor recipe
- A DN2530 or LND150 depletion-mode MOSFET for Recipe 5
- LEDs, resistors, a small relay or DC motor, 1N4148 and 1N4007
  diodes, a 5.1 V Zener diode
- A multimeter

## How to read a recipe

Every recipe gives the same five things. **Ingredients** is the parts
list. **Method** is the wiring and the reasoning, in that order.
**Worked values** puts real numbers on a real example, because a
recipe without quantities is a rumour. **Substitutions** says what
can change and what the change costs. **Ways to burn it** is the
failure list, collected from the usual ways these circuits die.
**Bench test** is how you prove yours works before trusting it with
anything you care about.

The KiCad sources for every recipe schematic live in `schematics/`
(`ch03-cookbook-*.kicad_sch`, one file per panel), so you can open
them, poke at them, and make them your own.

One standing rule from Chapter 1 applies to every recipe: ratings are
never bare numbers. A current rating comes with a temperature, a
resistance with a gate voltage, a gain with a collector current. The
worked values below quote their conditions; your substitutions should
too.

### Recipe 1 — Low-side drivers

![NPN and NMOS low-side drivers switching an LED to ground](../images/ch03-cookbook-low-side-drivers.svg)

The workhorse. The load sits between the positive supply and the
transistor; the transistor sits between the load and ground; a logic
signal turns it on. Chapter 1 built this with one LED. The recipe
generalises to anything that can live with one end on the supply:
several LEDs, a buzzer, a lamp, a small heater, the coil of Recipe 3.

**Ingredients:** 2N3904 or BS170/BSS138; LED and 150 Ω resistor as
drawn, or your load; 2.2 kΩ base resistor (BJT) or 100 Ω gate
resistor and 100 kΩ pull-down (MOSFET).

**Method:** Wire supply → load → collector (or drain); emitter (or
source) → ground. Drive the base through its resistor, or the gate
through its small resistor with a pull-down so the load is off while
the control signal is absent, floating or still booting. That
pull-down is not decoration: a floating gate is an antenna, and
Chapter 1's warning applies at full strength here.

**Worked values:** The drawn LED drops about 2 V, leaving 3 V across
150 Ω: 20 mA. The 2N3904 needs, at forced gain 10, 2 mA of base
current; 2.2 kΩ from 5 V delivers (5 − 0.7) / 2200 ≈ 2.0 mA. The
transistor saturates at Vce(sat) ≤ 0.2 V at 10 mA collector current
(≤ 0.3 V at 50 mA), so it dissipates at most 20 mA × 0.3 V = 6 mW:
stone cold. Scale the load to 100 mA — five LEDs in parallel, each
with its own resistor, never one shared resistor — and the base needs
10 mA, so the base resistor falls to about 430 Ω and the logic output
driving it must honestly supply 10 mA. That is the moment to switch
to the MOSFET version: the gate takes no steady current at all.

The MOSFET numbers deserve care. A BS170 is a 60 V, 0.5 A part, but
its Rds(on) is specified only at Vgs = 10 V (max 5 Ω); at 5 V gate
drive it works typically — threshold is 0.8–3.0 V — but the datasheet
does not guarantee the resistance. For a guaranteed 5 V design use a
part specified there: a BSS138 (max 6 Ω at Vgs = 4.5 V, 0.22 A) for
small loads, or an IRLZ44N (max 25 mΩ at Vgs = 5 V) when the load is
measured in amps. At 20 mA even 6 Ω drops only 0.12 V; at 2 A the
IRLZ44N drops 50 mV and dissipates 0.1 W. Choose by arithmetic, not
by habit.

**Substitutions:** Any small NPN with collector current rating
comfortably above the load; any N-channel MOSFET whose Rds(on) is
specified at your gate voltage. A buzzer or lamp replaces the LED and
its resistor — check whether it is polarised, and what current it
actually draws, measured, not guessed.

**Ways to burn it:** Omitting the base resistor (the base-emitter
junction is a diode; 5 V across a diode is a cremation). Sharing one
resistor between parallel LEDs (the warmest LED hogs the current —
Chapter 1's parallel-diode trap). Driving a MOSFET gate with no
pull-down and watching the load glow during reset. Believing a
headline current rating without its temperature: the 2N3904's 200 mA
and 625 mW are at 25 °C ambient, derating 5 mW/°C.

**Bench test:** Drive IN from 5 V and ground alternately. Measure the
load current and the voltage across the transistor. BJT: Vce near
0.2 V. MOSFET: Vds = I × Rds(on), small. If the transistor is warm at
these currents, it is not saturated — find out why before scaling up.

### Recipe 2 — High-side drivers

![PNP high-side driver and PMOS high-side driver with NPN level shift](../images/ch03-cookbook-high-side-drivers.svg)

Sometimes the load must sit on ground: a common-anode LED display, a
module with its own ground-referenced inputs, anything whose negative
terminal is already spoken for. Then the switch goes in the positive
lead, and the transistor is PNP or P-channel.

**Ingredients:** 2N3906 or BSS84 (small loads) / a P-channel power
MOSFET (larger); 2.2 kΩ base resistor; for the level-shifted version,
a 2N3904 and 10 kΩ gate pull-up; for Recipe 2c, a 2N3904 predriver
and 10 kΩ, 4.7 kΩ and 100 kΩ resistors.

**Method:** PNP version: emitter to +5 V, collector to the load, load
to ground. The control signal is active low — pull the base down
through its resistor to turn on, let it rise to the supply to turn
off. Note what "off" requires: the base must reach the emitter's
voltage. A 5 V logic output driving a PNP on a 5 V rail can do that.
The same logic output cannot turn off a PNP or PMOS whose emitter or
source sits on 12 V: 5 V at the gate is still 7 V below the source,
so the device stays on. That is the level-shift problem, and Recipe
2b is its cure: a 10 kΩ resistor pulls the PMOS gate up to its own
12 V rail (off), and a small NPN, driven by the 5 V logic, pulls the
gate down to ground to turn on. The NPN's collector must withstand
12 V — a 2N3904 is a 40 V part, comfortable — and the gate sees the
full 12 V swing, so check the PMOS gate rating (±20 V is typical,
±12 V exists; read yours).

**Worked values:** The PNP LED driver mirrors Recipe 1: 20 mA load,
2 mA base current through 2.2 kΩ, Vce(sat) ≤ 0.25 V at 10 mA
(≤ 0.4 V at 50 mA) for the 2N3906. The BSS84 PMOS is a −50 V,
−0.13 A part with Rds(on) max 10 Ω at Vgs = −5 V: fine for an LED or
a small display digit, dropping 0.2 V at 20 mA, wrong for a motor.
In Recipe 2b, the 10 kΩ pull-up passes 12 V / 10 kΩ = 1.2 mA when
the NPN is on; the NPN needs 0.12 mA of base current at forced gain
10, so a 10 kΩ base resistor from 5 V is generous.

#### Recipe 2c — Logic-high high-side drive

![PNP high-side driver with NPN predriver, logic high turns the LED on](../images/ch03-cookbook-high-side-logic-high.svg)

Recipe 2a works, but it asks for a logic *low* to turn the load on,
and sooner or later that inversion bites: the enable signal is high,
the LED should be lit, and the PNP wants the opposite. The cure is
the most quietly ubiquitous pattern in discrete design — put a small
NPN in front of the PNP to do the inverting for you. You will meet
this pair everywhere: driving lamps, relays and buzzers from
microcontrollers, switching a rail to a peripheral, level-shifting
into a higher-voltage load. It is worth recognising on sight, and
worth having in your fingers early, because half the discrete
circuits you will ever read are this recipe wearing a hat.

**Ingredients:** 2N3906 (Q1, the high-side switch), 2N3904 (Q2, the
predriver), LED and 150 Ω as drawn, 10 kΩ base-emitter pull-up,
2.2 kΩ base resistor, 4.7 kΩ input resistor, 100 kΩ input pull-down.

**Method:** Q1 sits above the load exactly as in Recipe 2a: emitter
to +5 V, collector to LED and resistor, resistor to ground. The
difference is who pulls Q1's base down. Not the logic signal — Q2
does, through the 2.2 kΩ resistor, collector to that resistor,
emitter to ground, base driven from IN through 4.7 kΩ. IN high turns
Q2 on, Q2 drags Q1's base down, Q1 turns on: **logic high, LED on.**
IN low (or floating — the 100 kΩ pull-down sees to that) leaves Q2
off, and the 10 kΩ resistor between Q1's base and emitter holds the
base at the rail, Veb = 0, firmly off. That pull-up is not optional
garnish: without it Q1's base floats when Q2 is off, and a floating
base finds leakage paths and half-turns-on.

Notice what Q2 is: an inverter. Chapter 2 built gates out of exactly
this stage, and here it is again doing the same job — one inversion
in Q2, a second in the active-low PNP, and the two cancel. A
high-side switch that obeys a logic high is two NOT gates in a trench
coat.

**Worked values:** The LED wants about 20 mA, so at forced gain 10
Q1 wants about 2 mA of base current. The 2.2 kΩ resistor sees the
rail minus Q1's Veb (~0.7 V) minus Q2's Vce(sat) (~0.2 V):
(5 − 0.7 − 0.2) / 2200 ≈ 1.9 mA, of which the 10 kΩ pull-up skims
0.7 / 10000 = 0.07 mA. Close enough to forced gain 10; Q1 saturates
at Vce(sat) ≤ 0.25 V and stays cold. The logic output, meanwhile,
only supplies Q2's base current: (5 − 0.7) / 4700 ≈ 0.9 mA. That
division of labour — logic whispers, predriver pulls, PNP carries —
is the whole point, and it scales: a hungrier load gets a bigger Q1
and a smaller base resistor, and the logic side never notices.

It also cures Recipe 2b's problem with BJTs. Put Q1's emitter on
+12 V and nothing about the logic side changes: Q2's collector simply
sees 12 V when off (a 2N3904 is a 40 V part), the pull-up still holds
Q1 off against its own rail, and only the base resistor resizes —
(12 − 0.7 − 0.2) / 1.9 mA ≈ 5.8 kΩ, so 5.6 kΩ — along with the LED
resistor. No gate-voltage rating to check, because there is no gate.

**Substitutions:** A P-channel MOSFET for Q1 with Q2 pulling its gate
down is Recipe 2b — same pattern, different switch. For amps of load,
Q1 becomes a power PNP or PMOS and the base/gate resistor arithmetic
above is redone for its drive needs; Q2 stays a small transistor.

**Ways to burn it:** Omitting the 10 kΩ pull-up (Q1 never quite turns
off, or turns itself on). Omitting the input pull-down and letting a
floating IN during reset light the load. A base resistor too large,
so Q1 loiters in the linear region and heats. Swapping Q1 and Q2's
types — the circuit then does nothing, politely, forever.

**Bench test:** IN high: LED on. IN low: LED off. IN disconnected:
still off. Measure Q1's base node in both states — about 4.3 V on,
5 V off — and Vce across Q1 when on, near 0.25 V. Then move Q1 to a
12 V rail with the resized resistors and repeat; the logic side
should not care.

**Substitutions:** Common-anode seven-segment displays are this
recipe's home turf: one PNP or PMOS per digit, segments sunk by
low-side drivers or a decoder. For amps of load current, a P-channel
power MOSFET with Rds(on) specified at your gate swing; check
whether the part is still in production before designing it in —
P-channel power parts churn faster than their N-channel cousins.

**Ways to burn it:** Forgetting the signal inverts. Leaving a PNP
base floating (it will find a way to conduct). Driving a 12 V PMOS
gate directly from 5 V logic and discovering the load never turns
off. Exceeding Vgs(max) in the level-shifted version when the rail
is 24 V instead of 12 V — then the gate needs a divider or a Zener
clamp, which is Recipe 6's territory.

**Bench test:** Confirm off means off: load current zero with IN
high (PNP) or low (level-shifted). Measure the voltage across the
transistor when on, and the gate voltage in both states of Recipe
2b: 12 V and ~0 V, never floating in between except in transit.

### Recipe 3 — Inductive loads: relays, solenoids and motors

![Relay and motor drivers with flyback diodes](../images/ch03-cookbook-inductive-loads.svg)

A coil is an inductor, and an inductor's one rule is that its current
cannot stop instantly. Switch off a relay coil or a motor with no
path for that current and the voltage at the transistor flies
negative — tens or hundreds of volts — until something conducts.
That something is usually the transistor, destructively, in
avalanche. The flyback diode is the path: wired across the coil,
cathode to the positive side, it does nothing while the load is on
and carries the coil current in a loop while it decays at switch-off.

**Ingredients:** Logic-level MOSFET (IRLZ44N for motors, BSS138 for
small relays) or 2N3904 for a small relay; 1N4007 flyback diode (a
1N4148 suffices for small relay coils); the relay or motor; a supply
that can honestly deliver the load current.

**Method:** Recipe 1's low-side driver, plus the diode directly
across the coil, physically close to it. Size the transistor for the
coil current — measure the coil resistance and divide: the common
5 V module relay coil is about 70 Ω, so about 71 mA, which a 2N3904
handles with 7 mA of base current or a BSS138 handles without
thinking. Motors are ruder: running current is a polite fiction, and
the current that matters is **stall current** — rotor held still,
back-EMF zero, current set by winding resistance alone, often five
to ten times the running figure. Measure the winding resistance,
divide the supply by it, and size transistor, diode and supply for
that. Speed control is **PWM** — pulse-width modulation — into the
gate. Instead of lowering the supply voltage, switch the load fully
on and fully off many times a second; the fraction of each cycle
spent on is the **duty cycle**, and the load, which cannot follow
the switching, responds to the average: 50% duty from a 12 V supply
behaves like about 6 V, with the transistor either saturated or off
and therefore cool either way. It is the same trick Chapter 4's
Class D amplifier and Chapter 14's timer outputs use. At PWM
frequencies the flyback diode conducts every cycle,
so its recovery and current rating matter; a Schottky diode earns
its lower drop here.

**Worked values:** A small 12 V motor with 6 Ω windings stalls at
2 A. An IRLZ44N at 25 mΩ max (Vgs = 5 V) drops 50 mV and dissipates
0.1 W at stall — no heatsink, no drama. A TIP120 Darlington in the
same socket drops up to 2 V at 3 A (Recipe 4) and dissipates watts:
the Darlington's era ended when logic-level MOSFETs arrived, and
this recipe is why. The flyback diode must carry the full load
current at the instant of switch-off, decaying from there; a 1N4007
(1 A average, 30 A surge) covers relay coils and small motors, and
its 1000 V reverse rating is absurd overkill that costs nothing.

**Substitutions:** A relay's contacts are a separate circuit from its
coil: contact rating, load type (resistive versus inductive versus
lamp inrush) and isolation are the relay datasheet's business, and
contact ratings vary wildly between look-alike relays — read the
marking on yours, not a listing. Separate supplies for logic and
motor, grounds joined at one point, cure most "the microcontroller
resets when the motor starts" hauntings.

**Ways to burn it:** Omitting the flyback diode, or fitting it
backwards (a short across the supply through the transistor).
Sizing for running current and meeting stall current. Trusting a
transistor's avalanche rating as a design plan — it is a survival
specification, not an operating mode. PWM-ing a relay (it will buzz,
chatter and eat its contacts; relays are on/off devices).

**Bench test:** Relay: hear the click, measure coil current, confirm
the transistor stays cold. Motor: measure running current, then —
briefly, with a current-limited supply — stall current. With an
oscilloscope (Appendix F), watch the drain at switch-off: with the
diode, a clean step to one diode drop above the rail; without it,
the spike that kills.

### Recipe 4 — Followers and current boosters

![Emitter follower and Darlington pair](../images/ch03-cookbook-followers.svg)

A follower trades voltage for current: the output follows the input,
one junction drop behind, but can deliver far more current than the
input source could. It is the recipe behind every "the DAC can only
drive 2 mA but the load wants 50" problem, and — biased properly,
which is Chapter 4's business — behind audio output stages.

**Ingredients:** 2N3904 for the follower; two transistors for the
Darlington, or a TIP120; a 2N3904 and a 2N3906 for the Sziklai pair;
load resistor; base resistor sized for the input source.

**Method:** Emitter follower: collector to supply, input to base,
output from emitter across the load. The emitter sits one Vbe
(~0.7 V) below the base, and the load current is hFE times the base
current. The source follower is the MOSFET twin: drain to supply,
gate in, source out, sitting Vgs below the gate — a larger and less
predictable drop, in exchange for zero input current. A **Darlington
pair** cascades two followers: Q1's emitter drives Q2's base,
collectors common. Gains multiply (hFE of 1000 or more), input
current shrinks to a whisper, and the price is two junction drops:
the output sits ~1.4 V below the input, and saturation, when used as
a switch, cannot go below about a volt. The **Sziklai pair** (Recipe 4c, below) keeps the multiplied gain
with only one junction drop and saturates lower; it is the
connoisseur's Darlington.

**Worked values:** A follower delivering 50 mA to a load needs, at
hFE = 100 (the 2N3904 guarantees 100–300 at 10 mA, minimum 60 at
50 mA), under 1 mA of base current. A TIP120 Darlington guarantees
hFE ≥ 1000 at 0.5 A and at 3 A, so 3 A of load needs 3 mA of base
drive — but Vce(sat) can reach 2.0 V at 3 A and Vbe(on) 2.5 V, so on
a 5 V rail the load sees at most 3 V and the transistor dissipates
up to 6 W. Compare Recipe 3's MOSFET before reaching for one.

#### Recipe 4c — The Sziklai pair

![Sziklai complementary feedback pair as a follower](../images/ch03-cookbook-sziklai.svg)

The Darlington's price is structural: two base-emitter junctions in
series, ~1.4 V of drop, and saturation that cannot get within about
a volt of the rail. The Sziklai pair — also called the complementary
feedback pair, after its inventor George Sziklai — gets the same
multiplied gain for one junction drop, by using one transistor of
each type and a small local feedback loop.

**Ingredients:** 2N3904 (Q1, input), 2N3906 (Q2, output), 10 kΩ base
resistor, load. For heavier loads Q2 grows into a power PNP and Q1
stays small.

**Method:** Q1's base is the input. Q1's collector drives Q2's base.
Q2's emitter goes to the +rail, and Q2's collector ties back to Q1's
emitter — that joined node is the output. Read it as one big NPN
transistor: base = Q1's base, collector = Q2's emitter (the rail),
emitter = the output node. When the input rises, Q1 conducts, pulls
Q2's base down, Q2 conducts hard and lifts the output — which lifts
Q1's emitter, throttling Q1. The pair settles with the output one
Vbe below the input, exactly like the single follower of Recipe 4a,
but with the current gain of two transistors. The mirror version —
PNP input, NPN output, rail at the bottom — behaves as one big PNP.

**Worked values:** Gain multiplies as with the Darlington: hFE of
100 in each device is a nominal 10,000, so a 50 mA load asks about
5 µA of the input — in practice leakage and the base resistor set the
floor, but the input source will never notice the load. The drop is
the headline: output ≈ input − 0.7 V, against the Darlington's
−1.4 V. Used as a switch with the base driven from the rail, the
Sziklai output can climb to within roughly a junction drop of the
rail where a Darlington stalls a volt or more short — and driven
hard, Q2 itself can saturate at a few hundred millivolts, something
a Darlington's output transistor can never do because its base is
held a junction above its emitter. On a 5 V rail that recovered volt
is a fifth of your supply. Q2 carries essentially all the load
current and dissipates (rail − output) × load current, so Q2 is the
one that gets warm and the one you size.

**Substitutions:** There is no Sziklai in a can the way the TIP120 is
a Darlington in a can; you build it from two discretes, which is
also its freedom — Q2 can be any PNP that fits the load. An optional
1–10 kΩ resistor between Q2's base and the rail helps it turn off
cleanly and swallows leakage. In Chapter 4 this pair returns as the
complementary-feedback output stage of audio amplifiers, where the
single junction drop and low saturation are exactly what an output
stage wants.

**Ways to burn it:** The local feedback loop that makes it clever
also makes it eager to oscillate, especially into capacitive loads
or on long leads; a small resistor in Q1's base (the drawn 10 kΩ
for a follower, 100 Ω or so when switching) is cheap insurance, and
keep the Q1–Q2 loop physically tight on the breadboard. Expecting
Darlington-style turn-off behaviour — stored charge still has to go
somewhere. Forgetting that Q2, not Q1, needs the current rating and
the heatsink.

**Bench test:** Sweep the input slowly and record the output: a
straight line 0.7 V behind, where the Darlington beside it sits
1.4 V behind. Measure the input current at a known load current to
see the multiplied gain. Then drive the base from the rail through
a resistor with an LED load and compare how close to the rail each
pair's output gets.

**Substitutions:** Followers make fine level shifters of exactly one
junction drop, and fine buffers for wimpy references — with the drop
accounted for. A resistor from base to ground (or a current source,
Recipe 5) keeps a follower honest when the load can disconnect.

**Ways to burn it:** Expecting a follower to reach the rail (it
cannot; the drop is structural). Oscillating into capacitive loads —
a small base resistor, 100 Ω, is cheap insurance. Forgetting the
Darlington's slow, soft turn-off: stored charge in Q2 has nowhere
quick to go, so Darlingtons are poor fast switches. A bleed resistor
across Q2's base-emitter helps.

**Bench test:** Sweep the input slowly, record output: a straight
line offset by the junction drop(s), until the load current or the
rail runs out. Measure input current to confirm the gain you
actually got.

### Recipe 5 — Constant-current sources and sinks

![BJT current sink with Zener reference and depletion-MOSFET current source](../images/ch03-cookbook-current-sources.svg)

LEDs want a current, not a voltage (Chapter 1's exponential saw to
that). A constant-current sink delivers a set current regardless of
supply wobble or LED drop, which is why LED strings, battery
discharge testers and bias circuits all use one.

**Ingredients:** 2N3904, 5.1 V Zener, 10 kΩ bias resistor, emitter
resistor R_E; or a DN2530/LND150 depletion MOSFET and source
resistor R_S; the LED string.

**Method:** BJT version: hold the base at a fixed voltage (the
Zener), put a resistor in the emitter, and the emitter current is
forced to (Vz − Vbe) / R_E. The collector — and the LED string above
it — gets essentially that current, whatever voltage is left over,
as long as the transistor stays out of saturation. Depletion-MOSFET
version: a depletion device conducts at Vgs = 0 and turns off as the
gate goes negative, so tying the gate to the bottom of a source
resistor makes it bias itself: current through R_S pulls the source
positive, gate-source voltage goes negative, and the pair settles
where the device curve and the resistor agree. Two components, no
reference, no supply sensitivity worth mentioning.

**Worked values:** BJT sink for 20 mA: (5.1 − 0.7) / R_E = 0.020
gives R_E = 220 Ω, dissipating I²R = 88 mW — a quarter-watt part is
comfortable. Note why the drawing runs from +12 V: a 5.1 V Zener
cannot be biased from a 5 V rail, so that reference needs a higher
rail, or a lower-voltage substitute — two silicon diodes (~1.4 V,
giving R_E = 35 Ω for 20 mA) or an LED. The arithmetic is the
recipe; the reference is a substitution. Depletion version: an LND150 passes 1–3 mA at
Vgs = 0 — a 3:1 spread, so "about a milliamp" is the honest claim
without selection; source resistance trims it down from there. A
DN2530 is specified at *at least* 200 mA at Vgs = 0, which makes it
a switch that starts on, not a current regulator, until R_S and
measurement civilise it. Both are 300–500 V parts, which is why
depletion devices haunt high-voltage start-up circuits.

**Substitutions:** The NSI50010 constant-current regulator of
Chapter 1 is this recipe in a two-terminal package (7–13 mA). A
current *source* (load to ground) is the mirror: PNP with emitter
resistor to the rail, or P-channel depletion device where available.

**Ways to burn it:** Running out of compliance voltage — the sink
needs Vce plus the R_E drop plus the LED string drop inside the
rail, or the current sags and the recipe "doesn't work". Dissipation:
the transistor eats every volt the load doesn't, times the current;
a 20 mA sink dropping 10 V dissipates 200 mW, near a small
transistor's comfort limit. Expecting precision from an unselected
depletion device.

**Bench test:** Vary the supply ±20% and confirm the LED current
barely moves. Measure the voltage across R_E or R_S: that divided by
the resistance is your current, no series meter required.

### Recipe 6 — Protection and power switching

![PMOS reverse-polarity guard and load switch with soft start](../images/ch03-cookbook-protection.svg)

**Ingredients:** P-channel MOSFET sized for the load current with
Rds(on) specified at your voltage; 10 kΩ gate pull-up; 2N3904 for
the enable input; optional capacitor for soft start; a fuse and/or
TVS diode as the threat requires.

**Method:** Reverse-polarity guard: a series diode protects against
a reversed battery and costs its forward drop forever. A P-channel
MOSFET, wired with drain to the battery, source to the load and
gate to ground, is the "ideal diode": correctly connected, the body
diode conducts first, lifting the source, gate-source voltage goes
negative, the channel turns on and shorts the body diode with
milliohms. Reversed, the body diode blocks and the gate sits above
the source, so the channel stays off. The drop at 2 A through a
50 mΩ device is 0.1 V and 0.2 W, against a Schottky's ~0.45 V and
0.9 W. Orientation is everything: body diode must point from battery
to load, which for a discrete PMOS means drain toward the battery —
backwards from intuition, so draw it, check it, then check it again.

Load switch: Recipe 2b with manners. The PMOS switches a rail to a
subcircuit under logic control; a capacitor between gate and source
slows the turn-on, so downstream capacitance charges gently instead
of gulping inrush current and browning out the supply. Gate
protection: if the rail can exceed the gate rating, a Zener diode
gate-to-source clamps Vgs; the pull-up resistor limits its current.

Know what each protector does not do. A **fuse** protects wiring
from fire, slowly; it will not save a transistor. A **TVS diode**
(Chapter 1) eats voltage transients and ignores steady overvoltage
until it cooks. A **crowbar** — a thyristor or transistor that
deliberately shorts a rail gone high, blowing the fuse — protects
loads from a failed regulator, at the cost of the fuse and the
afternoon. Choose by threat, not by habit.

**Worked values:** Soft start: gate pull-up 10 kΩ and gate-source
capacitor 100 nF give a time constant of 1 ms; the output rail rises
over a few milliseconds instead of microseconds, and inrush into
100 µF of downstream capacitance falls from amps to roughly
C × dV/dt = 100 µF × 5 V / 2 ms = 0.25 A. Size the PMOS for load
current at temperature, and check its safe operating area if the
soft start is slow and the load is heavy — linear-mode dissipation
during the ramp is real.

**Substitutions:** An N-channel MOSFET in the ground lead is a
cheaper reverse guard where a floating ground is acceptable — often
it is not. Dedicated ideal-diode controller ICs exist for serious
currents; the discrete version covers bench and battery work.

**Ways to burn it:** PMOS fitted source-to-battery (body diode then
conducts in reverse and the "protection" is a wire). Gate left
floating. Soft-start capacitor so large the MOSFET spends its life
in the linear region cooking. TVS chosen by stand-off voltage alone
— Chapter 1's SMBJ5.0A lesson: read the clamping voltage at the
current you fear.

**Bench test:** Reverse the supply through a current-limited bench
supply first, not a battery: current should be leakage, not smoke.
Then correct polarity, full load, measure the drop across the PMOS.
For the load switch, scope the output rise with and without the
capacitor.

### Recipe 7 — Interfacing leftovers: open-collector and wired-OR

![Open-collector output and wired-OR shared line](../images/ch03-cookbook-open-collector.svg)

An open-collector (or open-drain) output can only pull down. The
pull-up resistor — yours to choose — pulls up, to a voltage you
choose. That one fact buys three tricks: level shifting (pull up to
12 V from a 5 V logic signal, transistor voltage rating permitting),
shared lines (several outputs, one pull-up: any device pulling down
wins, which is wired-OR for active-low signals), and driving loads
that are themselves the pull-up, like an LED to the rail.

**Ingredients:** 2N3904 or BSS138 per output; one pull-up resistor
per line; base resistors as Recipe 1.

**Method:** Collector to the line, emitter to ground, base driven as
usual. The pull-up sets the high-state current and the rise time:
the line capacitance charges through it, so a weak pull-up on a long
line makes slow rising edges, while a strong pull-up wastes current
and demands more sink current from whichever transistor is on.

**Worked values:** Pull-up 4.7 kΩ to 5 V: sink current when on is
about 1 mA, trivial for the transistor; rise time into 100 pF of
line and input capacitance is roughly 2.2 × R × C ≈ 1 µs — fine for
buttons and status lines, sluggish for clocks. Pull up to 12 V
instead and the same circuit translates 5 V logic to a 12 V input,
with the transistor's 40 V rating standing guard. I²C, met properly
in Chapter 7, is this recipe standardised: open-drain outputs, one
pull-up pair, wired-OR arbitration.

That standardisation has a famous child worth naming now, because
you will need it the first time a 3.3 V peripheral meets a 5 V
microcontroller (or the reverse): the **BSS138 bidirectional level
shifter**. One small MOSFET per line, gate tied to the 3.3 V rail,
source to the low-voltage side, drain to the high-voltage side, a
pull-up on each side — and the body diode plus the open-drain trick
above shift signals in both directions with no direction pin and no
code. It is this recipe's finest application, and it gets its full
treatment, with the I²C bus it serves, in Chapter 7.

**Substitutions:** Open-drain MOSFETs (BSS138) remove the base
current and saturate lower. Comparator outputs are usually
open-collector for exactly these reasons.

**Ways to burn it:** Forgetting the pull-up (the line floats and
reads as whatever the room's wiring suggests). Two push-pull outputs
tied together instead of open-collector — that is a fight, not a
bus. Pulling up beyond the transistor's voltage rating, or beyond
the receiving input's.

**Bench test:** Toggle each input alone and together; the line is
high only when every output is off. Scope the rising edge and
compare with 2.2RC.

## Summary

- Low-side for loads that can sit on the supply, high-side for loads
  that must sit on ground; level-shift the gate when the rail
  outruns the logic. An NPN predriver in front of a PNP high-side
  switch (Recipe 2c) makes logic high mean on — two inversions that
  cancel, and a pattern you will meet everywhere.
- Inductive loads get a flyback diode, sized for stall current, not
  running current. Logic-level MOSFETs ended the Darlington's reign
  as a power switch.
- Followers trade a junction drop for current gain; Darlingtons
  multiply gain and drops together; Sziklai pairs keep one drop.
- A fixed base voltage plus an emitter resistor is a current sink;
  a depletion MOSFET with source resistance is a two-part current
  source — with a spread you must respect.
- A PMOS wired drain-to-battery is an ideal diode; fuses, TVS diodes
  and crowbars each answer a different threat.
- Open-collector outputs pull down only, and that limitation is a
  feature: level shifting and wired-OR come free.

## Extensions

- Cook Recipe 1 with a buzzer and a lamp, measuring actual current
  against the label.
- Build the level-shifted high-side driver on 24 V and add the gate
  clamp it then needs.
- Put a current sink (Recipe 5) under a string of LEDs and vary the
  supply while logging current: your first regulation curve.
- The discrete Schmitt trigger of Chapter 2 and the amplifiers of
  Chapter 4 are this chapter's recipes with feedback; notice which
  ingredients repeat.

## References

Datasheet values verified December 2026; indexed in
[datasheets/manifest.md](../datasheets/manifest.md).

1. onsemi, *2N3904 — NPN General-Purpose Amplifier*, 2N3904/D Rev. 3
   (October 2024).
2. onsemi, *2N3906 — General Purpose Transistors, PNP Silicon*,
   2N3906/D Rev. 4 (February 2010).
3. onsemi, *BS170 — Small Signal MOSFET*, BS170/D Rev. 7
   (November 2017).
4. onsemi, *BSS138 — N-Channel Logic Level Enhancement Mode FET*,
   BSS138/D Rev. 7 (April 2024).
5. onsemi, *BSS84 — P-Channel Enhancement Mode FET*, BSS84/D Rev. 5
   (October 2021).
6. Infineon, *IRLZ44NPbF*, Rev. 2.1 (12 August 2026) — Rds(on) at
   Vgs = 5 V and 4 V.
7. onsemi, *TIP120–TIP127 — Plastic Medium-Power Complementary
   Silicon Transistors*, TIP120/D Rev. 10 (June 2024).
8. Microchip, *DN2530 — N-Channel Depletion-Mode Vertical DMOS FET*,
   DS20005451A (2016).
9. Microchip, *LND150/LND250 — N-Channel Depletion-Mode DMOS FETs*,
   DS20005454A (2018).
10. Paul Horowitz and Winfield Hill, *The Art of Electronics* —
    followers, current sources and protection at full depth.
