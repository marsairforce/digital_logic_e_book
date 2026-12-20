# Chapter 14 — Microcontrollers

Status: draft

## Purpose

Chapter 12 already put a microcontroller on your bench: an Arduino
Nano generating clock pulses for the counter circuits, with an LCD,
an encoder and a pocketful of firmware. It worked, but it asked you
to take the chip itself on faith. This chapter pays that debt. It is
the general chapter the clock module presupposes: what a
microcontroller actually is, what is inside the ATmega328P you have
been programming, what its pins can and cannot do, and how its
timers, interrupts and serial buses work at the level where you wire
things to them and measure what happens.

The through-line of this book is that nothing is magic, only
unexamined. A microcontroller looks like magic — a whole computer
that costs less than a good multimeter — until you open it
up and find the same furniture as every earlier chapter: transistors
switching (Chapter 1), gates (Chapter 2), drivers with current
limits (Chapter 3), counters and clocks (Chapters 10 and 11),
open-drain buses (Chapter 3, Recipe 7). The microcontroller is not a
new subject. It is the old subjects, integrated.

After this chapter you can read a microcontroller datasheet's front
pages without flinching, drive loads from pins without cooking
anything, use timers and PWM deliberately instead of by library
accident, wire I²C and SPI buses methodically, and know
which questions the next chapters — CPU architecture, programmable
logic, converters, impedance, PCB design, buses — will answer.

## Prerequisites

- Chapter 1: transistor switching, ratings with conditions
- Chapter 3: low-side drivers, open-collector/open-drain, pull-ups
- Chapter 7: the BSS138 level shifter, 5 V and 3.3 V logic levels
- Chapter 10: counters; Chapter 11: clocks and crystal accuracy
- Chapter 12 helps (you have met the Nano) but is not required

## You will need

- The classic Arduino Nano from Chapter 12 (ATmega328P, 5 V, 16 MHz),
  or an Uno R3 — same chip, same firmware
- LEDs and 220 Ω resistors, a push-button (interrupt extension),
  a 10 kΩ potentiometer
- The 16×2 LCD with PCF8574 I²C backpack from Chapter 12, if you
  built it; any I²C device will do for the bus build
- A multimeter; an oscilloscope (Appendix F) makes PWM and bus
  timing visible but is not required

## What a microcontroller is

A **microcontroller** is a computer reduced to one chip and aimed at
a job: a CPU, program memory, data memory, and **peripherals** —
timers, serial ports, analog converters, and pins you can flip —
all on one piece of silicon, with the pins brought out to the
package edge. A micro*processor* (the CPU in a PC) expects memory
and peripherals to be other chips on a motherboard. A
micro*controller* is the motherboard, miniaturised and frozen.

![Inside a microcontroller: block diagram of the ATmega328P](../images/ch14-mcu-block-diagram.svg)

Our reference part, the Microchip **ATmega328P** (datasheet
DS40002061B), shows the recipe at its most legible:

- **CPU:** an 8-bit AVR core, a RISC design (the next chapter opens
  that word up) with throughput *approaching* 1 MIPS per MHz — the
  datasheet's careful wording, because not every instruction takes
  one cycle. At the Nano's 16 MHz that is roughly sixteen million
  simple operations a second, which is to say: for blinking,
  counting, debouncing and talking to sensors, effectively infinite,
  and for audio or video, nowhere near enough. Knowing which side
  of that line your project sits on is most of microcontroller
  selection.
- **Flash, 32 KiB:** non-volatile program memory, electrically
  erasable, rated 10,000 write/erase cycles. Your sketch lives
  here. It survives power-off, which is the whole point.
- **SRAM, 2 KiB:** working memory for variables and the stack.
  Two kilobytes is nothing by PC standards and plenty for a clock
  module — but it is a hard wall, and programs that ignore it fail
  in confusing ways (see Gotchas).
- **EEPROM, 1 KiB:** non-volatile data memory, rated 100,000
  cycles, for settings that must persist — calibration values,
  a step size, a high score. Slower to write than SRAM and
  wear-limited, so it is for occasional saves, not logging loops.

