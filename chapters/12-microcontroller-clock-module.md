# Microcontroller clock module

## Purpose

Chapters 9 to 11 gave you a bench that counts and a clock that
drives it: the 555, a divider chain, and eight LEDs that prove the
counting works. This chapter replaces the 555 with something that
does what a 555 cannot. It is a small microcontroller module that
sits beside your bench and acts as its clock — a clock you can set
to any frequency with a knob, stop and single-step a selected burst at a
time, run for an exact number of pulses, or run for an exact number
of minutes. It shows you what it is doing on a small display, so
you never have to guess whether it is running, stopped, or set to
the frequency you think it is.

The module is a clock source and nothing else. It sends clock
pulses out to your 5 V 74HC bench circuits. It takes no 5 V signal
back from the bench: nothing on the bench drives an input on the
module. That one rule — source only — is what keeps the wiring
simple, and it is why the platform choice in this section is as
easy as it is.

What the module does, in one paragraph. In run mode it generates
a continuous clock at the frequency you set with the rotary
encoder, in 1-2-5 steps per decade — the same 1-2-5 ladder you
know from resistor values and oscilloscope knobs, so turning the
knob always lands on a round number. In stop mode it waits, and
each press of the STEP button sends a selected burst of pulses: one press,
one burst, no auto-repeat, so you can walk a counter forward one step at a
time and watch each LED change. A second push-button cycles the step size — 1, 8, 256, or 4096 pulses per press — and the display shows the current size. A RUN/STOP toggle
switch chooses the mode. Power-on is always STOP, whatever
position the toggle is in, so the module never starts clocking
your bench before you have told it to. The display shows the mode, the set frequency, and the step size at all times. Two clock outputs are
provided, with a phase-shifted second output as a supported mode
— the clock-generation section covers how that works; this
section only names it so you know the second output is there on
purpose. The normal state, most of the time, is one clock.

After this chapter you will have built a bench instrument, not
just a circuit: a programmable clock you will reach for every
time you test a counter, a shift register, or a divider chain,
and your first working microcontroller project — the bridge from
the discrete logic of this book to the microcontroller world.

## Prerequisites

- Chapters 9–10: the 5 V bench, decoupling, the 4040 divider, the
  390 counters, and the eight BCD monitor LEDs the module will
  drive. The module plugs into the bench you already built; it
  does not replace it.
- Chapter 11: what a clock is worth — frequency, accuracy, and
  drift. This chapter's honesty about its own accuracy only makes
  sense if you have read Chapter 11's ten-minute comparison.
- Chapter 2: reading a datasheet table with its conditions, and
  the Schmitt-trigger idea. You will meet datasheet numbers again
  in the first pages below, and the conditions they were measured
  under matter as much as the numbers.
- A computer with the Arduino IDE installed. No electronics
  knowledge beyond this book is assumed, and no programming
  knowledge either: the firmware is built up one small sketch at
  a time, and every line is explained where it first appears.

## You will need

Orderables below are manufacturer PDIP listings where a DIP
exists, not a fresh distributor stock snapshot (UNVERIFIED as a
current-availability claim; no live stock check is claimed). If
an orderable has changed, the function and pinout in the
datasheet revision cited are what to match, not the letters
after the number. Status is not stock: a part listed Active may
still be out of stock or on long lead on any given day. No TI
addendum dates are claimed for the parts in this list: none was
checked in the research for this chapter, and none is invented
here — re-check status at drafting time. Prices are not printed
anywhere in this list: the research prices are snapshots dated
19 November 2026 and are stale by the time you read this.

- 1 x Arduino Nano, classic (ATmega328P), Arduino A000005: the
  module's board. Breadboard-friendly, 5 V, 16 MHz. An Arduino
  Uno R3 (A000066) is the equivalent board if you already own
  one — same chip, same 5 V logic — but it does not plug into a
  breadboard, so it sits beside the breadboard on jumper wires.
  The Uno R4 Minima is NOT an equivalent here: it needs its own
  verification pass before this book can recommend it, and that
  pass has not been done. See "The board".
- 1 x USB cable to suit the board, Mini-B for the classic Nano
  (USB-B for the Uno): a data cable, not a charge-only cable. A
  charge-only cable powers the board but cannot program it, and
  the failure looks exactly like a dead board.
- 1 x 1602 LCD module, HD44780-compatible, 16 x 2 characters,
  5 V, 16-pin header, WITH a PCF8574 I2C backpack pre-soldered:
  the display. Buy the pre-soldered module if you can; buying
  the LCD and the backpack separately means 16 solder joints,
  the only soldering in this chapter. A bare LCD without a
  backpack is a different build (six MCU pins and a contrast
  potentiometer on the breadboard) and is not what this chapter
  wires. See "The display".
- 1 x potentiometer 10 kΩ: only if your LCD module has no
  backpack trimpot. Most pre-soldered backpacks carry their own
  contrast trimpot; see Build 1.
- 1 x rotary encoder, incremental, with push-switch: Bourns
  PEC11R-4215F-S0024. The push-switch is fitted but unused in
  the first firmware — it is there for later, not for now. The
  detent and pulse counts of this exact variant (24 detents,
  24 pulses) are decoded from the Bourns ordering table
  (PEC11R, REV. 04/26) in "The rotary encoder".
- 1 x pushbutton, normally-open momentary, through-hole: the
  STEP button. A second button, distinct from the Chapter 10
  RESET button.
- 1 x pushbutton, normally-open momentary, through-hole: the
  step-size cycle button, same type as STEP. Each press advances
  the size 1 → 8 → 256 → 4096 → 1; the display shows the
  current size.
- 1 x toggle switch, SPST or SPDT, through-hole: RUN/STOP. A
  slide switch is the same thing in a different shape; the
  exact type is a build choice, not a part number.
- 5 x resistor 10 kΩ, 1/4 W: external pull-ups — one each for
  the encoder A/B channels, the STEP button, the step-size cycle
  button, and the RUN/STOP toggle (DESIGN VALUES). The inputs section uses external
  pull-ups for all five, not the microcontroller's internal
  ones, which are 20–50 kΩ with no typical value specified
  (Microchip DS40002061B Rev. B, Table 30-1) — too weak against
  noise on breadboard jumpers, which is why the external 10 kΩ
  rule stands; do not print a typical value for them.
- 2 x resistor 10 kΩ, 1/4 W and 2 x capacitor 10 nF: the Bourns
  suggested RC filter for the encoder channels, one resistor
  and one capacitor per channel (DESIGN VALUES). The inputs
  section fits the filter and debounces in software as well —
  the filter takes out the contact noise, the state table
  takes out the rest.
- Breadboard or breadboards, solid-core jumper wire, male-to-
  female jumper wires for the LCD module (it sits beside the
  breadboard, not on it), 5 V regulated supply, multimeter,
  stopwatch (a phone stopwatch is fine), as in Chapters 1–2.

What you already own from earlier chapters, not a new
purchase: breadboard, jumper wire, 5 V supply, multimeter,
the SN74HC4040N, the CD74HC390E, the SN74HC14N, the
SN74HC08N and SN74HC32N, eight red LEDs with 1 kΩ resistors,
100 nF decoupling capacitors (one per IC), the Chapter 10
debouncer parts, and the 10 µF bulk capacitor. The NE555P and
its timing parts are set aside for this build: the module
takes the 555's place as the bench clock, and the 555 parts
stay in your parts box for reuse. The genuinely new purchases
are the Nano, the LCD module, the encoder, the STEP button,
the step-size cycle button, and the toggle switch. There is NO level-shifter chip on this
list. That absence is the point of the next section.

---

## Theory

### The Arduino choice: 5 V native beats 3.3 V translated

The module must drive 5 V 74HC inputs. That single requirement
decides the platform, because the two candidate platforms sit on
opposite sides of it.

A 74HC input running at 5 V demands a HIGH of about 3.5 V —
guaranteed, not typical. The number is an interpolation, so the
book prints it honestly: TI's SN74HC04 datasheet (SCLS078E,
Rev. E, Oct 2010) specifies VIH minimum 3.15 V at VCC = 4.5 V
and 4.2 V at VCC = 6 V, and Nexperia's 74HC04 (Rev. 8, 10 Aug
2021) agrees exactly. Both points sit on 0.70 x VCC, so at
VCC = 5 V the guaranteed threshold is 0.70 x 5 V = 3.5 V
(DERIVED ESTIMATE — an interpolation between two specified
points on the same ratio, not a datasheet line). Below 3.5 V
the datasheet promises nothing. A 74HC input driven at 3.4 V
is out of specification even if the particular chip on your
bench happens to switch.

An Arduino output at 5 V clears that bar with room to spare.
The ATmega328P datasheet (Microchip DS40002061B) specifies
VOH minimum 4.2 V at IOH = -20 mA with VCC = 5 V, and VIH
minimum 0.6 x VCC = 3.0 V at 5 V for its own inputs. The
arithmetic, worst case against worst case:

```text
Arduino VOH min ......... 4.2 V
74HC VIH min at 5 V ..... 3.5 V   (DERIVED)
Guaranteed HIGH margin .. 4.2 - 3.5 = 0.7 V
```

And the reverse direction is safe too: a 74HC output at 5 V
into an Arduino input is inside the chip's absolute maximum
of VCC + 0.5 V = 5.5 V (DS40002061B). There is no level
problem in either direction, no translator chip, no extra
wiring, and nothing to explain beyond "both sides run at 5 V".

Now the other platform. An ESP32 output at 3.3 V guarantees
only VOH minimum 2.64 V (0.8 x VDD, Espressif ESP32 Series
Datasheet v5.3, Table 5-3), against the same 3.5 V requirement:

```text
ESP32 VOH min ........... 2.64 V
74HC VIH min at 5 V ..... 3.5 V   (DERIVED)
Guaranteed shortfall .... 3.5 - 2.64 = 0.86 V   (DERIVED ESTIMATE)
```

There is no guaranteed margin. There is a guaranteed deficit
of 0.86 V. A direct ESP32-to-74HC connection is out of
specification by nearly a volt — and the reverse direction is
worse, because it is a damage problem rather than a marginal
one: a 74HC output at 5 V into an ESP32 input exceeds the
chip's absolute maximum input voltage of 3.6 V (v5.3, Table
5-1) by 1.4 V (DERIVED). The research verified that the
ESP32 route can be made to work — a 74HCT buffer running at
5 V translates up cleanly (TI SN74HCT04, SCLS042D: VIH minimum
2.0 V in, VOH minimum 3.98 V out), and a resistor divider or
an LVC buffer translates down — but every one of those is an
extra chip, an extra DIP on the breadboard, an extra thing to
wire wrong, and an extra paragraph to explain, for a module
whose whole purpose is to be the simple end of the
microcontroller bridge.

So why does the ESP32 route usually appear to work when
people try it without a translator? Because the guaranteed
numbers and the typical numbers tell different stories, and
this book teaches you to design to the guaranteed ones. A
typical 74HC input actually switches at about 2.7 V (DERIVED
ESTIMATE, from Nexperia's typical threshold of 2.4 V at
4.5 V), and a lightly loaded ESP32 output sits near its 3.3 V
rail rather than at its 2.64 V minimum — so the typical case
is about 3.3 V out against a 2.7 V threshold, a comfortable-
looking 0.6 V of typical margin. The trap is the word
"typical". A build that works on a warm afternoon with one
particular board and one particular 74HC chip can fail with a
different board, a different chip, a cold room, or a loaded
output — and the failure is intermittent, temperature-
dependent, and indistinguishable from a wiring mistake. The
book's rule is the guaranteed numbers, not the typical ones.
Direct drive is not a design; it is a gamble that usually
pays off.

The Arduino route has real costs, and the book states them
rather than hiding them. The official Arduino boards cost
roughly two and a half to three times the official ESP32
board at the research snapshot (19 November 2026) — a
snapshot, not a price, and not printed as one. The Arduino
has one good hardware clock output where the ESP32 has a
whole shelf of timer peripherals. And its clock source is a
ceramic resonator, not a crystal: the Uno R3's 16 MHz
resonator is a Murata CSTCE16M0V53-R0, specified at plus or
minus 0.50% maximum frequency tolerance (Murata datasheet,
last updated 2 March 2025), which works out to

```text
+/-0.5% at 1 Hz ....... +/-0.005 Hz
+/-0.5% over a day ..... 0.005 x 86,400 s = 432 s/day (DERIVED)
```

— about seven minutes a day worst case. For a bench clock
that drives counters and blinking LEDs, plus or minus 0.5%
is invisible. For a time reference, it is not: do not use
this module as the reference in Chapter 11's ten-minute
comparison, where it would be the dominant error. The
ESP32's crystal timebase is roughly a hundred times more
accurate, and that is a genuine loss — accepted here because
this module's job is to drive the bench, not to keep time,
and because a first microcontroller chapter that starts with
level shifting, strapping pins, and a board-package install
teaches three hard lessons before the reader has made a
single clock pulse. The Arduino's first hour is: plug it in,
select the board, upload. That is the right first hour for
this chapter.