The arrangement is called **Harvard architecture**: program memory
and data memory are separate, on separate buses, so the CPU can
fetch an instruction and a data byte in the same cycle, and —
importantly for later chapters — a program cannot accidentally
execute its own variables. Desktop CPUs present a von Neumann
programmer's model, one memory for both (internally they split
caches, a modified-Harvard trick). Neither is "better"; they are
answers to different constraints, and the CPU architecture chapter
takes the argument properly.

Two numbers from the datasheet deserve respect before any wiring.
The chip runs from 1.8 V to 5.5 V, but speed is rationed by
voltage: 0–4 MHz at the bottom of the range, 0–10 MHz from
2.7 V, and the full 0–20 MHz only from 4.5 V up. A 16 MHz Nano
clocked from 3.3 V is out of specification — it will probably run
on your bench, which is exactly the trap Chapter 12 warned about
with logic thresholds. Guaranteed numbers, not typical ones.

And the clock itself: the Nano's 16 MHz comes from a ceramic
**resonator**, not a crystal. The historically specified part
(Murata CSTCE16M0V53) is ±0.5% initial tolerance — about seven
minutes a day from that term alone, before temperature and
ageing stack on top, as Chapter 12 worked out. Fine for UART
baud rates and blinking; useless as a time reference. When a
project needs real time, you add a crystal or an RTC and let the
microcontroller be the servant, not the clock.

## GPIO: pins with a past

Every pin on the chip is a small circuit, and you already know its
shape from Chapter 2's CMOS NAND: a PMOS transistor to the positive
rail, an NMOS to ground, gates driven by control logic.

![One GPIO pin from the inside: PMOS/NMOS totem pole with switchable pull-up](../images/ch14-mcu-gpio-pin.svg)

That one drawing explains almost everything about using pins:

- **Output HIGH** turns the PMOS on: the pin is pulled to +5 V and
  *sources* current to your load. **Output LOW** turns the NMOS on:
  the pin is pulled to ground and *sinks* current. **Input** turns
  both off and the pin floats, listening — which is why inputs need
  a pull-up or pull-down to define their state, and why the chip
  provides a switchable internal pull-up of 20–50 kΩ (a wide range:
  a convenience, not a precision resistor) on every digital pin.
- **Current limits are the law.** The datasheet specifies output
  voltage at 20 mA per pin at 5 V; that is your design budget.
  40 mA per pin and 200 mA through the supply pins are *absolute
  maximum* stress ratings — the numbers beyond which damage is
  permitted, not targets. There are also port-group sum limits
  (150 mA sourcing, 100 mA sinking per group; DS40002061B), so
  twenty pins at 20 mA is not a plan even if each pin is legal.
- **This is why Chapter 3 exists.** An LED at about 14 mA (220 Ω in series with a red LED) is a
  fair load for a pin; 150 Ω puts the same LED at roughly
  20 mA, right at the budget edge. A relay coil, a motor, a strip of LEDs, anything
  inductive or hungry, gets a transistor driver — Recipe 1 and
  Recipe 3 — with the pin supplying only base or gate current.
  The pin is a signal, not a power supply.
- **Protection diodes** (not shown in the figure) tie every pin to
  both rails. They are why a pin must stay within −0.5 V to
  VCC + 0.5 V, why feeding 5 V into an unpowered chip can
  phantom-power it through a pin, and why a pin must never be driven
  beyond the rails. (The BSS138 trick of Chapter 7 uses the
  MOSFET's body diode, a different structure — Chapter 1's
  fuller symbol.)

Two pin footnotes specific to the Nano: A6 and A7 are analog-input
only — no digital input or output, no internal pull-up, no
pin-change interrupt — because they are
extra ADC channels on the 32-pin package, not full GPIO. And the
3.3 V pin comes from the USB interface chip (FT232RL on the
genuine board), good for 50 mA maximum: a small auxiliary rail,
not a sensor supply, while the logic remains 5 V throughout.

## Timers, counters and PWM