One more honesty note, about the Nano's own clock source.
The Uno's resonator is named on the Arduino store page; the
classic Nano's is now verified from Arduino's own schematic:
Nano Rev. 3.2 (30 Dec 2014) shows Y1, 16 MHz, as a
three-terminal device with its centre terminal grounded and no
load capacitors — a ceramic resonator, not a crystal. The part
is the Murata CSTCE16M0V53 family (the Nano 3.1 BOM lists
CSTCE16M0V53-R0); its tolerance is ±0.50%, the same figure
quoted for the Uno above, so the 432-seconds-a-day arithmetic
holds for the Nano too. (Clones may fit a crystal instead; the
schematic is the genuine board's.) See §5.3 and the settled
MOD-U8 paragraph at the end of Build 4 for the
temperature/ageing stack and what it means for the ten-minute
comparison.

### The board: the classic Arduino Nano

The board is the classic Arduino Nano — the ATmega328P in a
DIP-30 form that plugs straight into a breadboard — and the
reader who already owns an Arduino Uno R3 has the equivalent
board in a different shape. Both run the same chip at the
same 5 V and 16 MHz, and the firmware in this chapter runs
unchanged on either. The difference is purely physical: the
Nano sits on the breadboard next to your 74HC circuits with
short jumper wires, while the Uno sits beside the breadboard
and reaches it on longer ones. If you own an Uno, use it; if
you are buying, buy the Nano, because the breadboard fit is
worth more than the Uno's nicer USB connector.

What the Nano is, from the Arduino store page (A000005, read
19 November 2026) and the ATmega328P datasheet (Microchip
DS40002061B): ATmega328P, 5 V operating voltage, 16 MHz,
32 KB of flash (2 KB of it the bootloader), 2 KB of SRAM,
1 KB of EEPROM, 20 digital-capable I/O pins (14 digital plus
A0-A5 analog-usable-as-digital; A6/A7 are analog-input only),
of which 6 are PWM. Every digital pin is
5 V, every digital pin can be an input or an output, every pin can
source or sink 20 mA as a recommended operating condition
(Arduino store page; 40 mA absolute maximum per pin, 200 mA
absolute maximum per VCC/GND pin, DS40002061B). There are no strapping pins
and no pins reserved for flash memory
(A6/A7 aside, which this module does not use) —
the three footnotes that take a third of an ESP32's pins
out of the running simply do not exist on this chip. The
pins you need are few: two clock outputs, two encoder
channels, one STEP button, one step-size cycle button, one RUN/STOP toggle, and two
wires for the display. Twenty pins is far more than the
module needs, which is exactly the point: pin count never
constrains this build.

Power comes from the one USB cable: the Nano takes 5 V from
USB (or 6–20 V into Vin, 7–12 V recommended), and its 5 V
pin carries the regulated 5 V rail that powers the bench
side of the module. The Uno's USB polyfuse trips above
500 mA (Arduino store page, A000066); the whole module —
board, display, and bench LEDs — draws far less than that,
and the power section of this chapter works the total out
with the arithmetic shown. Two cautions from the research,
both stated plainly. First, the cable must be a data cable,
not a charge-only cable (see "You will need"). Second, the
classic Nano's 3.3 V pin is supplied from the USB interface
chip rather than from a proper regulator: Arduino's Nano Rev.
3.2 schematic shows the 3V3 net coming from the FT232RL's
3V3OUT pin (IC1 pin 17), with a 100 nF decoupling capacitor
(C6) to ground. Its available current was NOT verified in the
research (the FT232RL datasheet was not read; do not print a
current figure for that pin until it is). It
does not matter for this module, which
runs everything at 5 V and uses the 3.3 V pin for nothing —
but do not plan a future use for that pin on the strength of
this chapter.

The Nano's Mini-B USB connector is old — the cable may not
already be in your drawer, which is why it is on the parts
list as a purchase, not an assumption. Clone Nanos vary in
USB connector (Mini-B, Micro-USB, USB-C), USB chip, and
regulator; the book specifies the official board and tells
you to identify a clone by its markings, not to assume it
matches the reference board.

The Uno R4 Minima is out. It keeps the Uno's 5 V operation
and costs less than the R3 at the research snapshot, and a
reader in 2026 will reasonably ask why this book uses the
old board. The answer is that the R4's timer and PWM
capabilities for this module, its 5 V electrical
specifications, its clock source, and its library
compatibility were NOT verified in the research (Arduino
store page ABX00080 gives only the headline specs: RA4M1
Cortex-M4, 48 MHz, 5 V, 14 digital pins, 256 KB flash,
32 KB RAM). It needs its own verification pass before this
book can recommend it, and that pass has not been done. Do
not substitute an R4 for the R3 or Nano on the strength of
the store page alone.

The clock engine, in one paragraph, because it is the reason
this chip can do the job at all: the ATmega328P's 16-bit
Timer1, in CTC mode, toggles its output pin on every compare
match, giving a hardware-generated clock with no software
toggling and no interrupt jitter (DS40002061B). The
frequency is

```text
f = fclk / (2 x N x (1 + OCR1A))
```

with fclk = 16 MHz and N the prescaler (1, 8, 64, 256,
1024). The 1 Hz case, worked out:

```text
N = 256, OCR1A = 31249:
f = 16,000,000 / (2 x 256 x 31,250) = 1.000 Hz exactly (DERIVED)
```

Exact in hardware, before the resonator's plus or minus
0.5% error — the hardware divides exactly, and the resonator
supplies the only error. The full range runs from 8 MHz at
the top (N = 1, OCR1A = 0) down to 0.119 Hz at the bottom
(N = 1024, OCR1A = 65535), both DERIVED from the same
formula. The second, phase-shifted output uses Timer1's
Fast PWM mode 15 on pins 9 and 10 (PROVISIONAL pin
assignment) — the clock-generation section works that out
in full; here you only need to know that the two outputs
come from one timer, so they stay locked together.

### The display: a 16x2 LCD on an I2C backpack, and the scanner first

The display is a 16-character-by-2-line character LCD
(HD44780-compatible) with a PCF8574 I2C backpack, driven
through the `hd44780` library. The choice is settled on
what the display must show, not on what it costs: status
(RUN or STOP), the set frequency with its unit, and one
more number for whichever advanced mode is active — pulses
sent against pulses wanted, minutes remaining, duty-cycle
percentage, or phase shift. A four-digit 7-segment display
can show one number at a time and needs separate LEDs for
everything else; the LCD shows all of it at once, in words
as well as digits:

```text
RUN   1.000 Hz
Pulses  1234/5000
```

Line 1 carries status (3 characters), frequency (5
characters), and unit (2 characters) — 13 of the 16
characters. Line 2 carries the mode's second number. In stop mode that number is the step size (1, 8, 256, or 4096 pulses per press); in run mode it is the run-for-X progress in the example above. That
layout is the worked example, not a promise about the final
firmware's exact spacing; the point is only that nothing
has to be hidden, cycled, or shown on a second look. A
7-segment display would also have needed four digits, four
decoder chips, twenty-eight resistors, and separate status
and unit LEDs to do half this job, at roughly four times
the current draw (about 127 mA worst case for four digits
all showing "8", DERIVED in the display research, against
about 9–22 mA for the LCD module — see the current
arithmetic below). The LCD is the less legible display
across a room — its characters are about 5 mm tall against
a 0.56-inch digit's 14 mm — and the book says so rather
than pretending otherwise. What it buys with that trade is
everything visible at once, which is what a bench
instrument needs.

What the part is. A character LCD module is a glass display
plus a controller chip on a small PCB, with a single row of
16 pins on 0.1-inch pitch (Newhaven NHD-0216K1Z datasheet,
Rev. 6, 8 Aug 2016, for the citable module numbers): pin 1
ground, pin 2 logic supply at 5.0 V (4.7–5.5 V), pin 3
contrast voltage (about 0.5 V on the K1Z, so the LCD
voltage is about 4.5 V), pins 4–6 register-select,
read/write, and enable, pins 7–14 the 8-bit data bus, and
pins 15–16 the backlight. The controller is the Hitachi
HD44780U or a clone of it. The verified Hitachi numbers
(HD44780U datasheet, 4.5–5.5 V table unless stated) are:
supply 2.7–5.5 V; logic supply current 0.35 mA typical,
0.60 mA maximum at 5 V (the controller chip alone, not the
module); input threshold VIH1 minimum 2.2 V at 5 V — which
is why a 5 V LCD input is comfortably driven by the
Nano's 5 V outputs, and why no level shifting is needed
anywhere in the display wiring; most instructions execute
in 37 µs maximum and Return Home in 1.52 ms (at the 270 kHz
typical internal oscillator). The module-level numbers from
Newhaven are: supply current 1.5 mA typical, 2.5 mA maximum
at 5.0 V; backlight 7 mA typical, 15 mA maximum (red
edge-light variant; the green variant is 20 mA typical).
The module is 80.0 x 36.0 mm and sits beside the
breadboard, not on it.

Two honest caveats about those numbers. First, the module
you actually buy will almost certainly be a generic blue
"1602", not a Newhaven K1Z, and the generic module ships
with a clone controller (ST7066U, SPLC780D, KS0066, or
unmarked) and usually with no datasheet at all. The
Hitachi numbers above are the Hitachi chip's, not your
module's, and the generic module's backlight current was
NOT verified in the research (UNVERIFIED — no generic module
was measured in the research). The book gives you the citable
Newhaven figures as
the anchor and tells you to meter your own module's
backlight current rather than printing a number for a
module nobody has measured. Second, the Clear Display
instruction's execution time is not stated in the HD44780U's
Table 6 at all — the cell is blank (Hitachi HD44780U,
ADE-207-272(Z), Table 6, p. 24, read visually; Return Home's
1.52 ms is verified from the same table). The commonly quoted
1.52 ms for Clear Display therefore cannot be cited to that
table. KS0066-based datasheets give 1.53 ms for both
instructions at 270 kHz. The firmware section must therefore
wire R/W and poll the busy flag, or allow 2 ms after a clear
— a delay that covers both figures with margin. The library
handles this for you.

> **Clear Display execution time — resolved 2026-12-08.**
> Hitachi's Table 6 leaves the Clear Display cell blank, so
> the commonly quoted 1.52 ms cannot be cited to it;
> KS0066-based datasheets give 1.53 ms for both instructions
> at 270 kHz. The chapter now says: poll the busy flag, or
> allow 2 ms after a clear.

The backpack is what makes the LCD a two-pin display. It
is a small PCB that solders to the LCD's 16-pin header and
carries a PCF8574 8-bit I2C I/O expander (TI SCPS068J,
Rev. J, Mar 2015; the A variant, PCF8574A, is TI SCPS069D,
Rev. D, Oct 2005), plus a contrast trimpot and a backlight
jumper on the board. It reduces the connection from the
Nano to four wires — 5 V, ground, SDA, SCL — and two MCU
pins. The verified PCF8574 numbers are: supply 2.5–6 V,
so the 5 V bench is inside it; I2C clock 100 kHz (the
TI part — do not quote the 400 kHz figure, which belongs
to NXP's PCA8574, Rev. 02, 14 May 2007); the port sinks
25 mA per pin but sources only 1 mA, an asymmetry that is
fine for LCD inputs, which draw about 1 µA of leakage
(HD44780U), but means the backpack must never be treated
as a general-purpose driver. The backpack's own board
details — whether it actually fits pull-up resistors on
SDA and SCL, and of what value, the contrast trimpot's
value, the backlight transistor type — vary by batch and
were NOT verified in the research (UNVERIFIED). Inspect
the board you hold; do not print pull-up values for
"the" backpack.

The backpack's address is the trap this chapter teaches
first, before any wiring is checked. The PCF8574 answers
at 7-bit addresses 0x20–0x27; the PCF8574A answers at
0x38–0x3F (SCPS068J / SCPS069D). The two chips are
functionally identical and the backpacks look identical;
the only difference is the chip marking and the address.
On the common backpack boards the address jumpers are open
and the address pins sit HIGH, giving 0x27 for a PCF8574
board or 0x3F for a PCF8574A board — but a board with
jumpers soldered, or with the other chip, answers
elsewhere. There is no single "default" address, and a
sketch that silently does nothing at the wrong address is
the most common I2C LCD failure there is. It looks exactly
like a dead display.

So the first step is not wiring the display. It is running
the I2C scanner sketch — a few lines that ask every address
on the bus and print the ones that answer — and writing
down the address it finds. Use the address the scanner
finds, not 0x27, not 0x3F, not the address a tutorial
printed. The firmware section gives you the scanner sketch
and the exact steps; this section only fixes the rule:
scanner first, display second. If the scanner finds nothing
at all, the fault is in the four wires, not in the display —
that is the scanner's second job, and it is worth more
than an hour of re-checking solder joints.

The library is `hd44780`, by Bill Perry, using its
`hd44780_I2Cexp` I/O class. It auto-detects the I2C address
and the backpack's pin mapping, and it ships a diagnostic
sketch (`I2CexpDiag`) that reports what it found. That
auto-detection is the reason for the choice, and it needs
one paragraph of explanation, because the obvious
alternative fails silently in exactly the place a beginner
cannot see. The PCF8574's eight port pins are mapped to
the LCD's RS, R/W, E, backlight, and D4–D7 lines by the
backpack board, and that mapping is a board convention, not
a datasheet fact: the de-facto standard mapping (P0=RS,
P1=R/W, P2=E, P3=backlight, P4–P7=D4–D7) is what most cheap
backpacks use, but Arduino Forum expertise records around
half a dozen wirings in the wild, and the older
`LiquidCrystal_I2C` library (Frank de Brabander) hard-codes
the standard mapping. On a differently wired board it shows
nothing, or garbage, at the right address, with no error
message. `hd44780` detects the mapping instead of assuming
it, which is why this chapter uses it and why the older
library is named here only so you know why it is not the
one. The library is `hd44780` 1.3.2, current as of 8 December
2026: version 1.3.2 was released 15 November 2020 and no
newer version exists. It is feature-complete but dormant —
its last release and last commit were both 1.3.2 on
15 November 2020, with no changes since — stable and widely
used, but the book should not imply it is actively
developed. The built-in `LiquidCrystal` library (for
the parallel interface, six MCU pins, no backpack) is the
fallback if the backpack route fails, and the firmware
section says when to reach for it.

Three more LCD facts, stated now so the firmware section
does not have to discover them. First, the contrast: with
the contrast voltage wrong, the display is blank even when
everything else is perfect, so the first test of a new
display is to turn the backpack's trimpot slowly from end
to end and watch for faint boxes on the top row — the row
of blocks that appears when the LCD is powered but not yet
initialised. That test comes before any wiring is
re-checked. Second, the display's memory is not laid out
the way you would expect: line 1 lives at DDRAM addresses
0x00–0x27 and line 2 at 0x40–0x67, so the visible addresses
jump from 0x0F to 0x40 between lines, and code that prints
32 characters straight through writes 16 of them into
invisible memory. Libraries handle this; hand-rolled code
must set the DDRAM address per line. Third, the
controller's power-on reset needs a supply rise time of
0.1–10 ms and a power-off time of at least 1 ms (HD44780U),
and a slow-rising USB supply can defeat it — which is why
the datasheet gives an initialisation sequence by
instruction, and why the library uses that sequence rather
than trusting power-on reset. The module's power-on STOP
rule and the display's initialisation are two different
things that both have to be right; neither substitutes for
the other.

Current, worked out, because the display is the module's
second-largest load after the bench LEDs. The LCD module
draws 1.5 mA typical for its logic (Newhaven K1Z) plus its
backlight, 7 mA typical for the red variant — about 9 mA
in total (DERIVED: 1.5 + 7 = 8.5 mA, rounded to about 9 mA).
The Nano itself draws a few tens of milliamps: the ATmega328P
chip is about 10 mA typical at 16 MHz, 5 V (DS40002061B
Fig. 31-333, graph-read estimate — see MOD-U4), and the board
adds the FT232RL USB chip, the regulator, and the power LED on
top of that. No board-level draw is published: the Arduino
store page gives only the 500 mA polyfuse, and the Nano's own
schematic confirms it (F1, MF-MSMF050-2, 500 mA) — so do not
print a board number until the assembled board is metered
(MOD-U4). The whole module stays comfortably inside a 500 mA
USB port, with the bench LEDs on top of it. The 7-segment
alternative would have added about 127 mA worst case; the
LCD's frugality is part of why it won, and it is also why
nothing in this chapter needs a separate power supply.

---

### 1. What the inputs are for

This chapter's module has four human inputs and one job for each:

- the rotary encoder sets the frequency;
- the STEP push-button sends the selected number of clock pulses per press, in stop
  mode, so you can walk a counter forward one step at a time;
- the step-size cycle button advances the step size 1 → 8 → 256 → 4096 → 1, and the display shows the current size;
- the RUN/STOP toggle decides whether the clock runs at all.

All four are contacts to ground with a pull-up to the supply. Pressed
or closed reads LOW; released or open reads HIGH. That active-low
convention is used everywhere in this chapter — keep it, and do not
wire a mirror-image version (button to the supply, pull-down to
ground) for any of them. The ATmega328P has no internal pull-down, so
a pull-down wiring would need an external resistor for no benefit.

Pin numbers for the encoder, STEP, the cycle button, and RUN/STOP are PROVISIONAL in
this section and are not assigned here. They are named by function
(`ENC_A`, `ENC_B`, `STEP`, `STEP_SIZE`, `RUN_STOP`); the provisional assignment is
given in the wiring section ("Provisional pin assignment"), and the
final assignment is still to be fixed. The two clock-output pins are a different case:
pins 9 and 10 are the ATmega328P's Timer1 outputs OC1A and OC1B, so
the hardware function is fixed by the chip — but the board-level
assignment is still marked PROVISIONAL, as for every pin in this
chapter, until the final assignment is settled.

### 2. The rotary encoder

#### 2.1 What it is

The specified part is the Bourns **PEC11R-4215F-S0024**: a mechanical
incremental encoder, 24 detents and 24 pulses per 360°, with a
push-switch fitted. Decoded from the Bourns ordering table: 4 = PC pin,
horizontal/rear facing; 2 = 24 detents; 15 = 15.0 mm shaft; F = metal
flatted shaft; S = push momentary switch; 0024 = 24 pulses per 360°
(Bourns PEC11R datasheet, REV. 04/26).

A mechanical encoder is a switch, not a sensor. Two spring contacts
drag across two offset tracks as you turn the shaft. The common
terminal goes to ground; A and B are pulled up, and each contact pulls
its line LOW in turn. The two signals are 90° out of phase
(quadrature), which is what lets the firmware tell direction. There
are no end stops — the shaft turns 360° continuously — and the encoder
reports only change since power-on. It has no absolute position and no
index pulse. Turn the knob while the module is off and the firmware
never knows. For a frequency knob that is correct behaviour: the
display shows the set frequency, and the knob adjusts it from wherever
it is. The knob has no zero.

Do not buy the older PEC11 for this build. The PEC11 datasheet
(REV. 02/13) itself says the PEC11 "will be replaced by the Model
PEC11R per Product Change Notification details", and the two sheets
differ in the numbers that matter here: the PEC11's contact rating is
1 mA at 5 VDC with 5.0 ms maximum bounce at 15 RPM, against the
PEC11R's 10 mA at 5 VDC with 2.0 ms maximum bounce at 15 RPM (Bourns
PEC11R, REV. 04/26; Bourns PEC11, REV. 02/13). Any tutorial quoting
"PEC11: 5 ms bounce" is describing the superseded part.

Numbers for the PEC11R, all from Bourns PEC11R REV. 04/26: contact
rating 10 mA at 5 VDC; contact bounce 2.0 ms maximum at 15 RPM;
maximum operating speed 60 RPM; rotational life 30,000 cycles minimum
(one cycle is a full 360° turn); detent torque 30–90 gf-cm; running
torque 10–70 gf-cm; operating temperature −30 °C to +70 °C.

#### 2.2 Detents are not pulses

On the PEC11R, detents and pulses are separate ordering choices.
Detent option 2 gives 24 detents and can be ordered with 12 or 24
pulses. The specified part has both at 24, so one click is one full
quadrature cycle. That is the whole reason the part number matters:
"24 pulses" on a listing does not tell you the clicks. A reader who
fits a different encoder without changing the firmware divisor gets
two or four steps per click, and will blame the bounce handling for
what is really a divisor error.

One "pulse" in a datasheet is one full cycle of channel A: four edges
across A and B. So, DERIVED:

```text
edges per click = 4 × pulses per revolution ÷ detents per revolution
```

For the PEC11R-4215F-S0024: 4 × 24 ÷ 24 = **4 edges per click**, and
the encoder rests in the same two-bit state at every detent. The
firmware counts edges, then divides by 4 to get clicks. That divisor
is a property of the part on the bench, not of the code — it must be
a named constant with a comment citing the datasheet.

For contrast, every Alps Alpine EC11E variant has half a cycle per
click (for example 30 detents and 15 pulses), so its divisor is 2 and
its resting state alternates between detents. The EC11E is not the
specified part; it is named here only so that a reader who already
owns one knows the divisor changes. Its figures are catalogue-level
(Alps Alpine EC11E catalogue pages, as crawled 2026-11-19), not
formal-datasheet level, and must not be quoted as specifications.

#### 2.3 How fast the knob moves, in numbers

DERIVED from the PEC11R's 60 RPM maximum and 24 pulses per
revolution: 60 RPM is 1 revolution per second, so 24 pulses per
second, one pulse every 41.7 ms, and with 4 edges per pulse, one edge
every **10.4 ms**. At the 15 RPM bounce-test speed the edge spacing is
41.7 ms. A fast flick at 120 RPM — above the rated speed — puts an
edge every 5.2 ms. Faster than 60 RPM is outside the datasheet's
operating envelope: the contacts still work, but bounce and wear are
no longer specified there, so this chapter promises clean counting
only up to the rated speed.

A 1 ms sampling tick is comfortable to 120 RPM: it samples each state
about 10 times at 60 RPM and about 5 times at 120 RPM. A 5 ms poll
already misses edges at 120 RPM. The honest rule is: sample the
encoder at least every 1 ms; if your loop cannot promise that, use
interrupts (see §2.4).

#### 2.4 Decoding: the 16-state transition table

The decoder this chapter uses is a 16-state transition table. The
firmware keeps the previous two-bit state of (A, B) and the new
two-bit state, and looks the pair up in a table that returns −1, 0,
or +1. There are 4 × 4 = 16 combinations. A genuine step advances
through valid states in order (00 → 01 → 11 → 10 → 00 in one
direction, reversed in the other); bounce looks like 00 → 01 → 00,
which nets zero. The sixteenth kind of entry — both lines changing
at once — is impossible for a genuine step and is treated as noise
and ignored.

Do not use the single-edge detector that most tutorials show ("watch
A rise, read B"). It counts 1×, it misses half the clicks on
half-cycle-per-click parts such as the EC11E, and it has no defence
against bounce. It is the tutorial trap to name and not use.

The table can be driven two ways. Polling reads A and B every 1 ms
on a timer tick and feeds every change into the table; it works only
if nothing in the loop — above all the display update — stretches
the poll interval past the edge spacing. Interrupts on both lines
(CHANGE on A and B) fire the same table lookup from an interrupt
routine that does nothing else: read two pins, table lookup,
increment a volatile counter, return. It must not debounce by
delaying, must not emit a clock pulse, and must not touch the
display; the main loop consumes the count. Interrupts are the
recommended method where the chosen pins allow them; polling from a
1 ms timer tick is the fallback. Polling from the main loop with a
`delay()` in it is the trap: one slow display write is enough to lose
an edge.

**Which channel leads clockwise — settled 2026-12-06.** On clockwise rotation, channel A leads channel B. Read left to right along the CW arrow in the Quadrature Output Table (Bourns PEC11R datasheet, REV. 09/19, figure read visually from the PDF), A's edge comes first: the state sequence is 00 → 10 → 11 → 01 → 00 clockwise, reversed counter-clockwise, so at A's rising edge B is still low. Wire A to D2 and B to D3, as printed in the provisional pin assignment; the direction constant in the firmware follows from this table, and the bench test in §2.5 — 20 clicks clockwise raises the displayed frequency — checks it. If the knob ever runs backwards on a substitute encoder, swap the two wires: that is the one-line fix.

#### 2.5 Pull-ups and the filter

Use external 10 kΩ pull-ups on A and B, to the 5 V supply. That is
Bourns' own suggested value, and the arithmetic is DERIVED: a closed
contact through 10 kΩ at 5 V passes 0.50 mA, which is 5% of the
PEC11R's 10 mA contact rating — no rating concern. Do not rely on
the ATmega328P's internal pull-up (`INPUT_PULLUP`): it is 20–50 kΩ
(Microchip ATmega328P datasheet DS40002061B, Rev. B, §30.2,
Table 30-1, p. 323, read directly — no typical value is
specified), which passes only 100–250 µA at 5 V and is weak
against noise on breadboard jumper wires. Enabling it in parallel
with the external 10 kΩ is harmless
(DERIVED: 10 kΩ in parallel with 50 kΩ is 8.33 kΩ; with 20 kΩ it is
6.67 kΩ — a negligible change), but it must never be the only
pull-up. The same 10 kΩ external pull-up rule applies to STEP, to the cycle button, and to
RUN/STOP (§§3–4).

> **Internal pull-up value — resolved 2026-12-08.** 20–50 kΩ,
> no typical value (DS40002061B Rev. B, Table 30-1, p. 323,
> read directly from the Microchip PDF); 100–250 µA at 5 V.

One general rule belongs here, because a reader who substitutes an
encoder will meet it: check the minimum current on your encoder's
datasheet, and if it states one, size the pull-up to pass it. Bourns
specifies no minimum current for the PEC11R — only the 10 mA
maximum — so 10 kΩ is compliant for this part. The trap is general,
not PEC11R-specific.

Fit Bourns' suggested filter as well: on each of A and B, a 10 kΩ
pull-up, then a 10 kΩ series resistor and a 0.01 µF (10 nF) capacitor
to ground, with the filter components at the microcontroller pins,
not at the encoder (Bourns PEC11R, REV. 04/26, "Suggested Filter
Circuit"). DERIVED time constants from those stated values:
discharge (contact closes, capacitor empties through the 10 kΩ series
resistor) τ = 10 kΩ × 0.01 µF = **0.10 ms**; charge (contact opens,
capacitor fills through pull-up plus series, 20 kΩ total)
τ = 20 kΩ × 0.01 µF = **0.20 ms**. Both are an order of magnitude
shorter than the 2 ms bounce they sit in front of — which is the
point. Bourns' filter is a spike filter, not a bounce swallower.
Do not present 0.1/0.2 ms as "the debounce time", and do not size
the encoder filter like a button filter: a filter big enough to
swallow 2 ms of bounce outright delays genuine edges by a comparable
time, and at 60 RPM a state lasts only 10.4 ms, so a 5 ms filter
delay eats half a state and the decoder starts losing steps.

#### 2.6 Debouncing the encoder — the state table, not a time window

**Do not debounce the encoder with a time window.** A 20 ms
stability rule on A and B swallows genuine edges above roughly
12 RPM: at the rated 60 RPM a state lasts only 10.4 ms (§2.3), so a
20 ms hold is longer than a whole state. Buttons get the time window;
the encoder gets the state table (§2.4) plus Bourns' hardware filter
(§2.5). That asymmetry is the single most important firmware point
in this section — state it as a rule, not as something to infer.

The check, without an oscilloscope, is counting. Turn the knob
20 clicks clockwise, slowly and deliberately: the displayed frequency
(or the firmware's raw click count) must advance by exactly 20 steps.
Then 20 clicks counter-clockwise: exactly 20 steps back. If any
click counts double, or a click is missed, check the divisor (§2.2)
first — a divisor of 1 on a PEC11R gives exactly four steps per
click and looks like bounce but is not.

#### 2.7 The encoder's push-switch: fitted, unused

The specified PEC11R-4215F-S0024 includes a push momentary switch
(SPST, contact push ON; power rating 10 mA at 5 VDC; travel
0.5 ± 0.3 mm; actuation force 610 ± 306 gf; contact resistance
100 mΩ at 5 VDC; switch life 20,000 cycles minimum — Bourns PEC11R,
REV. 04/26). DERIVED: 610 gf ≈ 5.98 N, so the push takes roughly
6 N — a firm press, about six times the 0.98 N of the STEP button
(§3). It is fitted but **unused** in this design. It is the wrong
button for single-stepping: it takes ~6 N, it is actuated by pushing
the same knob you are turning to set frequency (so pressing it risks
an accidental step while turning), and its 20,000-actuation life is
far shorter than the dedicated button's. It is a spare input for a
later feature, not a second STEP button.

> **PEC11R push-switch bounce — resolved 2026-12-09.** No bounce
> figure is specified for the PEC11R's push-switch: the Switch
> Characteristics table in Bourns PEC11R REV. 04/26 (Mouser-hosted
> copy, footer K2540 05/26R, read 2026-12-09) lists switch type,
> power rating, travel, actuation force and contact resistance —
> no bounce row. The 2.0 ms maximum contact bounce in the sheet
> is the encoder contacts (Electrical Characteristics, at 15 RPM),
> not the push-switch. It does not affect this design, since STEP
> is a separate button (§3) and the encoder push is unused; if a
> later feature uses the push, debounce it like a tactile switch
> (B3F 5 ms maximum, §3).
>
**PEC11R A/B closed-circuit resistance — settled 2026-12-06.** The datasheet specifies no closed-circuit resistance for the encoder (A/B) contacts: the Electrical Characteristics table has no such row — read visually from the REV. 09/19 copy. The 100 mΩ @ 5 VDC figure in the sheet is the push-switch's contact resistance (Switch Characteristics), not the encoder's, and it is not claimed for the A/B contacts here. No figure is needed: the pull-up current is set by the 10 kΩ resistor, not by contact resistance.
>
> **PEC11R revision currency — resolved 2026-12-06.** A newer
> revision exists: REV. 04/26 (Mouser-hosted copy, footer K2540
> 05/26R). The numbers this chapter cites from the older REV. 09/19
> copy were re-checked against the 04/26 copy and agree: contact
> rating 10 mA at 5 VDC, bounce 2.0 ms maximum at 15 RPM, maximum
> operating speed 60 RPM, rotational life 30,000 cycles minimum,
> switch life 20,000 cycles minimum, switch travel 0.5 ± 0.3 mm,
> actuation force 610 ± 306 gf, switch contact resistance 100 mΩ
> at 5 VDC, and the ordering table (detent options, resolutions,
> terminal configurations). Citations in this chapter now read
> REV. 04/26.

### 3. The STEP push-button

#### 3.1 What to buy, and why it is a separate button

The single-step button is a dedicated push-button, not the encoder's
push-switch (§2.7). The recommended part is the **Omron B3F-1000**
(6 × 6 mm through-hole tactile switch, flat plunger, SPST-NO).
Verified numbers from the Omron B3F datasheet, Cat. No. A070-E1-08:
bounce time 5 ms maximum; operating force 0.98 ± 0.29 N;
pretravel 0.25 mm (+0.2/−0.1 mm); initial contact resistance
100 mΩ maximum; durability 1,000,000 operations minimum at 0.98 N;
rating 1–50 mA, 3–24 VDC. The B3F's 1,000,000-operation durability
against the encoder push-switch's 20,000 actuations is itself an
argument for the separate button: STEP is the most-pressed input on
the module — every debug step is a press — and it should be the
longest-lived switch, not the shortest.

Do not use a latching push-button (push-on/push-off) for STEP: it
cannot express "one press, one step" without extra logic. Do not
use a bare tactile switch with no datasheet from a kit bag: its
bounce and force are unknown, and the counting test (§3.4) becomes
its only specification.

Wiring is one side of the button to ground, the other side to the
microcontroller input pin (PROVISIONAL pin — §1) with a 10 kΩ
external pull-up to 5 V. Pressed reads LOW, released reads HIGH.
No series resistor is needed between the button and the pin for a
firmware-debounced input (there is no capacitor to discharge through
the contact). If a 10 nF spike-filter capacitor is fitted on the STEP
pin, add a 10 kΩ series resistor in front of it, exactly as in
Bourns' filter, so the capacitor cannot dump into the contact. Do
not fit a 1 µF capacitor on this pin without a series resistor: on
press, the charged capacitor discharges straight through the switch
contact, and the peak current is limited only by contact and wiring
resistance.

#### 3.2 Debouncing the button: the 20 ms window

Sample STEP every 1 ms on the timer tick, and accept a state change
only after **20 ms of continuous stability**. That window is a DESIGN
VALUE, from the part specifications plus the best public bounce
dataset: it is four times the B3F's 5 ms maximum, ten times the
PEC11R encoder contacts' 2 ms maximum, and it carries margin against
the outliers in Jack Ganssle's bench study of 18 switches pressed
300 times each (16 of 18 averaged 1,557 µs bounce with a maximum of
6,200 µs; one switch took 11.3 ms to close once; one bounced 157 ms
on opening). Ganssle's own figures are that a 50 ms response "seemed
to be instantaneous" to a human and 100 ms was noticeable, so a
20 ms window still feels instantaneous. TI's application report
SCEA094 (Oct 2020) gives the same shape of rule from the hardware
side: select the time constant at about half the desired debounce
time, "commonly selected as 10 ms to give maximum debounce time
while preventing humans from noticing the delay".

The button is polled on the 1 ms tick, not interrupted. A raw
mechanical contact must never be wired to an edge-triggered
interrupt without debouncing: each bounce fires the interrupt, and
an interrupt that fires on every bounce edge can starve the main
loop. If an interrupt is used at all for STEP, it must only record
"an edge happened at time T" and let the debounce logic in the main
loop decide whether it counts. The recommended shape is polling.

#### 3.3 The one-press-one-pulse contract

In stop mode, one press of STEP gives exactly one clock pulse to the
bench circuit. The firmware contract is:

1. **Edge, not level.** The firmware acts on the debounced press edge
   (HIGH → LOW), not on the button being down. A level-triggered
   design — "while the button is down, emit pulses" — is a
   free-running clock gated by a finger, not a single-step.
2. **Exactly the selected number of pulses per press.** The debounced edge enqueues the selected count and no more.
3. **Held button = one burst, then nothing.** Hold STEP down for
   5 seconds and the bench gets one burst (the selected count). No repeat, no auto-repeat,
   no pulse train. Auto-repeat after a hold ("press and hold to step
   quickly") is a plausible later feature and must not be in the first
   firmware: it destroys the one-press-one-step contract the reader
   is using to debug, because the reader can no longer tell whether
   a state change came from one press or from a repeat.
4. **Release emits nothing.** The debounced LOW → HIGH transition on
   release is ignored for pulse purposes — but it is still debounced,
   because release bounce can otherwise re-trigger the press edge.
5. **Re-arm requires a full release.** After a press is accepted, the
   firmware must see the debounced released state (HIGH, stable for
   the 20 ms window) before another press can be accepted. This is
   what stops release bounce from counting as a second press, and
   what stops a button held through a run/stop mode change from
   firing on the mode change. Implementation is a two-state
   (armed/disarmed) flag, not just an edge detector.
6. **Press during a pulse.** If STEP is pressed while a previously
   requested pulse is still being emitted, the second press is queued
   — one pending pulse, no more — and further presses are ignored
   until the first pulse completes. The pulse itself is short (§6.4),
   so a human cannot press twice inside it and the distinction is
   mostly academic; queue-one-and-ignore-further is the specified
   behaviour.
7. **Press in run mode does nothing.** It must not enqueue a pulse
   that fires when the reader later flips to stop. A press in run
   mode is discarded, not deferred: a reader who presses STEP while
   the clock is running and then stops the clock expects the bench
   to hold still, and a deferred pulse would advance it by one step
   for no visible reason.
8. **Maximum stepping rate.** With a 20 ms debounce window and a
   re-arm requiring a stable release, the fastest deliberate stepping
   is bounded by the window plus the human press/release time.
   DERIVED upper bound from the window alone: 1 ÷ 0.020 s =
   50 presses per second — far above any deliberate human rate
   (about 5 presses per second for careful stepping). The debounce
   window therefore never limits single-step debugging. If a reader
   reports "it misses my fast presses", the fault is the re-arm logic
   or the pulse queue (items 5–6), not the 20 ms window.

#### 3.4 Checking single-step without an oscilloscope

Feed the module's clock output into a counter you have already built
(such as the Chapter 10 counter), put the module in stop mode, and
press STEP 20 times slowly. The counter must advance by exactly 20.
Then hold STEP down for 5 seconds: the counter must advance by
exactly 1 more, and stop. Then press 20 more times: exactly 20 more.
Any other result is a firmware fault, in this order: (a) double
counts — bounce leaking through, so lengthen the debounce window;
(b) counts on release — the re-arm logic is missing, or the release
edge is being treated as a press; (c) counts while held — the code is
level-triggered, not edge-triggered; (d) no count at all on some
presses — the press is being lost in the pulse queue, or the button
wiring is intermittent. This counting test is the same shape as the
Chapter 10 20-press test for the hardware debouncer, deliberately:
you already know it.

> **B3F pull-up position — resolved 2026-12-09.** With a 10 kΩ
> pull-up at 5 V the closed-contact current is 0.50 mA, below the
> bottom of the B3F-1000's 1–50 mA rated envelope but far above
> Omron's separate 10 µA at 1 VDC minimum applicable load, given
> as a reference value. Omron defines the minimum applicable load
> as a reference value — the malfunction reference level at 60%
> reliability (λ60, JIS C5003) — not a guaranteed operating point,
> and its precautions say the switch must be practically tested
> under the actual load conditions before use (Omron, Precautions
> for Correct Use of Safety Switches, "Using Switches for
> Microloads"). The book therefore does not claim 10 kΩ is inside
> the rated envelope. It keeps the 10 kΩ standard — tactile
> switches at logic currents are universally run this way, and the
> 20 ms stability window absorbs contact behaviour — and a reader
> who wants a guaranteed envelope can use a 4.7 kΩ pull-up
> (DERIVED: 5 V ÷ 4.7 kΩ = 1.06 mA, inside the envelope) or the
> gold-plated B3F-G, rated from 100 µA — Omron's own guidance is
> that gold-plated contacts are the choice for minute loads.

### 4. The RUN/STOP toggle

#### 4.1 What it is, and what it is not

The run/stop input is a maintained selector: it stays where you leave
it, and the firmware reads its level — not its edge — to decide
whether the clock runs. That makes it fundamentally different from
the STEP button: the toggle's state *is* the mode, and the firmware
must track the level continuously, including at power-on.

It is a mode selector, not a power switch. It must not switch the
5 V rail or the clock output line directly; it is a logic input to
the microcontroller, and the microcontroller starts and stops the
clock. A reader who wires the toggle in series with the clock output
has built a gate, not a mode switch: the clock generator keeps
running behind the gate, and flipping to run resumes mid-cycle at an
arbitrary phase. The firmware-stopped clock restarts from a defined
phase (§5).

The recommended part is a miniature toggle, SPDT On-None-On — the
C&K E series, function E101 (the illustrated part number is
E101SD1CBE). It decodes as E101 (SPDT On-None-On) + S actuator
.500" high + D1 bushing .250" high, unthreaded + C PC thru-hole
termination + B gold contact material + E epoxy seal (C&K E
series datasheet, Build-A-Switch p. F-17; switch-function table
p. F-18; bushing p. F-19). From the same datasheet (catalogue
extract, no revision stated): B contact material — copper alloy
with gold plate over nickel — rating 0.4 VA maximum at 20 V
AC or DC; electrical life for E1XX/E2XX models 40,000 make-and-break
cycles at full load. For this module the electrical ratings are
almost irrelevant: the toggle switches 0.50 mA at 5 V into a
microcontroller pin (DERIVED, §2.5), four orders of magnitude below
the contact ratings, and it is flipped tens of times per session
against a 30,000–40,000-cycle life. What matters is mechanical: a
toggle's lever is unambiguous from across the bench, it cannot sit
between positions the way a slide can, and it is hard to flip
accidentally. The acceptable alternative is a miniature slide,
SPDT — the C&K SS-12D1305-G (1P2T, non-shorting): contact rating
0.3 A at 6 VDC; initial contact resistance 70 mΩ maximum; operating
life 10,000 cycles with load; operating force 200 ± 100 gf; travel
2 ± 0.3 mm (C&K SS series datasheet, copy dated 3 Jan 23). A slide's
advantages are breadboard mounting and low cost; its disadvantages
are that its position is harder to read at a glance, it can be left
halfway (§4.3), and its 10,000-cycle life is a quarter of the
toggle's — still far beyond bench use, but the margin is thinner.

What not to buy for run/stop: an On-Off-On (centre-off) toggle or
slide — the centre position is a third state the firmware must define
or forbid, and a reader who leaves it in the middle gets undefined
behaviour; and a momentary (Mom.-Off-Mom.) toggle — that is a
different input (two momentary directions), not a maintained mode.
Do not print "SS12D00" bare as if it identified a part: it is a type
designation sold by many vendors with different ratings and pin
pitches, and only the variants with 2.54 mm pin pitch plug directly
into a breadboard. Name the manufacturer part.

#### 4.2 Wiring — one throw, one pull-up

Recommended wiring, for toggle and slide alike, SPDT On-None-On:

- Common (COM) terminal → ground.
- One throw → the microcontroller input pin (PROVISIONAL pin — §1),
  with a 10 kΩ external pull-up to 5 V. That throw's position is one
  mode.
- The other throw → unconnected.

The pin then reads LOW in one position (throw connected to ground
through COM) and HIGH in the other (throw open, pin pulled up). That
is the whole circuit: one throw does the work, the second throw is
spare. The alternative wiring — COM to the pin, one throw to ground,
the other throw to the supply — gives a driven HIGH in one position
and a driven LOW in the other with no pull-up needed. It is
electrically valid and is not recommended here, for two reasons: it
spends the second throw to save a resistor the build already stocks,
and during the changeover the COM is briefly connected to neither
throw, so the pin floats for the transit time and can read noise —
unless a pull-up is fitted anyway, in which case the wiring has saved
nothing. The single-throw-plus-pull-up wiring has no floating
interval: the pin is pulled up whenever the throw is open, and
grounded whenever it is closed. Keep one wiring in this chapter.

Polarity is fixed by the safety rule below, and must be labelled on
the panel and named in a firmware constant: **the open-throw
(pulled-up) position is STOP**. Which physical position that is
(lever up or down, slide toward or away from the display) is a
labelling decision for the build, but the electrical rule is not
negotiable. The book must never describe the toggle as "on" or
"off" — it is RUN or STOP.

#### 4.3 Bounce, and the halfway problem

No bounce time is specified for the C&K E/T toggle series or the
C&K/NKK SS slide series in the datasheets read for this chapter
(see the note below). Ganssle's study included toggle
and slide switches among its 18, so design for the same range as
the push-button: 1–6 ms typical, with the same 20 ms stability
window (§4.4). Because the toggle is a level input read continuously,
bounce on a toggle looks different from bounce on a button: it looks
like the mode flickering RUN–STOP–RUN for a few milliseconds at the
flip. The firmware must not act on the mode until it is stable, and
must not start and stop the clock twice for one flip.

Shorting versus non-shorting matters here, once. Slide switches are
sold in both kinds, and the datasheet states which: the C&K
SS-12D1305-G is non-shorting (break-before-make: COM disconnects
from one throw before connecting to the other), while the NKK SS12S
is shorting (make-before-break). In the recommended wiring (§4.2)
the distinction is harmless: the second throw is unconnected, so
there is nothing to short to. In the alternative wiring (§4.2, COM
to the pin, throws to ground and supply), a shorting switch
momentarily shorts the supply to ground through the two throws — a
fault, not a subtlety. That is a second reason the recommended wiring
is the recommended one.

A slide switch can be left between detents, with COM touching
neither throw (non-shorting) or touching both (shorting). A toggle's
spring snaps it to one side and cannot rest halfway. In the
recommended wiring a halfway slide reads HIGH (pulled up, throw
open) — the same as the STOP position, because STOP is the
open-throw position. The firmware therefore reads a halfway slide as
STOP, which is the safe direction: clock stopped, not running. If
the polarities were assigned the other way, a halfway slide would
read as RUN and the clock would run with the switch in no defined
position. That is why the assignment in §4.2 is a safety rule, not
an arbitrary choice.

#### 4.4 Firmware behaviour, including power-on

- Read the toggle level on the same 1 ms tick as the other inputs
  (§3.2). Accept a mode change only after 20 ms of continuous
  stability in the new level.
- On a stable change to RUN: start the clock from a defined phase
  (§5). On a stable change to STOP: stop the clock, holding the
  output at its defined stopped level (§5), and arm the STEP button
  (§3.3 item 5: the re-arm flag must be set on entering STOP, so a
  STEP press held through the mode change does not fire).
- While in STOP, the encoder still sets the frequency — the display
  shows the set frequency and the bench is silent. While in RUN, the
  encoder also still sets the frequency: the running clock changes
  speed live. Neither mode locks the encoder out. Locking it would
  make you flip to STOP to change frequency, which defeats the point
  of live adjustment.
- **Power-on is STOP, regardless of the toggle.** The module powers
  up stopped even if the toggle is sitting in the RUN position, and
  emits no clock before the toggle has been read stable. To start
  after power-on, move the toggle to STOP and then to RUN — a fresh,
  deliberate STOP → RUN transition. Do not default to RUN in firmware
  and correct it later: a module that powers up running for 20 ms
  before noticing the toggle says STOP has emitted up to 20 ms of
  clock into a bench circuit that may be mid-state.
- Display the mode always: you must be able to tell RUN from STOP
  without touching the toggle, because the toggle's position is the
  only other indicator and it can be misread.

> **Toggle and slide bounce — resolved 2026-12-09.** No bounce
> time is specified for the C&K E/T toggle series or the C&K/NKK
> SS slide series: the C&K E series and T series specification
> tables list contact rating, electrical life, contact resistance,
> insulation, dielectric strength, temperature and solderability —
> no bounce row — and the C&K SS series and NKK SS series
> specification tables likewise list no bounce figure. Until a
> figure is measured, use Ganssle's 20 ms window (§4.3), which
> covers the measured range for toggles and slides in his study.
>
> **C&K E101 order code — resolved 2026-12-06.**
> E101SD1CBE is decoded in §4.1 and in the MOD-U7 note below:
> E101 (SPDT On-None-On) + S actuator + D1 bushing + C PC
> thru-hole termination + B gold contacts + E epoxy seal.

### 5. Clock generation: Timer1 on the ATmega328P

The clock comes from Timer1, the ATmega328P's only 16-bit timer, in
hardware. That last word is the whole design: the timer toggles or
drives the output pin itself, with no software in the edge path, so
no interrupt, task switch, or slow display write can move an edge.
Timer0 belongs to `millis()` / `micros()` / `delay()` — do not
repurpose it for the clock output — and the Servo library uses
Timer1 on the Uno, so the clock module and Servo cannot share Timer1.
Timer2 is 8-bit (maximum TOP 255) and is useful only as a second
low-resolution output. All Timer1 numbers below are from the
Microchip ATmega328P datasheet, Atmel-42735B (11/2016), with the
16 MHz clock of the classic Nano/Uno. The Nano is a 5 V part, and its
output drives 74HC clock inputs directly with no translator: VOH
minimum 4.2 V at VCC = 5 V and IOH = −20 mA, against the 74HC VIH
minimum of 3.5 V — 0.7 V of margin, and more at lighter loads
(ATmega328P datasheet, DC characteristics; 74HC levels per the
book's banked CMOS research).

The required range is set by the circuits this module must replace:
about 1 Hz (the 1 Hz 555 anchor) up to the low MHz range (the
Chapter 9 ring-oscillator races, ~18 MHz into the 4040, and the
4/8/16 MHz crystals). Timer1 covers that range, with the resolution
and accuracy limits worked out below.

#### 5.1 CTC mode — the clock generator

In CTC (Clear Timer on Compare Match) mode, the output pin OC1A
toggles on every compare match (COM1A set to toggle). The formula is:

```text
f = fclk / (2 × N × (1 + OCR1A)),   N ∈ {1, 8, 64, 256, 1024}
```

The output is a hardware 50% square wave with zero software jitter —
the compare match toggles the pin in hardware. Maximum CTC toggle
frequency is fclk/2 = **8 MHz**, at OCR1A = 0 and N = 1.

Worked anchor points, DERIVED at fclk = 16 MHz:

- **1 MHz exactly:** N = 1, OCR1A = 7 → 16 MHz ÷ (2 × 8) = 1 MHz.
- **1 Hz, exact:** N = 256, then 1 + OCR1A = 16 MHz ÷
  (2 × 256 × 1 Hz) = 31,250, which is an integer. OCR1A = 31,249
  gives f = 16 MHz ÷ (2 × 256 × 31,250) = **1.000 Hz** exactly.
- **1 Hz at the wrong prescaler, near-miss:** with N = 1024
  instead, 1 + OCR1A = 16 MHz ÷ (2 × 1024 × 1 Hz) = 7812.5,
  which is not an integer. OCR1A = 7812
  gives f = 16 MHz ÷ (2 × 1024 × 7813) = 16 MHz ÷ 16,001,024 ≈
  **0.999936 Hz** (error −64 ppm). OCR1A = 7811 gives ≈ 1.000064 Hz
  (+64 ppm). The lesson is the prescaler choice: at N = 1024 the
  nearest settable frequency is 64 ppm off 1 Hz, at N = 256 it is
  exact — pick the setting and print the actual frequency, not
  "1 Hz".
- **Frequency resolution at 1 Hz:** one OCR1A count changes f by
  1 ÷ 31,250 = **0.0032% (≈32 ppm)** at N = 256, and by
  1 ÷ 7812.5 ≈ **0.0128% (≈128 ppm)** at N = 1024.
- **Lowest CTC frequency:** N = 1024, OCR1A = 65535 →
  f = 16 MHz ÷ (2 × 1024 × 65536) ≈ **0.119 Hz**. Below 0.12 Hz the
  firmware must count compare matches in software (for example,
  toggle every K-th match).

One trap, verified in the datasheet (§20.12.2 and the CTC
description): **CTC is not double-buffered. Writing a TOP below the
current TCNT1 value misses the compare, and the counter runs to
0xFFFF first.** Changing frequency on the fly by writing OCR1A
directly can produce one wildly long half-period (up to 65,536
counts). Safe practice is to write the new TOP only from the
compare-match interrupt, or to accept the glitch and document it.
Fast PWM mode 15, below, *is* double-buffered when OCR1A is TOP —
one more reason to prefer it when duty control is wanted.

#### 5.2 Fast PWM mode 15 — duty-cycle control

Fast PWM mode 15 (WGM13:0 = 1111) uses OCR1A as TOP, and OCR1A is
double-buffered when used as TOP, so frequency changes land cleanly
at a period boundary. The formula is:

```text
f = fclk / (N × (1 + TOP)),   duty = OCR1x / (TOP + 1)
```

CTC toggle mode is 50% only; Fast PWM is the duty-cycle mechanism
on this chip.

Worked anchor points, DERIVED at fclk = 16 MHz:

- **1 Hz exactly:** N = 1024, TOP = 15624 →
  f = 16 MHz ÷ (1024 × 15625) = 1 Hz exactly; duty steps
  1 ÷ 15625 ≈ **0.0064%** per step.
- **1 MHz:** N = 1, TOP = 15 → f = 16 MHz ÷ 16 = 1 MHz; 16 duty
  steps = **6.25%** per step.
- **8 MHz:** TOP = 1, N = 1: 2 duty steps — duty is effectively 50%
  or nothing.

So duty control is fine at low frequencies and coarse at high ones:
that is a property of the counter, not a firmware bug, and the
display should show the actual duty step the hardware can produce,
not a finer number you typed in.

Duty is also limited by the load, not just by the timer. The binding
specification is the 74HC clock input's minimum pulse width, both
phases: 74HC4040 tW minimum **16 ns at 25 °C, 20 ns over
−40 °C to +85 °C** (Nexperia 74HC4040-Q100, Rev. 2, 8 Jun 2020);
TI SN74HC4040 (SCLS160D, Rev. D) gives tw minimum 18 ns at 4.5 V.
Using the worst case (20 ns), both the HIGH and LOW phases must be
at least 20 ns. DERIVED: at 1 MHz (1 µs period) the allowed duty
range is 2%–98%; at 10 MHz (100 ns period) it is 20%–80%; at 25 MHz
(40 ns period) only 50% works (20 ns + 20 ns = period); at 28 MHz
(35.7 ns period) the window is closed — 20 + 20 = 40 ns is longer
than the period. The 4040's headline fmax of 28 MHz (TI SCLS160D,
25 °C) cannot be satisfied together with the 20 ns over-temperature
tW at any duty. The over-temperature fmax of 19 MHz (TI SCLS160D)
*is* jointly satisfiable (period 52.6 ns, 50% → 26.3 ns ≥ 20 ns).
**Treat roughly 19–25 MHz as the practical ceiling for clocking a
4040 from this module; the 28 MHz headline is a 25 °C datasheet
number, not a bench promise.** The same arithmetic applies to the
74HC390 (tW 16 ns / 20 ns over temperature, TI CD74HC390 SCHS185C
Rev. C, Oct 2003; fMAX 30 MHz minimum at 4.5 V): at 30 MHz the
period is 33.3 ns and the 20 ns over-temperature window is likewise
closed. In practice the module's own top end (8 MHz in CTC toggle
mode) is below that ceiling, so the load limit bites only if a
faster output is ever added — but the rule belongs here, where duty
is set.

#### 5.3 Jitter and accuracy — the resonator, not a crystal

Hardware CTC and Fast PWM outputs have zero software jitter. The
only error is the clock source's frequency offset — a *rate* error,
not cycle-to-cycle jitter. And the clock source on the classic Nano
and Uno R3 is a ceramic resonator, not a crystal.

The Uno R3's ATmega328P is clocked by a Murata CSTCE16M0V53-R0
ceramic resonator (board designator Y2). The 16 MHz crystal Y1 on
the board belongs to the ATmega16U2 USB chip, not to the 328P.
(Murata CSTCE16M0V53C-R0 datasheet, Arrow-hosted copy updated
02/03/2025; Uno R3 bill of materials — see the UNVERIFIED note
below on the C/Z variant.) The Nano is also a resonator, per
analysis of its schematic. Murata's numbers for the CSTCE16M0V53C-R0:
**±0.50% maximum frequency tolerance; ±0.15% maximum shift by
temperature; ±0.10% maximum aging.** (Z variant: ±0.30% temperature,
±0.20% aging.)

DERIVED, from the ±0.50% tolerance alone:

- 0.005 × 600 s = **3 seconds per 10 minutes**;
- 0.005 × 86,400 s = **432 seconds per day**;
- at 1 MHz the output is off by up to 5 kHz; at 1 Hz, by up to 5 ms
  per second — visible on a stopwatch within a minute.

Worst-case stack, Z-variant (0.50% + 0.30% + 0.20% = 1.0%):
**6 seconds per 10 minutes**, 864 seconds per day. Worst-case
stack, C-variant (0.50% + 0.15% + 0.10% = 0.75%):
**4.5 seconds per 10 minutes**, 648 seconds per day. The Nano
BOM lists the part without a C/Z suffix and the schematic prints
no part number, so which stack applies to a given board is a
read-the-markings check; the book's worst case is the Z stack,
6 s. For scale, a
crystal at ±10 ppm would drift 6 ms per 10 minutes — roughly 500
times better — which is why any claim in this chapter about "set the
frequency and trust it" has to carry the resonator number with it,
not a crystal number. The internal RC oscillator is far worse
(8.0 MHz nominal, 7.3–8.1 MHz operating range; factory calibration
±10% — ATmega328P datasheet, Table 32-5) and is never the clock
source for this module.

Short-term (cycle-to-cycle) resonator jitter is not specified in the
Murata datasheet — the specification table lists only frequency
tolerance, temperature shift, aging, resonant impedance, and load
capacitance, and neither the C- nor the Z-variant datasheet specifies
any short-term stability figure (Murata CSTCE16M0V53C-R0 /
CSTCE16M0V53Z-R0, Arrow-hosted copies, read directly) — so there is
no jitter number to print, and it is unmeasurable on a no-scope bench
anyway. The 74HC load's own propagation delay
(4040 CP→Q0 17 ns typical / 30 ns maximum at 4.5 V, Nexperia
74HC4040-Q100 Rev. 2) is a *delay*, not jitter: every edge is delayed
by the same amount, so the counter still sees a clean clock.

Interrupts do not move a hardware-generated edge, but they do move
everything the firmware *counts* or *supervises* — which matters in
§§6–7. Interrupt entry on the ATmega328P is 4 clock cycles minimum
to enter the interrupt routine plus a 3-cycle jump to the vector, and
RETI takes 4 cycles (ATmega328P datasheet, §11.7.1). At 16 MHz that
is 7 × 62.5 ns = **437.5 ns** to the first interrupt-routine
instruction, and 250 ns to return. A clock interrupt can also be
delayed by an in-progress interrupt — principally the Timer0 overflow
interrupt behind `millis()` — by that routine's remaining run time.
That duration is about 6 µs (see below), so an interrupt-counted
feature can be delayed by up to ~6 µs when it loses the race with
the `millis()` tick.

> **UNVERIFIED — Uno resonator variant.** The Uno bill of materials
> lists "CSTCE16M0V53-R0" without the C/Z suffix, so the exact
> variant on a given board — and therefore whether the temperature
> shift is ±0.15% or ±0.30% — is not established from the bill of
> materials alone. Resolution: read the markings off a physical
> Uno R3 board. The ±0.50% tolerance, which drives the headline
> 3 s per 10 minutes, is the same for both variants.
>
> **Nano resonator — settled 2026-12-05 (was MOD-U8).** Arduino's
> Nano Rev. 3.2 schematic (30 Dec 2014) shows Y1, 16 MHz, as a
> three-terminal device with its centre terminal grounded and no
> load capacitors — a ceramic resonator, not a crystal. The part
> is the Murata CSTCE16M0V53 family (Nano 3.1 BOM). See the
> settled MOD-U8 paragraph at the end of Build 4 for the
> variant-dependent worst case (C: 4.5 s, Z: 6 s per 10 minutes).
>
> **Timer0 overflow interrupt duration — resolved 2026-12-08.**
> The Timer0 overflow interrupt behind `millis()` costs about
> 6 µs at 16 MHz — 98 clock cycles (6.1 µs) on the usual path,
> 103 cycles (about 6.4 µs) on the roughly one-in-forty-two
> overflows where the fractional-millisecond carry fires.
> DERIVED: the Arduino AVR core source (ArduinoCore-avr,
> `wiring.c`, `TIMER0_OVF_vect`) compiled with avr-gcc 7.3.0
> (`-Os -mmcu=atmega328p -DF_CPU=16000000L`) and counted
> instruction by instruction — a static count of the real code,
> exact on the AVR, not a hardware measurement. For the output
> pin itself this does not matter when CTC/Fast PWM generates
> the waveform in hardware; it matters only for the counting
> and stopping in §§6–7.

#### 5.4 The 1-2-5 frequency steps

One click of the encoder is one step, always — no acceleration.
(Turn faster → bigger steps feels good and is a beginner trap: it
makes the knob's behaviour depend on how fast you turn it, which
makes the displayed frequency unpredictable from the knob position
and makes the "one click = one step" mental model false. For a
debugging instrument, predictability beats cleverness.) The steps
follow the 1-2-5 sequence per decade:

```text
… 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, … Hz
```

so a full turn of 24 clicks spans 8 decades in principle (3 clicks
per decade: 1 → 2 → 5 → 10), limited in practice by the achievable
frequency range (§5.1–5.2) — for example, starting at 1 Hz, 3 clicks
reaches 10 Hz, 6 clicks reaches 100 Hz, and 9 clicks reaches 1 kHz.
The mapping from clicks to frequency is a pure function of the click
count, so the single-step and run-mode behaviours in §§3 and 6–7
stay describable. The encoder reports relative movement; the
firmware maps clicks to a value, and the display shows the value.

#### 5.5 Dual-phase output — a DERIVED design, not a datasheet example

Normal operation is **one clock most of the time**. Dual-phase is a
supported mode, not the default state: two outputs at the same
frequency, phase-shifted, for the bench circuits that need two
related clocks. Both outputs are on Timer1 (OC1A on pin 9 and OC1B
on pin 10 — PROVISIONAL pin assignment, §1).

The design is DERIVED, and this chapter says so explicitly: **it is
not a datasheet example.** No phase-lock or timer-sync feature is
described in the ATmega328P datasheet §§20–22; Timer1 and Timer2
cannot be phase-locked in hardware, and two independent timers
started by software would have a start skew of at least one CPU
cycle and no defined phase relationship. The design below works
around that by putting both outputs on the *same* timer.

**Fast PWM mode 15, OCR1A = TOP, COM1A = COM1B = toggle.** Both
OC1A and OC1B are 50% square waves at the same frequency:

```text
f = fclk / (N × (1 + TOP))
```

offset by OCR1B counts. DERIVED phase:

```text
phase = 360° × OCR1B / (TOP + 1)
phase step = 360° / (TOP + 1)
```

Worked values, DERIVED at fclk = 16 MHz:

- At 1 Hz (TOP = 15624, §5.2): phase step = 360° ÷ 15625 ≈
  **0.023° per step**. Setting OCR1B = 3906 gives
  360° × 3906 ÷ 15625 ≈ 90.0°.
- At 1 MHz (TOP = 15, §5.2): phase step = 360° ÷ 16 = **22.5° per
  step**. The only settable phases are multiples of 22.5°: 0°,
  22.5°, 45°, 67.5°, 90°, and so on. A requested 30° shift lands on
  22.5° or 45°, and the chapter must say so.

Limits, all part of the design: **50% duty only** (toggle mode gives
no duty control — if you need a duty other than 50%, dual-phase is
not available in this form); both outputs are on Timer1; phase is
set in whole timer counts, so it quantises coarsely at high
frequencies (§5.5 table above) and finely at low ones. Both outputs
are 5 V, so the level story is the same as the single output (§5):
no translator needed for 74HC inputs.

> **UNVERIFIED — two outputs at different frequencies
> simultaneously.** Two outputs at *different* frequencies at the
> same time — for example 4096 Hz into feed point A and 1 Hz into
> feed point B in run mode — is a different, not-yet-specified
> firmware problem, and is **not** presented as solved anywhere in
> this section. Timer1 produces one frequency for both of its
> outputs, so two simultaneous frequencies would need a second timer
> or a second peripheral, with its own resolution, accuracy, and
> start-phase behaviour. Resolution: specify the requirement (which
> frequencies, which feed points, whether the two must start in a
> defined phase relationship), then design and verify the firmware
> for it. Until then, this chapter promises one frequency at a time,
> on one or (in dual-phase mode) two outputs.

### 6. Run-for-X-pulses

Run-for-X means: the module emits exactly X complete clock pulses,
then stops with the output left at a steady level. "Exactly" means
the Xth pulse is a full pulse — stopping mid-pulse and truncating it
below the load's 16–20 ns minimum width would make the load miss the
pulse, so the stop must land on a period boundary, after the Xth
pulse has completed. In CTC toggle mode one full pulse is two
compare matches (two toggles); the firmware counts *periods*, not
toggles, and stops on the match that ends the Xth period.

#### 6.1 The overshoot law

Stopping is a race: between the moment the firmware decides "X
reached" and the moment the output actually stops, the clock keeps
running. DERIVED, on both the mechanism and the numbers:

```text
overshoot ≈ f_out × t_stop
```

where t_stop is the delay from the Xth-pulse event to the output
actually stopping. Exact stop requires t_stop to be much smaller
than one output period (T_out).

On the ATmega328P there is no hardware pulse-count stop — no
equivalent of a pulse-counter peripheral that stops an output by
itself. Stopping is by interrupt: count compare-match interrupts,
and on the match that ends the Xth period, disable the timer output
in the interrupt routine. The overshoot floor is therefore set by
the interrupt entry alone: 437.5 ns (§5.3), before any routine body
or disable step. DERIVED:

- At **8 MHz** output (125 ns period), entry latency alone is
  ≈ 3.5 periods → **at least 3–4 extra pulses are unavoidable**.
  Exact stop at MHz rates by interrupt counting is impossible.
- At **1 MHz** (1 µs period), entry alone is ≈ 0.44 of a period,
  and the routine body and disable add more — expect at least one
  extra pulse, and do not quote an exact number without measuring
  t_stop on hardware.
- At **1 kHz** (1 ms period), 437.5 ns is 0.04% of a period →
  exact stop in practice.

The honest chapter line is: **exact stop up to low-kHz rates; above
that, expect overshoot of roughly f_out × ~0.5 µs.** The "~0.5 µs"
is the interrupt-entry floor rounded up for the routine body; it is
a DERIVED estimate, not a measured t_stop. One tempting fix does not
work as a guarantee: stopping early by the expected overshoot
(for example, aiming the interrupt at pulse X−4 when running at
8 MHz) works only if t_stop is *stable*, which it is not when a
competing interrupt (Timer0/`millis()`, about 6 µs — §5.3)
can interpose. Present that anticipation trick as an experiment, not
a guarantee.

The counting point must be named every time run-for-X is used,
because "X pulses" is ambiguous without it (see §8). X pulses into
feed point A is not the same experiment as X pulses into feed point B.

### 7. Run-for-N-minutes

Run-for-N-minutes is the same clock, stopped by time instead of by
count. Timer1 CTC's longest single period is N = 1024,
OCR1A = 65535, giving a full period of
2 × 65536 × 1024 ÷ 16 MHz ≈ **8.39 s** (DERIVED) — so minutes need
software counting of periods (or of Timer0/`millis()` ticks; the
accuracy is the resonator's accuracy either way). `millis()` rolls
over after about 49.7 days, which is irrelevant at minute scale.

The duration error is the same resonator error as the frequency
error (§5.3), because both come from the same 16 MHz source. DERIVED:

- ±0.50% tolerance → **3 seconds per 10 minutes**; worst-case stack
  1.0% → **6 seconds per 10 minutes** (Z variant; the C variant
  stacks to 0.75%, 4.5 s — see §5.3).
- The *number of pulses* delivered in N minutes is accurate to the
  same ±0.5%–1.0%: at 1 kHz for 10 minutes, 600,000 pulses ± 3,000
  (tolerance alone).

Whether the Nano module can run the Chapter 11 ten-minute comparison
(555 against crystal) is therefore not promised here: its 3 s per
10 minutes has to be compared against the 555's own 10-minute drift
first. See the settled note below.

> **The ten-minute comparison — settled 2026-12-05 (was MOD-U8).**
> The module cannot judge a trimmed 555 against a crystal: the
> Nano's own error over 10 minutes is ±3 s from tolerance alone
> (worst case 4.5 s for the C-variant resonator, 6 s for the Z
> variant) against the trimmed 555's 2.3–3.8 s. The 10-minute run
> stays a frequency check of the module itself; see the settled
> MOD-U8 paragraph at the end of Build 4.

### 8. Single-step: one pulse is not one second

The single-step pulse itself is a DESIGN VALUE: **hold it for
1 ms**. The binding specification is the load's clock-input minimum
pulse width, both phases — 74HC4040 tW minimum 16 ns at 4.5 V /
25 °C, 20 ns over −40 °C to +85 °C (Nexperia 74HC4040-Q100 Rev. 2);
TI SCLS160D gives tw minimum 18 ns at 4.5 V; the 74HC390 is the
same 16 ns / 20 ns over temperature (TI CD74HC390 SCHS185C Rev. C).
DERIVED margin: 1 ms ÷ 20 ns = **50,000×** over the worst-case
minimum width. The pulse is generated in firmware, so its width is
exact and repeatable — unlike a finger on a bare push-button. The
4040 and the 390 clock on the **falling edge** of their clock inputs
(the 4040 advances on the HIGH-to-LOW transition of CP; same for the
390's nCP inputs), so the single-step pulse must present a clean
falling edge with the HIGH phase at least 20 ns before it and the LOW
phase at least 20 ns after it — trivially satisfied by a 1 ms pulse.
Input rise/fall is capped at 500 ns maximum at 4.5 V (TI SCLS160D);
microcontroller GPIO edges are far faster, so that is not a
constraint. The debounce contract that makes it exactly one burst is
§3.3; the pulse width here is only half the story.

The other half is where the pulse goes. **One pulse is not one
second.** The 4040 divides by 4096 at Q11, so stepping the clock
into feed point A — the 4040's clock input — advances the counter by
one count per pulse, and **4,096 pulses make one second-tick** at the
output of the divide-by-4096 stage. If you want to step seconds — to
walk a seconds display forward one second per press — you must feed
the single-step pulse into **feed point B**, downstream of the
divide-by-4096 stage, where one pulse advances the seconds stage by
one. Feeding 4,096 presses into feed point A to get one second-tick
is not a workaround; it is a miscount waiting to happen, and it
wears out the STEP button for nothing. The same naming rule applies
to run-for-X (§6): always say which feed point the X pulses go
into, because X pulses at A and X pulses at B are different
experiments by a factor of 4,096.

## Bench builds

### The software contract — read this before you wire anything

The module has two clock outputs and two places the clock can go,
and the contract between them is the first thing to settle, because
every build below depends on it.

- **Feed point A** is the 4040 CP, pin 10. It replaces the NE555.
  The module outputs 4096 Hz (or any frequency you set); the 4040
  divides by 4096 exactly as before, so Q11 is 1 Hz when the module
  outputs 4096 Hz. Every check from the sequential-logic chapter
  works unchanged.
- **Feed point B** is the 390 units CP0, pin 1. It bypasses the
  4040. The module outputs 1 Hz (or any frequency) straight to the
  seconds counter. This is the only feed point at which one pulse
  is one second.
- **One output drives at a time.** In single-feed operation only
  one of the two outputs is live. The idle output is parked — held
  at a fixed level by the firmware, never left floating, never
  toggling. A floating or toggling idle output wired into a clock
  input is a fault: the counter will count noise on it.
- **The parked level and the mode-change rule are the contract.**
  Both outputs park LOW (settled 2026-12-04). After the inverting HC14 gate on each path, the counter input sits HIGH while parked, and a parked output does not move until it is next driven — so parking it, and flipping modes while it is parked, present no edge to its counter. The first edge when it is driven again is a falling edge at the counter input: the first count of the resumed operation. When the mode changes mid-count, the firmware finishes the current burst, then switches (settled 2026-12-04) — for
  example, flipping RUN to STOP halfway through a period waits for the period to end, and
  moving the clock from feed point A to feed point B while the
  counter is mid-count waits for the burst to end. The counters in this book count on the
  HIGH-to-LOW (falling) edge, so any change of level that presents
  a falling edge to a counter input is a count, whether you meant
  it or not. The contract must guarantee that parking, unparking
  and mode changes present **no** falling edge to a counter that
  is not supposed to count.

**Parked level and mode change — settled 2026-12-04 (was MOD-U1).** Both outputs park LOW, so each counter input sits HIGH while parked and the first edge on resuming is a falling edge — the first count of the resumed operation. A parked output does not move until it is next driven. On a mode change mid-count, the firmware finishes the current burst, then switches. The bench test is: park the idle output, count for 60 seconds (expect zero change), flip modes ten times (expect zero change), then unpark and confirm counting resumes, the first count arriving on the first edge after unparking.

- **The bench-simple alternative stays available.** Instead of two
  outputs, you can use one output and one wire moved by hand
  between two header pins — one header pin wired to feed point A,
  one to feed point B, and you move the clock wire between them
  (bench track §3.1 option (a)). It is visible, it cannot be
  mis-set by software, and it teaches you where the clock actually
  goes. Nothing in the builds below requires the two-output
  arrangement; Build 3 works either way, and the book shows the
  jumper first.

### Provisional pin assignment — PROVISIONAL, all of it

| Nano pin | Goes to | Note |
|---|---|---|
| D9 (OC1A) | Clock output 1 → HC14 gate 1 input (pin 1) | Timer1 output; verified as OC1A in DS40002061B |
| D10 (OC1B) | Clock output 2 → spare HC14 gate → 390 CP0 (feed point B) | Timer1 output; verified as OC1B in DS40002061B |
| D2 | Encoder A | PROVISIONAL |
| D3 | Encoder B | PROVISIONAL |
| D4 | STEP button | PROVISIONAL, polled, not interrupted |
| D5 | RUN/STOP toggle | PROVISIONAL |
| TBD | Step-size cycle button | PROVISIONAL — pin not yet assigned; 1 pin, pulled up, pressed LOW |
| A4 | LCD SDA | PROVISIONAL — see MOD-U5 |
| A5 | LCD SCL | PROVISIONAL — see MOD-U5 |
| 5V, GND | Breadboard 5 V and GND rails | One power source at a time — see Gotchas |

The D9/D10 assignments are the only ones the datasheet fixes:
OC1A is pin 9 and OC1B is pin 10 on the ATmega328P
(DS40002061B). Everything else is a drafting choice, marked
PROVISIONAL until confirmed against the Nano pinout. Do not
treat this table as a schematic — see the schematic assessment
at the end of this section.

---

### A note on schematics

There is no schematic in this chapter yet. A schematic needs every wire specified with pin numbers given, and this research leaves several wires unspecified: the pin assignment in the table above is PROVISIONAL and has not been fully verified against the Nano schematic (A4/A5 are now verified — see MOD-U5 — the rest are not); the dual-phase-to-feed-point mapping is unspecified (MOD-U2); and the PEC11R's breadboard fit and the toggle's mounting are undecided (MOD-U7). Any schematic drawn now would invent the answers to those questions. The schematic becomes drawable when the firmware specification settles them and the pin assignment is confirmed — until then, the wiring is described in the builds below, pin by pin, with every provisional assignment marked as such.

### Build 1 — First clock: Nano + LCD + one output into feed point A

**Goal:** the module replaces the NE555 and drives the
sequential-logic bench at 4096 Hz, and the LCD shows RUN/STOP and
the set frequency. Nothing else is wired yet.

**What you need (new):** classic Nano, USB data cable (not
charge-only — a charge-only cable powers the board but cannot
program it), 1602 LCD with PCF8574 backpack, 10 kΩ potentiometer
only if your LCD has no backpack trimpot (most backpacks carry
their own contrast trimpot; see MOD-U5).

**1. Take the 555 out.** Power off. Remove the NE555P from the
breadboard entirely and put it aside — it is still a good chip.
Remove its timing parts too (RA 1 kΩ, RB 15 kΩ + 10 kΩ trimmer,
10 nF timing capacitor, 10 nF CONT capacitor) and keep them
together in a bag labelled "555 clock". Do not leave the 555
fitted with its OUT wire removed: an unpowered 555 left in the
socket with its pins on the rails can back-power through its
protection diodes. Removing the chip removes the question.
Everything downstream of the 4040 — the 390, the LEDs, the
reset-at-60 AND/OR, the debouncer — is untouched. The debounced
manual RESET still works exactly as before; it is a separate
button from the module's STEP button.

**2. Power first, clock last.** Fit the Nano across the
breadboard ditch (or beside the board on jumpers if you are
using the Uno). One power source at a time: USB cable **or**
bench supply, never both. Run 5 V and GND from the Nano to the
breadboard rails. Meter the 5 V rail: expect 4.75–5.25 V. Below
4.75 V, the supply or the cable is the fault — stop. The clock
wire goes in last, after the power is proved.

**3. The clock path.** Nano D9 → HC14 gate 1 input (pin 1) →
HC14 gate 1 output (pin 2) → 4040 CP (pin 10). That is the
sequential-logic chapter's proven stage, reused: the HC14's
Schmitt input cleans up the edge, and its output is a full
0–5 V swing into the 4040. The HC14 inverts, so the 4040 sees
one falling edge per module period — the same as it saw from
the 555 through the same gate, and the seconds start half a
cycle later, which is meaningless for a free-running counter.
Keep the 100 nF decoupling at every IC, including the HC14 you
already have. Keep the clock wire short: a long jumper draped
across the board is an antenna at the module's higher
frequencies, and the habit is free to learn at 4096 Hz.

**4. The display, scanner first.** Wire the backpack: VCC to the
5 V rail, GND to the GND rail, SDA and SCL to the Nano
(PROVISIONAL A4/A5). Then run the I²C scanner sketch before you
run any LCD code. The scanner reports the address it finds —
use that address. Do not type 0x27 from memory: the PCF8574
answers 0x20–0x27 and the PCF8574A answers 0x38–0x3F (TI
PCF8574, SCPS068J Rev. J, Mar 2015; TI PCF8574A, SCPS069D
Rev. D), and on the common backpack boards the address pins sit
HIGH through pull-ups, giving 0x27 for the PCF8574 or 0x3F for
the PCF8574A. The two chips are functionally identical and the
backpacks look identical; only the chip marking and the address
differ. A sketch that silently does nothing at the wrong
address is the most common I²C LCD failure, and it looks
exactly like a dead display.

**5. If the LCD shows nothing, turn the contrast pot first.**
With V0 at the wrong voltage the display is blank even when
everything else is perfect. Turn the contrast pot (or the
backpack trimpot) slowly from end to end and watch for faint
boxes on the top row — the row of blocks that appears when the
LCD is powered but uninitialised. Only after the boxes appear
do you re-check wiring. The `hd44780` library's
`hd44780_I2Cexp` class auto-detects the address *and* the
backpack's P0–P7 pin mapping, and its `I2CexpDiag` sketch
reports what it found. Do not use a library that hard-codes
the mapping: the P0=RS, P1=R/W, P2=E, P3=backlight,
P4–P7=D4–D7 mapping is a board convention, not a datasheet
fact, and about half a dozen wirings exist in the wild.

**6. Prove it — the seconds counter is the instrument.** Set the
module to 4096 Hz at feed point A. The 4040 divides by 4096,
so Q11 is 1 Hz and the seconds advance once per second. Time
60 ticks against a stopwatch: expect 60.0 s. Then set 40960 Hz
and time 60 ticks: expect 6.0 s. Set 409.6 Hz: expect one tick
every 10 s, six ticks in 60 s. If the display says 4096 Hz and
the counter advances at 1 Hz, display and output agree. If the
display says 4096 Hz and the counter advances at 10 Hz, the
display is showing the *set* frequency and the output is
generating something else — a firmware bug, not a wiring fault.
Trust the counter over the display when they disagree: the
display is a readout of intent, the counter is a readout of
fact.

**Accuracy — know what your clock is worth.** The Nano's
ATmega328P runs from a ceramic resonator, not a crystal: a
Murata CSTCE16M0V53-R0, tolerance ±0.50% maximum. DERIVED:
±0.5% at 1 Hz is ±0.005 Hz; over a day that is
0.005 × 86,400 = **432 s/day**; over the 10-minute comparison
run, ±0.5% × 600 s = **3 s**, and the worst-case stack
(tolerance + temperature + ageing) reaches 1.0%, or **6 s per
10 minutes** (Z variant; 0.75%, 4.5 s for the C variant — see
§5.3). Your "4096 Hz" can genuinely be 4075–4117 Hz and
still be inside its specification — the 60-tick check will
show it, and that is the check doing its job, not the module
failing. See MOD-U8 for what this means for the 10-minute
comparison.

> **MOD-U5 (backpack board details) — half resolved 2026-12-06.**
> The I²C pins are now verified against the Nano schematic:
> Arduino's Nano Rev. 3.2 schematic shows header A4 wired to IC3
> pin 27, PC4(ADC4/SDA), and A5 to pin 28, PC5(ADC5/SCL) — so
> SDA = A4, SCL = A5 on the classic Nano, as this chapter prints.
> What is still not verified — and cannot be, from any datasheet —
> is a given cheap backpack's own board: whether it fits pull-up
> resistors on SDA/SCL, and of what value, plus its contrast
> trimpot value and backlight transistor type, which vary by
> backpack batch (display track §10). That half stays open as an
> inspect-your-board check: inspect the actual backpack board (or
> its seller's schematic, if one exists); do not print pull-up
> values for "the" backpack.
>
> **MOD-U4 (whole-board Nano current) — resolved 2026-12-06, chip
> half.** Direct read of Microchip DS40002061B §30.2.4, Table 30-5
> (p. 325): the guaranteed current-consumption rows stop at 8 MHz
> — Active 1 MHz/2 V 0.3 typ / 0.5 max mA, 4 MHz/3 V 1.7 / 2.5 mA,
> 8 MHz/5 V 5.2 typ / 9.0 max mA. There is no 16 MHz row in the
> table: no 16 MHz chip current is specified. The only 16 MHz
> figure in the datasheet is the typical-characteristics graph,
> Fig. 31-333 (§31.8.1, p. 502), read visually: the 5.0 V curve
> sits at about 10 mA at 16 MHz (graph-read, ±~1 mA; §31 states
> these figures are typical behaviour, not tested in
> manufacturing — and the graph at 8 MHz reads ~6 mA against the
> table's 5.2 mA typ, so treat any graph read as approximate). No
> whole-board figure for the classic Nano is published by Arduino;
> the board adds the FT232RL USB chip, the LM1117 regulator's
> ground current, and the power LED on top of the chip. What
> remains is a bench step: meter the assembled board in series
> with the 5 V lead (10 A range first), per Build 1 step 2. The
> budget below now uses the ~10 mA graph estimate for the chip.

**Current budget (DERIVED ESTIMATES, arithmetic shown).** The
logic bench draws about 10 mA running and under 20 mA even with
every LED lit (8 BCD LEDs × 2.3 mA = 18.4 mA all-lit ceiling;
worst real count 59 lights 4 LEDs = 9.2 mA). Adding the Nano:
logic + LEDs ≈ 9.3 mA + ATmega328P chip ~10 mA (16 MHz,
Fig. 31-333 graph-read estimate, not a spec row — see MOD-U4) +
board overhead allowance 15 mA (allowance, not a value) ≈
**35 mA total — about 7% of the USB 2.0 ceiling of 500 mA**.
The LCD logic adds 1.0–1.5 mA at 5 V (Winstar WH1602D spec,
22 Aug 2006). The backlight is the swing item: 80–150 mA for
the Winstar yellow-green variant against ≤15 mA for another
generic variant — a 10× spread for parts sold under the same
"1602" name. Read the backlight figure off *your* module's
specification (MOD-U6) and meter the total; even the hungriest
combination stays under the 500 mA ceiling with margin, but
only if you budget for the module you actually bought.

**LCD backlight current — settled 2026-12-06 (was MOD-U6).** There is no single "1602 backlight current": 80–150 mA (Winstar WH1602D yellow-green) versus ≤15 mA (generic module spec) — a 10× spread for parts sold under the same "1602" name, because the backlight LED configuration differs by module. Read the figure off your own module's specification, or meter it in series with the 5 V lead; do not print either figure as universal. Either way the whole module stays inside the 500 mA USB ceiling with margin — see the current budget above.

---

### Build 2 — Encoder + STEP + RUN/STOP wired and working

**Goal:** all three human inputs work, and each one does exactly
one job. No clock is connected to the bench yet in this build —
prove the inputs on the display first, then connect the clock.

**The encoder.** Bourns PEC11R-4215F-S0024 (Bourns PEC11R
datasheet, REV. 04/26): 24 detents, 24 pulses per 360°, with
push-switch — one full quadrature cycle per click. Decoded from
the ordering table: 4 = PC pin, horizontal/rear facing;
2 = 24 detents; 15 = 15.0 mm shaft; F = metal flatted shaft;
S = push momentary switch; 0024 = 24 pulses per 360°.
Contact bounce 2.0 ms maximum at 15 RPM; contact rating
10 mA at 5 V DC; maximum operating speed 60 RPM (one turn per
second — a fast flick can exceed it, and beyond 60 RPM bounce
and wear are no longer specified). Wire A and B to the Nano
(PROVISIONAL D2/D3) with 10 kΩ pull-ups to the 5 V rail, and
the common to GND. Fit Bourns' own suggested filter on each
line: 10 kΩ series resistor and 0.01 µF (10 nF) capacitor to
ground. DERIVED time constants: discharge τ = 10 kΩ × 0.01 µF
= **0.10 ms**; charge τ = 20 kΩ × 0.01 µF = **0.20 ms**. Both
are an order of magnitude shorter than the 2 ms bounce they sit
in front of — which is the point: Bourns' filter is a spike
filter, not a bounce swallower. Do not present 0.1/0.2 ms as
"the debounce time".

**How the firmware reads the knob — the rule that matters.**
Detents are not pulses and one edge is not one click. With 24
pulses per revolution and 4 edges per pulse, one click is 4
state changes, and firmware that counts every edge without
dividing by the right number moves the frequency 2× or 4× per
click. The decoder is a 16-state table over the A/B lines —
that table *is* the encoder's debounce. Do **not** debounce
the encoder with a time window: a 20 ms stability rule on A/B
swallows genuine edges above ~12 RPM (DERIVED: at 24
pulses/rev, one edge every 10.4 ms at 60 RPM). Buttons get a
time window; the encoder gets the state table. That asymmetry
is the single most important firmware point in this build.
One click is one step, always — no acceleration (turn faster,
bigger steps) in the first firmware: it makes the displayed
frequency unpredictable from the knob position and breaks the
one-click-one-step mental model. The knob has no zero: an
incremental encoder reports change since power-on only, so
turning it while the module is off changes nothing the firmware
knows about.

**The 1-2-5 steps.** One click moves the frequency one step in
the sequence 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000 …
within each decade — the same 1-2-5 spacing as the resistor
values you already know. Worked: from 100 Hz, one click up is
200 Hz, the next is 500 Hz, the next is 1 kHz. Twenty-four
clicks is one full turn of the knob, and one full turn moves
the frequency by 24 steps — eight decades in principle, since
three steps make a decade (1, 2, 5). The
display shows the set frequency live as you turn, so you stop
at the value you want; a display that only updated on a button
press would make setting a frequency guesswork.

**STEP — its own button.** Omron B3F-1000, 6 × 6 mm through-hole
tactile switch, SPST-NO (Omron B3F datasheet, Cat. No.
A070-E1-08): bounce 5 ms maximum, operating force
0.98 ± 0.29 N, durability 1,000,000 operations minimum.
One side to GND, the other to the Nano (PROVISIONAL D4) with
a 10 kΩ pull-up to 5 V. Pressed reads LOW, released reads HIGH
— the book's active-low convention everywhere. Do not use the
encoder's built-in push-switch for STEP: it takes ~6 N to press
(610 gf, Bourns PEC11R REV. 04/26 — DERIVED: 610 × 9.80665 mN
≈ 5.98 N), it is on the knob you are turning, and its life is
20,000 actuations against the B3F's 1,000,000 — and STEP is the
most-pressed input on the module. The push-switch is fitted
and wired to nothing: leave its terminals unconnected, and say
so, or a reader will assume it must go somewhere.

**STEP semantics — the firmware contract.** The firmware acts
on the press *edge* (the debounced HIGH → LOW transition), not
on the button being down. Exactly the selected number of pulses per press. Held
down for 5 seconds: one burst, then nothing — no auto-repeat.
Release emits nothing, and a new press cannot be accepted
until the firmware has seen the debounced released state
(HIGH, stable for the 20 ms window): that re-arm is what stops
release bounce counting as a second press, and what stops a
button held through a run/stop mode change from firing on the
mode change. A press in run mode does nothing — it is
discarded, not deferred. A press while a previous pulse is
still being emitted is queued once at most, or ignored; the
pulse here is 1 ms (see Build 3), so a human cannot press
twice inside it and the distinction is academic at this width.
Debounce: sample every 1 ms, accept a change after 20 ms of
continuous stability — four times the B3F's 5 ms maximum, ten
times the PEC11R's 2 ms maximum. Poll the button on the 1 ms
tick; do not wire a raw mechanical contact to an
edge-triggered interrupt without debouncing.

**RUN/STOP — a level, not an edge.** A maintained SPDT toggle,
On-None-On (C&K E101 series, e.g. E101SD1CBE — decoded in §4.1:
S actuator .500" high, D1 bushing .250" high unthreaded, C PC
thru-hole termination, B gold contacts, E epoxy seal). Common to GND; one throw to the Nano (PROVISIONAL
D5) with a 10 kΩ pull-up to 5 V; the other throw unconnected.
The pin reads LOW in one position and HIGH in the other — and
the pulled-up (open-throw, HIGH) position **must be STOP**, so
that a slide switch left halfway reads as STOP, not RUN. Never
describe the toggle as "on" or "off" — it is RUN or STOP, and
the panel must be labelled. Never wire the toggle in series
with the clock wire: a switch in the clock line makes and
breaks the clock mid-cycle and produces runt pulses the counter
counts as extra edges. The switch is an input to the Nano; the
Nano stops the clock cleanly. The firmware reads the toggle
level continuously, accepts a mode change only after 20 ms of
stability, and reads it once it is stable at power-on — the
module powers up in STOP, and a toggle left in RUN at power-on
must not produce a burst of clock before the firmware notices.
While in STOP the encoder still sets the frequency (the display
shows the set frequency; the bench is silent). While in RUN the
encoder also still sets the frequency — the running clock
changes speed live. Neither mode locks the encoder out.

> **MOD-U7 (encoder and toggle mounting) — C&K half resolved
> 2026-12-06.** The C&K E101SD1CBE order code is now decoded from
> the C&K E series datasheet: E101 (SPDT On-None-On) + S actuator
> .500" high + D1 bushing .250" high, unthreaded + C PC thru-hole
> termination + B gold contact material + E epoxy seal
> (Build-A-Switch p. F-17; switch-function table p. F-18; bushing
> p. F-19). What is still open is the PEC11R's breadboard fit
> (PC-pin pitch, panel-mount body on a breadboard — inputs track
> U-6) and the toggle's mounting — panel, bracket, or flying
> leads — which is undecided (inputs track U-14). Resolution:
> bench-test the PEC11R in a breadboard and decide panel-mount
> versus breakout before any layout is drawn.
> The breadboard-friendly alternative for RUN/STOP is the C&K
> SS-12D1305-G slide switch (1P2T, non-shorting), verified as a
> part number — but note that a slide can be left halfway, which
> is exactly why the pulled-up position must be STOP.

**Prove it.** With the clock still disconnected from the bench:
turn the encoder and watch the display step 1-2-5; flip the
toggle and watch the display say RUN and STOP; with the selector at 1, press STEP and
watch the display (or a single LED on the clock output through
1 kΩ) show one pulse per press. Then hold STEP for 5 seconds:
exactly one pulse. Then press 20 times slowly: exactly 20
pulses. Any other result is a firmware fault, in this order:
double counts mean bounce leaking through (lengthen the window);
counts on release mean the re-arm logic is missing; counts while
held mean the code is level-triggered, not edge-triggered.

---

### Build 3 — Feed points + single-stepping seconds at feed point B

**Goal:** you can move the clock between the two feed points,
and single-stepping steps *seconds* — the module working as a
sequential-circuit debugger.

**One pulse is not one second at feed point A.** The 4040 divides
by 4096. One pulse into its CP advances the divider by one count
out of 4096; Q11 does not move. DERIVED:

```text
Feed point A: pulses per second-tick = 4096
  run-for-X-pulses at A = X / 4096 seconds of counter time
  run-for-60-seconds at A = 4096 × 60 = 245,760 pulses
Feed point B: pulses per second-tick = 1
  run-for-X-pulses at B = X seconds
  run-for-60-seconds at B = 60 pulses
```

The chapter must name the feed point every time it uses
run-for-X-pulses, or the feature is ambiguous by a factor of
4096. Run-for-X at feed point B: set X = 10, run, expect the
seconds counter to advance by exactly 10. Set X = 70, expect
70 advances (00 → 10, with the tens wrapped once through
reset-at-60). Run-for-X at feed point A: set X = 4096, expect
exactly 1 second-tick; X = 40960, expect 10 ticks. Run-for-N
minutes: set N = 1 at 4096 Hz at feed point A, expect 60 ticks
and the module stopped at the end, timed against a stopwatch
at 60.0 s ± counting error. A module that runs long is a
frequency error, not a timer error — the same measurement as
Build 1's Test 3, over a longer baseline.

**The step pulse itself.** The 4040 and the 390 both clock on
the falling edge. The single-step pulse is a clean 1 ms pulse
(DESIGN VALUE): the binding spec is the counter's minimum clock
pulse width, 16 ns at 4.5 V / 25 °C and 20 ns over temperature
(Nexperia 74HC4040; TI CD74HC390, SCHS185C Rev. C), so 1 ms
gives 1 ms / 20 ns = **50,000× margin** over the worst case.
The pulse is generated in firmware, so its width is exact and
repeatable — unlike a finger on a bare push-button. The risk is
never a short pulse; it is a *bounced or doubled* pulse, and
the test below is the check for it.

**Moving the clock between the feed points.** Two honest options,
and the book shows the jumper first:

- **(a) Physical jumper (bench-simple).** One wire, moved by
  hand between two header pins: one header pin wired to feed
  point A (4040 CP, pin 10, via the HC14 gate), one wired to
  feed point B (390 CP0, pin 1). Move the wire, and the clock
  has moved. It cannot be mis-set by software. When the wire is
  moved, the counter input it leaves behind is floating — tie
  it, or expect the counter to count noise (see Gotchas). This
  is the recommended arrangement.
- **(b) Two outputs (provisional).** Clock output 1 (D9) wired to
  feed point A, clock output 2 (D10) wired to feed point B, with
  the firmware driving only one at a time and parking the other
  under the contract at the top of this section. On a mode change mid-count, the firmware finishes the current burst, then switches (settled 2026-12-04). Output 2 drives the 390 CP0 through a spare HC14 gate (settled 2026-12-04). The gate inverts, and D10 parks LOW, so CP0 sits HIGH while parked. The contract for option (b) is settled; only its pins are still provisional. Build (a) first.

**Feed point B buffer — settled 2026-12-04 (was MOD-U3).** The second output drives the 390 CP0 through a spare HC14 gate. The gate inverts, and D10 parks LOW (settled 2026-12-04), so CP0 sits HIGH while parked. On a mode change mid-count, the firmware finishes the current burst, then switches (settled 2026-12-04).

**The 20-press test — at feed point B.** Module in stop mode,
clock on feed point B. Press STEP 20 times, slowly and
deliberately. The seconds counter must advance by exactly 20
(wrapping through tens as needed: 20 presses from 00 lands on
20; from 50 it lands on 10 with the tens advanced once — count
total advances, not the displayed number). More than 20 means
the step is bouncing or doubling. Fewer means a press is being
swallowed. Then repeat the test at feed point A to teach the
divider: 20 presses advance the seconds counter by **zero** —
the 4040 has counted 20 of its 4096 steps. That zero is the
expected result, and a reader who has done the test at both
feed points understands the divider better than any paragraph
could teach it.

**Two subtleties to expect, not to fix.** First, the 390's MR
pins are driven by the reset-at-60 OR gate: a single-step pulse
that arrives while MR is asserted (the counter sitting at 59
and the reset firing) is swallowed — the counter clears instead
of counting. That is correct behaviour: stepping through
59 → 00, the step that lands on 60 shows 00, not 60. Second,
the step size at feed point A is a 4-position selector — 1, 8, 256, or 4096 pulses per press — settled 2026-12-04 (was MOD-U9). At feed point B the selector does not apply: one pulse there is already one second.

**Step size — settled 2026-12-04 (was MOD-U9).** The selector offers 1, 8, 256, or 4096 pulses per press at feed point A. The values are powers of two, and each advances the counter by exactly one cycle of a divider stage: 1 is one clock pulse, 8 is one cycle of Q2 (÷8), 256 is one cycle of Q7 (÷256), and 4096 is one cycle of Q11 (÷4096) — one second-tick. The 20-press test at feed point A is run per setting, expecting 20·N/4096 ticks rounded down: 0 at the 1 and 8 settings, 1 at 256, 20 at 4096.

**Step-size selector — settled 2026-12-04 (was MOD-U10, MOD-U11).** There is no selector switch. The step size is chosen with a second push-button, the same type as STEP (normally-open momentary, through-hole, debounced edge with re-arm — the same contract). Each press advances the size 1 → 8 → 256 → 4096 → 1, and the display shows the current size at all times (line 2's second number, in stop mode). It powers up at 1, the finest step. It takes 1 Nano pin — one side to ground, 10 kΩ external pull-up, pressed LOW, the same wiring as STEP — and the pin number itself is still provisional, part of the pin assignment above. The setting applies to the next STEP press.

**Frequency checks without a scope — the ladder.** The seconds
counter is a frequency meter with 1 Hz resolution at Q11. At
feed point A, f ≤ ~40 kHz is checkable this way (f/4096 stays
countable at ≤10 Hz); above that, add a second divider stage —
but that is a second build, not a test, and the book says so.
An LED driven directly from the module output (through 1 kΩ)
blinks visibly to ~10–20 Hz; above that it looks steadily lit,
and a steadily lit LED is not a DC level — meter it: the DC
average is duty × 5 V for a 0–5 V square wave, so ~2.5 V at
50% duty, ~0.5 V at 10%, ~4.5 V at 90% (DERIVED). That proves
the output is toggling and gives duty to ~±10%; it does not
give frequency. A multimeter frequency mode, if fitted, is a
bonus, not the primary check. What cannot be checked without a
scope, say so plainly: exact rise time, duty to better than
~±10%, jitter, runt pulses, and the phase relationship between
two clock outputs to better than what the eye can see at 1 Hz.

**Run-for-X exactness — a stated limit, not a promise.** On the
Nano, stopping after exactly X pulses is done by counting
compare-match interrupts and disabling the timer output in the
interrupt. Interrupt entry alone is 437.5 ns (4 cycles to
enter + 3-cycle jump + 4-cycle return, at 16 MHz —
DS40002061B §11.7.1; DERIVED ceiling for toggling from an
interrupt is 16 MHz / 11 cycles ≈ 1.45 MHz). At 8 MHz output
(125 ns period), entry latency alone is ≈ 3.5 periods, so
**≥ 3–4 extra pulses are unavoidable** at that rate; exact stop
by interrupt counting is impossible at MHz rates. At 1 kHz
(1 ms period),
437.5 ns is 0.04% of a period — exact stop in practice. The
honest line is: exact run-for-X up to low-kHz rates; above
that, expect overshoot of roughly f_out × ~0.5 µs. There is no
hardware pulse-count stop on the ATmega328P — no equivalent of
a pulse-counter peripheral — so do not present one. The
hardware-generated clock itself (Timer1 CTC/Fast PWM) has zero
software jitter: the compare match toggles the pin in hardware,
and interrupts only count and supervise.

---

### Build 4 — Dual-phase mode

**Goal:** two clock outputs at the same frequency, phase-shifted,
from one timer — a supported mode, not the default state.
Normal operation is one clock most of the time; dual-phase is a
mode you switch into when the experiment needs two clocks with
a known relationship between them.

**The mechanism — a DERIVED design, not a datasheet example.**
Timer1 Fast PWM mode 15, OCR1A = TOP, COM1A = COM1B = toggle:
OC1A (pin 9) and OC1B (pin 10) are both 50% square waves at the
same frequency

```text
f = fclk / (N · (1 + TOP)),   N ∈ {1, 8, 64, 256, 1024}, fclk = 16 MHz
phase = 360° × OCR1B / (TOP + 1)
```

with the phase set in whole timer counts. DERIVED phase step =
360°/(TOP + 1): at 1 Hz (TOP = 15624) → **0.023° per step**;
at 1 MHz (TOP = 15) → **22.5° per step**. The phase quantises
coarsely at high frequencies — that is arithmetic, not a fault,
and the book says so. Limits, all from the design: **50% duty
only** (toggle mode); both outputs are on Timer1 (pins 9 and
10); OCR1A as TOP is double-buffered in mode 15, so changing
frequency on the fly does not produce the missed-compare glitch
that CTC mode has (in CTC mode, writing a TOP below the current
counter value misses the compare and the counter runs to
0xFFFF first — one wildly long half-period). Duty control and
dual-phase cannot be combined on this timer: Fast PWM mode 15
with toggle gives phase; duty needs compare (not toggle) mode,
and the two outputs then share one TOP with independent duty
registers — a different configuration, not this one. If a
reader asks for phase-shifted clocks at different duties, the
answer is that this timer cannot do both at once.

**Dual-phase and feed-point selection interact — and the
interaction is unspecified.** Dual-phase needs *both* outputs
live at once, which contradicts the single-feed parking
contract (one output drives at a time). So in dual-phase mode,
which output goes to which feed point? The natural mapping —
output 1 to feed point A, output 2 to feed point B — would put
the 4040 and the 390 on two clocks of the same frequency but
different phase, which is not the same experiment as
single-stepping seconds, and the reset-at-60 logic would see
two unrelated clocks. Or both outputs could feed two points of
the *same* counter chain, which the bench was never wired for.
The research does not decide this, and the book must not
decide it by implication.

> **UNVERIFIED — MOD-U2 (dual-phase × feed-point interaction).**
> Which feed point each phase-shifted output drives, what the
> display shows for the shift, and what happens to the
> single-feed parking contract while dual-phase is active are all
> unspecified (bench track U22; clock-generation track §7.2 is a
> DERIVED timer design only — it says nothing about feed points).
> Resolution: the firmware specification and the drafting track
> jointly define the mapping and the display readout, and the
> bench test proves it at 1 Hz (below). Do not print a mapping
> until then.

**Two outputs at different frequencies simultaneously is NOT
solved.** Do not present it as solved. The ATmega328P datasheet
(§§20–22) describes no timer-sync feature: Timer1 and Timer2
cannot be phase-locked in hardware, and two independent timers
started by software have a start skew of at least one CPU cycle
and no defined phase relationship. The mode-15 toggle design
above is the AVR answer for same-frequency phase shift, and
there is no equivalent in this research for two different
frequencies with a defined relationship. A reader who wants two
independent clocks gets two free-running outputs and no phase
promise — and the book says that, rather than implying
otherwise.

**Prove it — at 1 Hz, with your eyes.** Set 1 Hz, 90° shift
(OCR1B = (TOP + 1) / 4). Drive an LED from each output through
1 kΩ and watch them blink out of step: one rises a quarter of
a second after the other. At higher frequencies the eye cannot
resolve the shift, and the book must not pretend otherwise —
phase above a few Hz is a number on the display, verified by
the arithmetic, not by watching. The 10-minute comparison
(MOD-U8) applies here too: the phase relationship is only as
stable as the shared timer, which is one resonator, so the two
outputs drift together and their *relative* phase holds even as
their absolute frequency wanders by ±0.5%.

**Resonator and the 10-minute comparison — settled 2026-12-05 (was MOD-U8).** The named Nano's clock source is a ceramic resonator, not a crystal: Arduino's Nano Rev 3.2 schematic (30 Dec 2014) shows Y1, 16 MHz, as a three-terminal device with its centre terminal grounded, wired to XTAL1/XTAL2 with no load capacitors. The part is the Murata CSTCE16M0V53 family (Nano 3.1 BOM); its datasheet tolerance is ±0.50%, so the module's clock wanders ±3 s in 10 minutes — and stacking the temperature shift and aging takes the worst case to ±0.75%, or ±4.5 s, for the C variant and ±1.0%, or ±6 s, for the Z variant. The Nano BOM lists the part without a C/Z suffix and the schematic prints no part number for Y1, so the variant on a given board is a read-the-markings check and the book's worst case is 6 s. (Correction, 2026-12-06: the 2026-12-05 version of this paragraph stated ±4.5 s as the worst case; that is the C-variant stack only. The Z variant stacks to ±1.0%, 6 s, and the earlier 6 s figures in §§5.3, 6 and 7 were the correct across-variant worst case.) A trimmed film 555 carries a 0.38–0.63% error over the same run (2.3–3.8 s) — the same size as the Nano's own error — so the module cannot serve as the reference that judges a trimmed 555 against a crystal. It can show its own drift against a crystal (about 3 s in 10 minutes, visible as 3 counts). The 10-minute run for the module therefore stays a frequency check of the module itself, not a verdict on the 555.

---

## Gotchas

1. **One pulse is not one second (feed point A).** 4096 pulses
   per second-tick through the 4040. Step seconds at feed point
   B, or step 4096 pulses at feed point A — and say which, every
   time.
2. **The toggle is not in the clock wire.** A switch in series
   with the clock makes runt pulses. The switch is an input to
   the Nano; the Nano stops the clock cleanly.
3. **STEP is not RESET.** Two buttons, two jobs. Pressing RESET
   when you meant STEP clears the counter to 00 and you conclude
   the step "didn't work". Label both buttons — a strip of tape
   and a pen is enough, and it is not optional.
4. **A floating clock input counts on its own.** Every floating
   input rule from the sequential-logic chapter applies with
   interest here: the 4040 CP when the clock wire is unplugged,
   the 390 CP0 when the jumper is moved between feed points, the
   HC14 gate input if the clock path is changed. A counter that
   counts with no clock connected is counting noise on a floating
   input. Tie the input; do not replace the chip.
5. **The encoder's clicks are not the firmware's counts.**
   Detents ≠ pulses; one click is 4 edges on the PEC11R-4215F.
   Firmware that counts every edge without dividing moves the
   frequency 2× or 4× per click. Name the part and its divider.
6. **The LCD shows nothing — check contrast before wiring.**
   Turn the pot end to end and look for the top-row boxes. Then
   run the I²C scanner. Then suspect the wiring.
7. **The I²C address is 0x27 — except when it is 0x3F.**
   PCF8574 versus PCF8574A. Run the scanner; use the address it
   finds.
8. **The USB cable is part of the circuit.** A charge-only cable
   powers the board but cannot program it. A long or thin cable
   sags the 5 V rail. "The board won't program" is a cable fault
   before it is a board fault.
9. **Two power sources at once.** USB *or* bench supply, never
   both. Two 5 V sources in parallel back-feed each other; the
   symptom is a warm regulator, a sagging rail, or a dead USB
   port — all blamed on the wrong part.
10. **There is no trimmer to turn.** The 555's frequency was set
    by resistors and a capacitor and trimmed by hand; the module's
    frequency is set by software and a resonator. The calibration
    procedure is Build 1's count-and-compare, not a trimmer.
11. **Timer0 belongs to `millis()`.** Do not repurpose it, and do
    not use `analogWrite()` as the clock: it is fixed at ~490/980
    Hz and sets duty only, never frequency. The clock comes from
    Timer1 (CTC for a single 50% output, Fast PWM mode 15 for
    dual-phase). Changing Timer1's CTC TOP on the fly can produce
    one wildly long half-period — write the new TOP from the
    compare-match interrupt, or accept the glitch and document it.
12. **The resonator is not a crystal.** ±0.5% is invisible when
    you are blinking counters and decisive when you are timing
    ten minutes. Do not quote crystal accuracy for a Nano clock.
13. **The backlight is the power budget.** 80–150 mA versus ≤15 mA
    for parts sold under the same "1602" name. Read the figure off
    your module's specification; do not budget 15 mA and buy a
    150 mA module.
14. **The encoder's push is deliberately stiff and deliberately
    unused.** ~6 N, 20,000 actuations, on the knob you are
    turning. STEP is the B3F: 0.98 N, 1,000,000 operations.

---

## Summary

You removed the 555, fitted a Nano, and the module now drives
the sequential-logic bench. Build 1 proved the clock: 4096 Hz
in, 1 Hz out, 60 ticks in 60 seconds, with the LCD showing
RUN/STOP and the set frequency — and the seconds counter, not
the display, as the instrument that says whether the output is
right. Build 2 proved the inputs: the encoder steps 1-2-5 with
one click one step, STEP gives exactly the selected number of pulses per press with
no auto-repeat, and the toggle is a level that reads STOP when
pulled up. Build 3 proved the feed points: one pulse is one
second at feed point B and 4096 pulses at feed point A, the
20-press test passes at both, and run-for-X names its feed point
every time. Build 4 added dual-phase as a supported mode — same
frequency, 50% duty only, phase in whole timer counts — with
one clock remaining the normal state. The whole bench draws
about 30 mA from USB (DERIVED ESTIMATE with an explicit
allowance), the clock wire is short, the clock goes in last,
and every input that is not driven is tied. What is still open
is the firmware contract (MOD-U2), the
provisional pin assignment (MOD-U5), the board-level current figure (MOD-U4), and the mounting questions
(MOD-U7) — each with its resolution path stated above.

## Extensions

At most four, and each is something to try on this chapter's
bench — none of them promises anything further.

1. **Check higher frequencies by division.** Set the module above
   40 kHz at feed point A, where the seconds counter stops being
   the instrument, and add a second 4040 as a ÷4096 stage so the
   divided output is countable again. That is a second build, not
   a test — and it is the honest way to verify a frequency you
   cannot count directly.
2. **Explore duty cycle with the meter.** At 1 kHz, sweep the duty
   from 10% to 90% (Fast PWM mode 15 with compare, not toggle)
   and confirm the seconds count does not change: the 4040 counts
   falling edges, so duty does not move the count. Then meter the
   output's DC average — duty × 5 V — and confirm 0.5 V, 2.5 V
   and 4.5 V at 10%, 50% and 90%. If changing duty changes the
   count, the fault is in the edge (a runt or a double edge), not
   the duty.
3. **Measure the module's own accuracy.** Run the module at
   4096 Hz into the 4040 for 10 minutes and count the ticks:
   600 expected. A 1% frequency error shows as 6 ticks' error.
   Compare that against the resonator's ±0.5% (3 s per 10 min)
   and against the 555's drift. This run measures the module; it does not judge the 555 (settled 2026-12-05, was MOD-U8).
4. **Try the anticipation experiment for run-for-X.** At 1 MHz,
   aim the stop interrupt a few pulses early (stop at X−4 instead
   of X) and see whether the overshoot becomes stable enough to
   cancel. It works only if the stop latency is stable, which it
   is not when the Timer0/`millis()` interrupt can interpose —
   so treat the result as an experiment, not a guarantee, and
   keep exact run-for-X as a low-kHz promise.

## References

- Microchip, ATmega48A/PA/88A/PA/168A/PA/328/P megaAVR, DS40002061B (also issued as Atmel-42735B, November 2016) — ATmega328P: pin voltages, VOH/VOL at 20 mA, absolute maxima, Timer1 CTC and Fast PWM modes, interrupt behaviour.
- Arduino, Arduino Nano product page (A000005), Arduino Uno Rev3 product page (A000066), Arduino Uno R4 Minima product page (ABX00080) — read 19 November 2026 — board pin counts, 20 mA recommended per-pin current, resonator part numbers, 3.3 V and 5 V rail limits, polyfuse rating.
- Espressif, ESP32 Series Datasheet, v5.3 — ESP32 VOH minimum 2.64 V, input absolute maximum 3.6 V, resonator-vs-crystal timebase comparison.
- TI, SN74HC04, SCLS078E Rev. E (October 2010) — 74HC VIH/VIL at 5 V.
- Nexperia, 74HC04, Rev. 8 (10 August 2021) — 74HC input thresholds, corroboration.
- TI, SN74HCT04, SCLS042D Rev. D (July 2003) — HCT TTL-compatible thresholds, the level-translation alternative.
- Murata, CSTCE16M0V53-R0 ceramic resonator (updated 2 March 2025) — Uno resonator ±0.50% tolerance.
- Murata, CSTCE16M0V53C-R0 ceramic resonator (updated 2 March 2025) — resonator tolerance and frequency/temperature behaviour, read via the clock-generation track.
- Murata, CSTCE16M0V53Z-R0 ceramic resonator (updated 28 May 2024) — Z-variant tolerance and frequency/temperature behaviour; the Nano BOM lists the part without a C/Z suffix, so the worst-case stack in this chapter is the Z variant's.
- Microchip, ATmega48A/PA/88A/PA/168A/PA/328/P, DS40002061B Rev. B (August 2020) — Table 30-5, §30.2.4 (no 16 MHz current row; 8 MHz/5 V 5.2 typ / 9.0 max mA) and Fig. 31-333, §31.8.1 (16 MHz typical current, graph-read).
- Hitachi, HD44780U — HD44780 instruction set, timing, execution times; no revision date on the copy read.
- Newhaven, NHD-0216K1Z, Rev. 6 (8 August 2016) — 16×2 LCD module supply current and backlight current (red and green variants).
- Winstar, WH1602D specification (22 August 2006) — generic 1602 module dimensions and pinout, corroboration.
- TI, PCF8574, SCPS068J Rev. J (March 2015) — PCF8574 I²C expander: address range 0x20–0x27, P7 backlight bit.
- TI, PCF8574A, SCPS069D Rev. D (October 2005) — PCF8574A address range 0x38–0x3F.
- NXP, PCA8574, Rev. 02 (14 May 2007) — PCA8574 address range 0x20–0x27, corroboration.
- Bourns, PEC11R series, REV. 04/26 — encoder: ordering table, detent and pulse options, contact rating, bounce, filter circuit, dimensions.
- Bourns, PEC11R series, REV. 09/19 — Quadrature Output Table figure and Electrical Characteristics table, read visually from the PDF; no encoder-contact resistance row (the 100 mΩ figure is the push-switch's).
- Bourns, PEC11 series, REV. 02/13 — predecessor part, used only to show what changed and to catch the trap of citing the old sheet.
- Alps Alpine, EC11E catalogue pages (crawled 19 November 2026) — EC11E detents-per-pulse options and bounce, the encoder alternative.
- Omron, B3F series, Cat. No. A070-E1-08 — STEP button: bounce 5 ms maximum, operating force, durability.
- Omron, Precautions for Correct Use of Safety Switches — "minimum applicable load" defined as the N-level reference value (λ60, JIS C5003); gold-plated contacts recommended for minute loads.
- C&K, E series catalogue extract (no revision) — RUN/STOP toggle: contact rating, electrical life, contact resistance; no bounce time specified.
- C&K, T series catalogue extract (no revision) — subminiature toggle sibling: contact rating, electrical life; no bounce time specified.
- C&K, SS series catalogue extract (dated 3 January 2023) — RUN/STOP slide: contact rating, contact resistance, operating life, travel; no bounce time specified.
- NKK, SS series datasheet (copy dated 23 February 2018) — RUN/STOP slide alternative: electrical capacity, contact resistance, life, contact timing; no bounce time specified.
- Jack Ganssle, "A Guide to Debouncing", Rev. 4 (March 2014) — debounce theory and the 1 ms sampling rule.
- Nexperia, 74HC4040, Rev. 8 (16 February 2024) — 4040 pin list, Q11 = ÷4096.
- Nexperia, 74HC4040-Q100, Rev. 2 (8 June 2020) — 4040 clock pulse width, 16 ns at 25 °C, 20 ns over temperature.
- TI, SN74HC4040, SCLS160D Rev. D — 4040 pin list and timing, corroboration.
- TI, CD74HC390, SCHS185C Rev. C (October 2003) — 390 clock pulse width and fMAX, 30 MHz minimum at 4.5 V.
- ST, M74HC390, Rev. 2 (July 2006) — 390 pin list and timing, corroboration.
- TI, SCEA094 (October 2020) — ESD and board-handling guidance for the builds.