Chapter 11 built clocks from 555s and crystals; the ATmega328P
contains the same idea in silicon, three times over: two 8-bit
timer/counters (Timer0, Timer2) and one 16-bit (Timer1, the clock
module's engine), each able to count clock pulses through a
prescaler, compare against a value, and toggle or pulse pins in
hardware. Six PWM channels come out of the three timers — Arduino
pins D3, D5, D6, D9, D10, D11.

**PWM** (pulse-width modulation) is the timer's most-used trick:
switch the pin fully on and fully off, fast, and vary the fraction
of each period spent on — the **duty cycle**. The average voltage
is duty × supply, and loads with inertia — LEDs and eyes, motors,
heaters — respond to the average.

![PWM waveforms at 25, 50 and 75 percent duty cycle](../images/ch14-mcu-pwm.svg)

Worked numbers: the Arduino core sets all three timers to a
prescaler of 64. Timer0 (pins D5/D6) runs fast PWM at
16 MHz ÷ 64 ÷ 256 ≈ 977 Hz; Timer1 and Timer2 (D9/D10, D3/D11)
run phase-correct PWM at 16 MHz ÷ 64 ÷ 510 ≈ 490 Hz — fast enough that an LED looks steady, slow enough
that a motor may sing faintly. `analogWrite(pin, 64)` asks for
64/255 ≈ 25% duty, average 1.25 V from a 5 V rail. Note what PWM
is not: it is not an analog output. The pin is always at a rail;
only the average is in between. Filtered with an RC network it
becomes a poor-man's DAC — ripple traded against response time —
and the converters chapter will do the job properly.

The deeper point is the division of labour. A timer generating a
waveform in hardware does so with no software attention and no
jitter from whatever else the program is doing. Chapter 12's clock
is exact because Timer1 toggles the pin itself. Whenever timing
matters, ask what the hardware can do before asking the loop to
hurry.

## Interrupts: the doorbell

Polling — checking a button every trip around `loop()` — works
until the loop has something slow to do, and then presses get
missed. An **interrupt** is the hardware doorbell: a pin change, a
timer compare, a received serial byte, and the CPU pauses what it
was doing, runs a short **interrupt service routine** (ISR), and
resumes. The ATmega328P has external interrupts on D2/D3,
pin-change interrupts on every digital pin (not A6/A7), and one for every
peripheral event worth noticing.

The discipline is simple and strict: ISRs must be short. Set a
flag, capture a timestamp, increment a counter — then get out and
let the main loop do the work. Variables shared between an ISR and
the main code must be declared `volatile`, or the compiler,
reasonably assuming nothing else changes them, may cache them in a
register and your program will wait forever for a flag that, as
far as the compiled code is concerned, never changes. That bug —
works in the small test, hangs in the real program — is a rite of
passage; now you have been warned in advance, which is cheaper.
Multi-byte variables shared with an ISR can also be torn mid-read;
copy them with interrupts briefly disabled. And note Timer0 also
drives `millis()` and `delay()`: change its prescaler for PWM and
you have changed time itself, as Chapter 12 warned.

## Analog in, and the DAC that isn't there

The ATmega328P has a 10-bit successive-approximation **ADC**:
eight channels on the Nano's package, converting a voltage between
ground and the reference (usually the 5 V rail) into a number
0–1023. Full-resolution conversions need an ADC clock of
50–200 kHz; Arduino's prescaler gives 125 kHz, about 104 µs per
conversion, roughly 9,600 samples a second. A potentiometer across
the rails read on A0 is the classic first experiment, and the
resolution arithmetic is worth doing once: 5 V ÷ 1024 ≈ 4.9 mV per
count, so the last bit or two of noise is about ten millivolts of
reality. The converters chapter takes sampling, references and
architectures properly; here it is enough to know the ADC exists,
what its numbers mean, and that there is no true DAC on this chip
— PWM plus a filter, or an external DAC chip, are the options.

## Serial buses: I²C, SPI, UART

Three buses cover nearly everything you will wire to a
microcontroller, and they have distinct personalities.

![I2C and SPI timing diagrams](../images/ch14-mcu-i2c-spi-timing.svg)

**I²C** (the ATmega calls it TWI, two-wire interface, for licensing
reasons) is the shared bus: two wires, SDA and SCL, open-drain
drivers with pull-up resistors — Chapter 3 Recipe 7 wearing a
protocol. Nearly every device you will meet has a 7-bit address; the controller sends
START, address, and each byte is acknowledged by the receiver
pulling SDA low for a ninth clock. Standard-mode runs at
100 kHz, Fast-mode at 400 kHz, the fastest standard mode the
ATmega's TWI is specified for.
Pull-up sizing is arithmetic, not folklore: the resistor must sink
no more than 3 mA when a device pulls low (at 5 V, at least about
1.5 kΩ) and must charge the bus capacitance fast enough for the
rise-time limit (with 100 pF of bus, at most about 11.8 kΩ at
100 kHz, 3.5 kΩ at 400 kHz — NXP UM10204). Hence the familiar
4.7 kΩ: comfortable at 100 kHz, but already out of specification
at 400 kHz with 100 pF of bus — Fast-mode wants about 3.3 kΩ or
stronger here. The chip's internal 20–50 kΩ pull-ups are too weak
to be the only ones; many modules carry their own, and module
pull-ups in parallel add up: two 4.7 kΩ pairs sink about 2 mA
(legal), three or more can break the 3 mA limit. Chapter
12's LCD backpack is an I²C device; Chapter 7's BSS138 shifter is
how you marry a 3.3 V sensor to this 5 V bus. The buses capstone
chapter will tell the whole family history.

**SPI** is the fast, simple, wire-hungry one: clock (SCK), data
each way (MOSI, MISO), and a chip-select per device, all
push-pull. No addresses, no acknowledgements, full duplex — a byte
out and a byte in on the same eight clocks. The ATmega as
controller reaches half its clock rate, 8 MHz at 16 MHz; as a
peripheral it is guaranteed only to a quarter of it, 4 MHz. Displays, SD cards and fast ADCs speak
SPI. The cost is pins: every additional device wants its own
chip-select line.

**UART** is the oldest: two wires, TX and RX, no clock at all —
both ends agree a baud rate in advance and sample mid-bit. That
agreement is where the resonator bites. At 16 MHz, 115200 baud
cannot be divided exactly; the best setting runs about 2.1% fast,
which usually works and leaves little margin — stack the
resonator's ±0.5% on top and one end can be about 2.6% off before
the other end's error counts — while 250000 baud divides exactly. It is also the Nano's lifeline: the FT232RL USB
bridge speaks UART to pins D0/D1, which is why those pins are
best left alone while you are printing debug output, and why the
serial monitor is the first debugging tool you reach for. Remember
UART is not RS-232: the signals here are 0–5 V logic, not the
±12 V of the old serial port. The buses chapter will introduce
them properly.

## Programming: bootloader and ISP

The chip has no USB and no factory Arduino bootloader. Two doors
exist. **ISP** (in-system programming) uses MOSI/MISO/SCK with
RESET held low to write flash, EEPROM, fuses and lock bits
directly — this is how a bootloader first gets in, and how you
recover a chip whose bootloader is damaged. The **bootloader**
itself is a small program in a protected boot section (the Nano
reserves 2 KiB for it, leaving 30,720 bytes for sketches on the Nano; the Uno reserves
only 512 bytes, 32,256 usable — and the IDE's bootloader choice,
Optiboot versus old bootloader, must match your board) that
listens on the UART after reset, receives your compiled sketch
from the Arduino IDE, writes it to flash, and jumps to it. The
auto-reset circuit — DTR through a capacitor to RESET — is why
uploading needs no button press.

Fuses deserve a warning label: they configure clock source,
brown-out level and boot section size, and the wrong clock fuse
can make a chip unresponsive to ISP until you inject an external
clock at XTAL1; reset-disable fuses are the deeper hole that
needs high-voltage programming. Read fuses before writing them, change one thing at a
time, and treat any fuse calculator's output as a claim to verify,
not an instruction to obey.

## Power and sleep

A Nano on USB draws tens of milliamps doing nothing interesting —
the regulator, USB chip and power LED see to that — while the bare
chip can sleep at sub-microamp levels. The ATmega328P has six
sleep modes, from Idle (CPU stopped, peripherals running) to
Power-down (nearly everything stopped; datasheet typical 0.1 µA
at 1.8 V, 1 MHz conditions with watchdog and brown-out detector
disabled — leave BOD on, as Arduino fuses do, and it is
microamps, not nanoamps; a chip figure, not a board figure).
Brown-out detection, programmable to typical thresholds of
1.8/2.7/4.3 V, holds the chip in reset rather than letting it
execute nonsense on a collapsing supply. The honest summary:
sleep is a bare-chip, battery-project discipline; on a Nano the
board around the chip dominates, and measuring your actual current
beats quoting the datasheet's best case.

## Other families, recognised

> **Recognition box — the wider world.** **RP2040** (Raspberry Pi):
> dual Arm Cortex-M0+ cores to 133 MHz, 264 KB SRAM, no internal
> flash. **ESP32** (Espressif): Xtensa cores to 240 MHz with Wi-Fi
> and Bluetooth on chip, 3.3 V logic — Chapter 12 weighed it and
> chose 5 V native for this book's bench. **STM32** (ST): a vast
> Arm Cortex-M family, the industrial default. **PIC** (Microchip):
> 8-bit heritage from the 1970s, still everywhere. **8051** (Intel,
> 1980): the architecture that refuses to die, living on in licensed
> cores inside other chips. All of them are the same idea as this
> chapter with different trade-offs; the GPIO, timer, interrupt and
> bus concepts transfer intact.

## Bench builds

### Build 1 — Blink, done properly

The delay-based blink every tutorial starts with blocks the CPU
for a second at a time. Do it with the millisecond timer instead,
and the loop stays free:

```cpp
const int LED = 13;
unsigned long last = 0;
bool on = false;
void setup() { pinMode(LED, OUTPUT); }
void loop() {
  if (millis() - last >= 500) {
    last = millis();
    on = !on;
    digitalWrite(LED, on);
  }
  // the rest of your program lives here, unblocked
}
```

Pin 13 is the on-board LED (or wire your external LED and 220 Ω
there). The toggle period is 1 s. Time ten minutes of blinks
against a stopwatch: you are measuring the resonator, and ±0.5%
is 0.3 s a minute, 3 s in ten minutes, from initial tolerance
alone. That is Chapter 11's lesson with a part number attached.

### Build 2 — PWM dimmer

Potentiometer wiper to A0, ends to 5 V and GND; LED and 220 Ω
from D9 to GND.

```cpp
void setup() { pinMode(9, OUTPUT); }
void loop() {
  int pot = analogRead(A0);          // 0..1023
  analogWrite(9, map(pot, 0, 1023, 0, 255));
}
``` Then look at D9 with a scope if you have one: the waveform of
the PWM figure, live, at about 490 Hz. Notice the brightness is
not linear in the number — your eye is logarithmic, which is why
serious dimmers use a gamma table. One line of code, three
chapters of explanation.

### Build 3 — I²C, scanner first

Wire the Chapter 12 LCD backpack (SDA to A4, SCL to A5, 5 V, GND)
and run an I²C scanner sketch before anything else: it probes
every address and prints who answers. Only when the scanner finds
your device do you write display code — Chapter 12 has the
scanner firmware and the LCD wiring in full; reuse both, then
print the potentiometer reading from Build 2 on the display so
the bus carries something you can watch change. This order — prove the bus,
then use the bus — will save you more hours than any other habit
in this chapter. If the scanner finds nothing, the suspects in
order are: wiring swapped, no pull-ups, wrong voltage, dead
module. It is almost never the library.

### Build 4 — Serial echo

```cpp
void setup() { Serial.begin(115200); }
void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    Serial.print("got: ");
    Serial.println(c);
  }
}
```

Type in the serial monitor; characters come back. Then try
250000 baud — change both `Serial.begin()` and the serial
monitor's baud setting, or you will get garbage and blame the
wrong thing — and reflect that it, not the famous 115200, is the
rate this clock divides exactly. You have now used the UART as a
debug channel, which is how most microcontroller debugging
actually happens.

## Gotchas

- **40 mA is a damage limit, not a budget.** Design to 20 mA per
  pin, watch the port sums, and use Chapter 3 drivers for loads.
- **Floating inputs float.** Enable the internal pull-up or fit an
  external one; an unconnected input is an antenna with opinions.
- **2 KiB of SRAM is a wall.** Long string literals belong in flash
  (the `F()` macro); arrays sized by optimism end in stack
  collisions and impossible bugs.
- **Delay blocks.** `delay()` stops the world; timers and
  `millis()` comparisons do not. Interrupts still fire during
  delay, which surprises people in both directions.
- **ISRs short, shared variables `volatile`.** See the interrupt
  section; this one bites everyone exactly once, if they are told.
- **I²C pull-ups are arithmetic.** Internal pull-ups alone are too
  weak; module pull-ups in parallel can be too strong. Compute,
  then measure rise time if you have a scope.
- **Fuses can brick.** Especially clock-source fuses. ISP recovery
  exists; high-voltage programming is the deeper hole. Read first.
- **The resonator is not a crystal.** ±0.5% is fine for baud and
  blink, fatal for timekeeping. Chapter 12's module knows this
  about itself; your projects should too.

## Summary

- A microcontroller is CPU, flash, SRAM, EEPROM and peripherals on
  one chip; the ATmega328P (32 KiB / 2 KiB / 1 KiB) is this book's
  reference part, Harvard architecture, 16 MHz from a ±0.5%
  resonator on the Nano.
- A GPIO pin is a CMOS totem pole with a switchable pull-up:
  20 mA design budget per pin, 40 mA absolute maximum, protection
  diodes to both rails. Loads beyond that get Chapter 3 drivers.
- Timers do timing in hardware; PWM trades duty cycle for average
  voltage and is not a DAC. Interrupts are doorbells: short ISRs,
  `volatile` shared state.
- I²C shares two open-drain wires with addresses and ACKs
  (100/400 kHz, pull-ups computed); SPI is four push-pull wires,
  full duplex, to 8 MHz here; UART is clockless agreement, and
  115200 baud on 16 MHz runs 2.1% fast while 250000 is exact.
- Bootloader for everyday uploads, ISP for recovery and fuses;
  sleep currents are chip figures, not board figures.
- Next in the queue: the CPU architecture chapter opens the core
  itself, then programmable logic asks what happens when the
  wiring is programmable too.

## Extensions

- Rebuild Chapter 12's clock output from registers directly,
  without Arduino functions, and compare the code size.
- Log ADC readings to EEPROM every minute, power-cycle, and read
  them back — then calculate how long the 100,000-cycle endurance
  allows at one cell (about 69 days), and how wear-levelling
  across the full 1 KiB changes the answer and the design.
- Put the chip to sleep between button presses and measure board
  current against chip current. The difference is the lesson.
- Bit-bang an I²C transaction with GPIO and a scope, then let the
  TWI hardware do it. Appreciate the peripheral.

## References

Datasheet values verified December 2026; indexed in
[datasheets/manifest.md](../datasheets/manifest.md).

1. Microchip, *ATmega48A/PA/88A/PA/168A/PA/328/P megaAVR Data
   Sheet*, DS40002061B (2020) — memory sizes, speed grades, GPIO
   limits and port sums, pull-ups, ADC, timers, USART/SPI/TWI,
   sleep modes, BOD, ISP and boot section.
2. Arduino, *Arduino Nano* (A000005) official documentation and
   Nano V3.3 schematic — board pinout, FT232RL USB bridge, 3.3 V
   pin limit, bootloader and usable flash, VIN guidance.
3. Murata, *CSTCE16M0V53* ceramic resonator specifications —
   ±0.5% initial tolerance, ±0.3% temperature shift.
4. NXP, *I²C-bus specification and user manual*, UM10204 Rev. 7.0
   (2021) — Standard/Fast-mode rates, rise times, pull-up window
   formulae.
5. Raspberry Pi, *RP2040 Datasheet*; Espressif, *ESP32 Series
   Datasheet* v5.3 — recognition-box figures.
6. Paul Horowitz and Winfield Hill, *The Art of Electronics*,
   3rd edition (2015) — microcontrollers at bench depth.
