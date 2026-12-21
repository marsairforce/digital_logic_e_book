# Chapter 17 — Playing with an FPGA board

Status: draft

## Purpose

Chapter 16 made a promise: a real board on the bench, and
the LED blinking. This chapter keeps it. You will describe four
circuits in Verilog — a blinker, an adder you operate with
switches, a debounced counter, and a serial transmitter —
synthesise them into lookup tables, and load them into an FPGA
that then *is* those circuits until you tell it to be something
else.

Everything here is the same logic you have already built. The
adder is Chapter 8's. The counter is Chapter 10's. The debounce is
the switch problem from the logic chapters, solved in fabric —
the FPGA's programmable interior of LUTs, flip-flops and routing,
not its hard blocks or the board around it — instead of with a
capacitor. The only new thing is the medium:
instead of wiring gates, you describe them, and a tool does the
wiring inside the chip.

One framing note before the shopping. This chapter targets one
board and one toolchain so that every pin number and every click
can be concrete, but that does not fence you in. If you have read
this far into FPGAs you probably already know some Verilog, and
you may have a university lab, a school board, or a drawer board
with resources this book cannot imagine. Use it. The flow —
describe, simulate, constrain, synthesise, place and route, check
timing, load — and the concepts under it transfer to every vendor's
tools; only the pin names, the constraint file's spelling, and the
arithmetic for the board's clock frequency change. The board below
is a concrete instance, not a loyalty oath, and the alternatives
are named so you can discover your own.

## Prerequisites

- Chapters 8 and 9: adders, truth tables, and the bench adder
- Chapter 10: flip-flops, counters, setup and hold, switch bounce
- Chapter 14: UARTs and agreed baud rates
- Chapter 16: LUTs, synthesis versus simulation, constraints and
  timing closure as words; this chapter makes them habits

## You will need

- A Terasic DE0-Nano FPGA board (below) and a mini-USB cable —
  mini, not micro; check what is in the box before ordering one
- A Windows or Linux computer for the toolchain (macOS readers:
  see the alternate board below; the vendor tool has no native
  macOS version)
- For Build 4 only: a 3.3 V USB-to-UART adapter and two jumper
  wires, or an oscilloscope to watch the serial line instead
- No soldering, no breadboard, no extra parts for Builds 1 to 3:
  the board carries its own LEDs, switches and buttons

## Choosing the board

An FPGA board is a commitment to a toolchain, and toolchains are
where beginner projects go to die: multi-gigabyte vendor downloads,
licence servers, subscriptions. So this book chooses by criteria
first, and states them so you can re-run the decision when prices
move:

- **The toolchain must be free for the chosen device** — no paid
  licence, no subscription, no trial that expires mid-chapter.
  A free tier is acceptable only if it genuinely covers the board's
  chip. Non-open is acceptable; paid is not.
- **The toolchain must run on Linux** (and ideally macOS and
  Windows). Windows-only toolchains are out, full stop.
- **The board must be buyable** from a real distributor — DigiKey
  Canada is this book's default — not a listing that exists only
  in old forum posts.
- **Beginner I/O on the board** — LEDs, switches, buttons — so the
  first hour is logic, not wiring.

Checked live at DigiKey Canada on 2026-12-20 (prices and stock
move; re-check before ordering):

| Board | FPGA | DigiKey Canada, 2026-12-20 | Toolchain | Verdict |
| --- | --- | --- | --- | --- |
| **Terasic DE0-Nano** (P0082-ND) | Intel/Altera Cyclone IV EP4CE22, 22,320 logic elements | $180.25 CAD, 64 in stock | Quartus Prime Lite: free, no licence file, Windows/Linux, no native macOS | **Primary.** 8 LEDs, 4 DIP switches, 2 buttons onboard; every build in this chapter needs no wiring until the UART |
| Lattice iCE40UP5K-B-EVN (220-2134-ND) | Lattice iCE40UP5K, 5,280 LUTs | $152.44 CAD, 77 in stock | Open IceStorm flow (Yosys/nextpnr): free, Linux/macOS/Windows | The open-toolchain and macOS alternate. Cheaper, but no user LEDs, switches or buttons — every build starts on a breadboard |
| Digilent Cmod A7-35T | AMD/Xilinx Artix-7 XC7A35T | $161.06 CAD, 1,724 in stock | Vivado free tier covers the XC7A35T; Windows/Linux, no macOS, large account-gated download | In stock and sane, but minimal onboard I/O for a first chapter |
| Digilent Basys 3 | Artix-7 XC7A35T | Stock unverified — search results conflicted on the day | Vivado free tier, as above | Superb trainer I/O; if your school already owns them, use them happily |
| 1BitSquared iCEBreaker | iCE40UP5K | Not buyable when checked: maker out of stock, SparkFun retired it, no DigiKey Canada listing | Open IceStorm flow | Lovely board, recognition only until it can be bought again |

Also checked and set aside that day: the Terasic DE10-Lite
(MAX 10, switches/LEDs/seven-segments, Quartus Lite) had no
DigiKey Canada listing found; the DE10-Nano was in stock around
$443 CAD but is a system-on-chip board, overkill here; the Arty
A7-35T was obsolete with none in stock, Lattice's ECP5 evaluation
board had none in stock, and the iCE40-HX8K breakout showed about
$190 CAD in a search index a few days old, unverified live.

The honest trade between the top two: the Lattice board is about
$28 CAD cheaper and its toolchain is open and runs everywhere,
macOS included — but it has no user I/O at all, so a beginner
wires nine-odd breadboard signals before learning anything, and
its one RGB LED sits behind a special hard driver block. The
DE0-Nano costs a little more and its toolchain is a big vendor
download with no native macOS version — but you open the box,
plug in one cable, and the switches and LEDs the chapter needs
are already there. For a first FPGA chapter, I/O you can touch
wins. If you are Mac-only, or open tools matter more to you than
onboard I/O, take the Lattice board instead: the Verilog below is
portable, and what changes is the constraint file, the clock
arithmetic (12 MHz there, 50 MHz here), and breadboarding the
switches and LEDs. That portability is the point of describing
circuits instead of wiring them.

![DE0-Nano board blocks](../images/ch17-fpga-board.svg)

Read the diagram as Chapter 16's story made physical. The FPGA is
SRAM-configured, so at every power-up it loads its bitstream from
the config flash: a separate flash chip (the board's EPCS serial
configuration device) that stores the bitstream and feeds it to
the SRAM FPGA as it wakes. The built-in USB-Blaster circuit is
the programmer: one mini-USB cable powers the board and loads
designs. Note what it is *not*: unlike some boards, it carries no
USB serial port, which is why Build 4 needs the external adapter.
The 50 MHz oscillator is the heartbeat every design in this
chapter counts, and the two 40-pin GPIO headers are where your
future peripherals live.

### Tangent: a garden of vendor tools

Every FPGA vendor ships its own toolchain, and no two agree on
names: Intel/Altera has Quartus, AMD (Xilinx) has Vivado, Lattice
has Diamond and Radiant, Microchip has Libero, Gowin has its own
EDA — and alongside them, open flows cover some families:
IceStorm for Lattice iCE40, Trellis for ECP5, Apicula for Gowin.
Under the names the shape is always the same: describe in an HDL,
simulate, constrain the pins, synthesise, place and route, check
timing, load a bitstream. What differs is the licence (free tier,
paid subscription, open source), the platforms (Windows-only
tools still exist; most serious ones run on Linux; native macOS
is rare outside the open flows), the download size, and which
devices the free version covers — Quartus Prime Lite, for
example, covers Cyclone IV, Cyclone V, Cyclone 10 LP and MAX 10
but not the newer Agilex families, which need a different
edition. Check those four things for any board you are tempted
by, in that order, and most toolchain disappointments happen
before you spend money instead of after. This book's criteria —
free for the device, no subscription, runs on Linux, buyable
board — are one reader's line, stated so you can move it.

> **The more you know:** the programmer is part of the toolchain
> too. This board carries its USB-Blaster built in, so one cable
> does everything. Stray from this path — a bare core board, a
> different vendor — and you will likely need that family's
> programming dongle as a separate purchase: USB Blaster for
> Intel/Altera, a JTAG cable for AMD/Xilinx, and so on, each with
> its own connector and driver. It is the classic FPGA rite of
> passage to have the board arrive and only then remember the
> dongle. Check before you order, and budget for it if the board
> does not include one.

## The toolchain, once

Install **Quartus Prime Lite Edition** from Intel/Altera. It is
free and needs no licence file, and it genuinely covers this
board's Cyclone IV EP4CE22 — that coverage is the reason the
board is primary, and it is worth re-verifying for any future
board, because free tiers have edges (Lite does not cover
Agilex). Two honest costs: the download is multi-gigabyte and
account-gated, and there is no native macOS version — Windows
and Linux only. Slim it down by installing only the Cyclone IV
device support when the installer offers the choice.

For simulation this chapter uses **Icarus Verilog** (`iverilog`),
free and open on all three operating systems, rather than the
vendor-bundled simulator, whose free licence is a separate
request. Simulation is simulation; the testbench habit matters
more than whose simulator runs it.

The flow for every build:

1. Create a Quartus project, choose the device
   **EP4CE22F17C6** (Cyclone IV E family), and add the build's
   `.v` file, setting its module as the top-level entity.
2. Import the pin assignments below (Assignments → Import
   Assignments, or paste them into the project's `.qsf` file).
3. Compile. Read the fitter and timing reports, not just the
   green tick.
4. Load it: Tools → Programmer, hardware set to the board's
   USB-Blaster, add the compiled `.sof` file, Start.

![Design flow](../images/ch17-fpga-flow.svg)

Synthesis decides *what* (Chapter 16): Quartus turns Verilog into
a netlist of logic elements and flip-flops — a machine-readable
list of cells and their connections, parts plus wiring with no
geography yet. Place-and-route (the fitter) decides *where*: it
assigns those cells to physical sites and wires the routing.
Timing analysis checks the result against the clock you declare
— for this board, a one-line constraint file (`create_clock
-period 20.000 [get_ports CLOCK_50]`, 20 ns being 50 MHz) tells
the analyser what to prove, and it reports whether timing
closes. A `.sof` file loaded over JTAG is volatile: it vanishes
at power-off, which is perfect while experimenting. When a
design deserves to survive unplugging, Quartus can convert it
for the board's EPCS config flash instead; that reload at
power-up is Chapter 16's SRAM-configuration paragraph, happening
on your desk.

## Constraints: naming the pins

Verilog ports are names. The board is copper. The constraint
file — `.qsf`, Quartus settings file — is where names meet pins.
These are the DE0-Nano pins this chapter uses, from the Terasic
user manual:

```text
# de0_nano.qsf (the pins this chapter uses)
set_location_assignment PIN_R8  -to CLOCK_50
set_location_assignment PIN_A15 -to LED[0]
set_location_assignment PIN_A13 -to LED[1]
set_location_assignment PIN_B13 -to LED[2]
set_location_assignment PIN_A11 -to LED[3]
set_location_assignment PIN_D1  -to LED[4]
set_location_assignment PIN_F3  -to LED[5]
set_location_assignment PIN_B1  -to LED[6]
set_location_assignment PIN_L3  -to LED[7]
set_location_assignment PIN_J15 -to KEY[0]
set_location_assignment PIN_E1  -to KEY[1]
set_location_assignment PIN_M1  -to SW[0]
set_location_assignment PIN_T8  -to SW[1]
set_location_assignment PIN_B9  -to SW[2]
set_location_assignment PIN_M15 -to SW[3]
set_location_assignment PIN_D3  -to TX
```

`PIN_R8` and friends are ball names on the FPGA's BGA package —
the letter-number grid Chapter 16's package discussion promised.
`TX` is not onboard: PIN_D3 is GPIO header JP1 pin 2, where Build
4's adapter wire goes (ground is JP1 pin 12).

Two lessons hide in this file. First, **active levels are part of
the hardware**: the LEDs light when driven *high*, the pushbuttons
read *low* when pressed, and the DIP switches read high in the
DOWN position and low in the UP position, per the manual — verify
that last one against Build 2's LEDs before trusting it, because
DIP-switch "on" conventions are a classic trap. Second, and
unlike the open flow: **Quartus does not stop on an unconstrained
port.** Leave a port out of the `.qsf` and the fitter quietly
assigns it some pin of its own choosing, and your LED stays dark
for reasons that look like a logic bug. Constrain every port,
every time, and glance at the fitter's pin report to confirm the
pins are the ones you chose.

## Reading Verilog: a five-minute primer

Chapter 16 described HDL; here is just enough syntax to read the
listings. A `module` is a circuit with named ports: `input wire`
is a signal arriving, `output wire` one leaving, `output reg`
one driven by clocked logic. `wire` is a connection; `reg` is a
register — flip-flops — despite the name. A range like `[24:0]`
is a 25-bit bus, most significant bit first; `{a, b}` glues buses
together, and `frame[0]` picks one bit out. `assign` wires a
combinational expression to an output, permanently.
`always @(posedge CLOCK_50)` describes registers: on each rising
clock edge, every `<=` assignment samples its right-hand side
and updates simultaneously, as flip-flops do. Numbers carry
their width and base: `1'b1` is one bit, binary, value 1;
underscores are readability commas. That is genuinely most of
it; the rest is explained where it appears.

## Build 1: blink, honestly

Every FPGA chapter blinks an LED. Ours does it with the arithmetic
shown, because the arithmetic is the lesson: at 50 MHz, half a
second is 25,000,000 clock cycles, and counting them is a counter
(Chapter 10) with a comparator.

```verilog
module blink #(
    parameter HALF_PERIOD = 25_000_000  // 0.5 s at 50 MHz
) (
    input  wire       CLOCK_50,
    output wire [7:0] LED
);
    reg [24:0] counter = 0;
    reg        led     = 1'b0;

    always @(posedge CLOCK_50) begin
        if (counter == HALF_PERIOD - 1) begin
            counter <= 0;
            led     <= ~led;
        end else begin
            counter <= counter + 1;
        end
    end

    assign LED = {7'b0000000, led};
endmodule
```

Read it as a circuit, not a program. `counter` and `led` are
registers — flip-flops, clocked on the rising edge of `CLOCK_50`.
The `always` block describes what their inputs are wired to: a
comparator against 24,999,999, a mux that either increments or
resets, a toggle. It all exists at once, all the time. The
`parameter` is a compile-time constant, there so the testbench
below can shrink half a second to ten cycles. The counter is 25
bits because 2^25 = 33,554,432 is the first power of two past
25,000,000; one bit fewer and the LED would never toggle, which
is the kind of bug simulation catches and staring does not.

![Blink waveform](../images/ch17-fpga-blink.svg)

Build it, load it, watch LED[0]: half a second on, half a second
off. Then ask what you actually built. Quartus's fitter report
gives the logic-element count; synthesising the same listing with
the open Yosys tool targeting Cyclone IV gives about 44 logic
cells and 26 flip-flops — the 25-bit counter, its comparator and
incrementer, and one toggle flip-flop — and Quartus's number
should be the same order of size. Forty-odd logic elements out
of 22,320. The chapter's remaining builds are the same scale
(the adder is 3 logic cells, the counter about 49, the UART
about 62, by the same measure); the chip is mostly empty,
waiting for the CPU.

## Simulate before you build

Chapter 16 warned that simulation and synthesis are different
lives of the same language. The professional habit is to live the
simulation life first: a **testbench** is Verilog that exists only
in the simulator, poking your design's inputs and checking its
outputs, with delays and printing allowed because nothing is
being built.

Four pieces of simulator-only syntax to recognise in the listing:
`` `timescale 1ns/1ps `` says delays are counted in nanoseconds
(and resolved to picoseconds); `initial` is a block that runs
once, from time zero; `#5` means wait five of those time units,
here 5 ns; and `$monitor` prints a line whenever the values it
watches change.

```verilog
`timescale 1ns/1ps
module blink_tb;
    reg clk = 0;
    wire [7:0] led;
    blink #(.HALF_PERIOD(10)) dut (.CLOCK_50(clk), .LED(led));
    always #5 clk = ~clk;
    initial begin
        $timeformat(-9, 0, " ns", 8);
        $monitor("%0t LED[0]=%b", $time, led[0]);
        #215 $finish;
    end
endmodule
```

```sh
iverilog -o blink_tb blink.v blink_tb.v && vvp blink_tb
```

The output shows `LED[0]` toggling at 95 ns and 195 ns — every
100 ns, ten clock cycles at the testbench's 10 ns period, exactly
the shrunken half-period you asked for (the first toggle lands
at 95 rather than 100 because the clock starts low, so its first
rising edge is at 5 ns). That is the whole verification story in
miniature: shrink the constants, check the behaviour, then build
the real thing. A design that has never simulated is a
hypothesis.

## Build 2: Chapter 8's adder, in fabric

Now a circuit you have wired with 74-series parts (Chapter 9).
Two 2-bit numbers from the DIP switches, sum on the LEDs:

```verilog
module adder (
    input  wire [3:0] SW,    // DIP switches: SW[1:0] + SW[3:2]
    output wire [7:0] LED
);
    wire [1:0] a = SW[1:0];
    wire [1:0] b = SW[3:2];
    wire [2:0] sum;
    assign sum = a + b;
    assign LED = {5'b00000, sum};
endmodule
```

No clock, no registers: this is pure combinational logic, Chapter
8's truth table as three logic cells and carry paths — dedicated
fast routes that hand the carry from bit to bit. Set the switches
to make 3 + 3 and watch the sum read 110 in binary on LED[2:0] —
the same answer the bench adder gave, from a chip that was a
blinker a minute ago and will be something else a minute from
now. That is the FPGA proposition in one gesture. (If your
switches read backwards from the manual's DOWN-means-high, you
will see it here immediately: invert `SW` at the boundary and
note it in your copy of the constraint file. Active levels are
hardware facts, and hardware gets the last word.)

## Build 3: a button you can trust

Buttons bounce (Chapter 10), and buttons are asynchronous: they
change whenever a finger decides, not on clock edges. Feeding one
straight into clocked logic invites metastability — a flip-flop
caught sampling a signal mid-change, resolving late or wrong.
The fabric cure has three stages, and you will reuse it forever:

```verilog
module counter (
    input  wire       CLOCK_50,
    input  wire [1:0] KEY,   // pushbuttons, pressed = 0
    output wire [7:0] LED
);
    wire btn = ~KEY[0];      // normalise: pressed = 1 inside

    // Two-flop synchroniser: the button is not synchronous to CLOCK_50.
    reg [1:0] sync = 2'b00;
    always @(posedge CLOCK_50) sync <= {sync[0], btn};

    // Debounce: accept a new level only after 20 ms of stability.
    reg        stable = 1'b0;
    reg [19:0] timer  = 0;   // 50 MHz * 20 ms = 1,000,000 cycles
    always @(posedge CLOCK_50) begin
        if (sync[1] == stable) begin
            timer <= 0;
        end else if (timer == 999_999) begin
            stable <= sync[1];
            timer  <= 0;
        end else begin
            timer <= timer + 1;
        end
    end

    // Rising-edge detector + counter.
    reg       stable_d = 1'b0;
    reg [7:0] count    = 0;
    always @(posedge CLOCK_50) begin
        stable_d <= stable;
        if (stable & ~stable_d)
            count <= count + 1;
    end

    assign LED = count;
endmodule
```

Note the `~KEY[0]` first: normalising active levels at the
boundary, so inside the design "pressed" means 1 everywhere.
Stage one, the **synchroniser**: two flip-flops in series, so if
the first goes metastable it has a full clock period to resolve
before the second samples it. Stage two, the **debouncer**: a new
level must persist for 20 ms — 1,000,000 cycles at 50 MHz, hence
a 20-bit timer — before it is believed; bounce, which lives in
the first few milliseconds, never survives. Stage three, the
**edge detector**: compare the debounced level with its previous
value and count only the rising edge, so holding the button
counts once. Press KEY0 and the eight LEDs count in binary, one
per press, wrapping from 255 back to 0.

An honest footnote: this board's buttons already pass through a
Schmitt-trigger debounce circuit before reaching the FPGA, so on
*this* board you could skip stage two and probably never see a
double count. Build it anyway. The chain is the portable skill —
the next button you meet, on a header or a breadboard, will not
have a Schmitt trigger guarding it — and stages one and three
are needed regardless. If you want to *see* bounce, wire a bare
button to a GPIO pin, point `btn` at it, bypass the debouncer,
and press: counts of two or three per press, when they happen,
are bounce made visible. That experiment is worth more than the
paragraph.

## Clocks and PLLs: recognition

The board gives you 50 MHz and this chapter spends it directly.
Real designs often want other frequencies — a pixel clock for
video, an exact baud multiple — and FPGAs carry **PLLs**
(phase-locked loops, Chapter 5's oscillator discipline in hard
silicon) that multiply and divide the incoming clock cleanly.
The Cyclone IV on this board has four; Quartus can instantiate
one from its IP catalogue — place a copy in your design and wire
up its ports. Recognition only for now, with one warning that is
not optional: **never divide a clock by counting and use the
result as a clock.** A counter bit used as a clock arrives late,
skewed — the same edge reaching different flip-flops at
noticeably different times — and unanalysed, and timing closure
becomes fiction. Count to make *enables* — "do this every
25,000,000 cycles" — and let one real clock run everything, as
every build in this chapter does.

## Build 4: talking back — UART transmit

Stretch build, and the first taste of peripherals: send the
letter `A` over a serial line once a second, at 115200 baud. A
baud is one symbol per second; here one symbol is one bit, so
115200 baud is 115200 bits per second. Chapter 14 relied on
agreed baud rates; here is the framing it deferred. A UART line
idles high. Each byte travels as a frame: one **start bit**
(low, so the receiver can find the edge), the eight data bits
**least significant first**, and one **stop bit** (high, back to
idle) — the arrangement called 8N1: eight data bits, no parity,
one stop. No clock wire; both ends agree the bit rate in advance
and the start edge re-synchronises them every byte. The divider
arithmetic is the same honesty as blink: 50,000,000 / 115200 =
434.03, so count 434 cycles per bit and accept a 0.006% rate
error, far inside what a UART tolerates.

```verilog
module uart_tx (
    input  wire CLOCK_50,
    output reg  TX = 1'b1   // idle high, on GPIO header JP1 pin 2
);
    localparam DIV = 434;   // 50 MHz / 115200 = 434.03, use 434
    reg [8:0]  baud_count = 0;
    reg [3:0]  bit_index  = 0;
    reg [9:0]  frame      = 10'b1_01000001_0;  // stop, 'A', start
    reg [25:0] pause      = 0;

    always @(posedge CLOCK_50) begin
        if (pause != 0) begin
            pause <= pause - 1;
            TX    <= 1'b1;
        end else if (baud_count == DIV - 1) begin
            baud_count <= 0;
            TX         <= frame[0];
            frame      <= {frame[0], frame[9:1]};
            if (bit_index == 9) begin
                bit_index <= 0;
                pause     <= 50_000_000;  // one second between letters
            end else begin
                bit_index <= bit_index + 1;
            end
        end else begin
            baud_count <= baud_count + 1;
        end
    end
endmodule
```

The frame register holds the whole UART word — start bit, `A`
least-significant bit first, stop bit — and rotates it out one
bit per baud tick, which is a shift register (Chapter 10) doing
serialisation. The board has no USB serial port, so the signal
leaves on a GPIO pin: wire JP1 pin 2 (`TX`) to the RX pin of a
3.3 V USB-to-UART adapter, JP1 pin 12 (ground) to the adapter's
ground — common ground, always, Chapter 7's rule — and open a
serial terminal at 115200 baud, 8N1, on the adapter's port.
Watch `A` arrive about once a second. No adapter? A scope on JP1
pin 2 shows the same frame as a waveform: idle high, start bit
low, the `A` pattern, stop bit high, once a second. A
seven-segment display on the GPIO headers is the same shape of
exercise — a decoder truth table (Chapter 8) plus a multiplexing
counter — and is left as an extension.

## Timing closure, honestly

Every clocked build here closes timing trivially: 50 MHz is a
gentle clock for this chip, and the timing analyser's report
will show slack to spare. (The adder has no clock and therefore
no timing report; combinational logic's only deadline is the
next thing that samples it.) Read that report anyway. It is the
habit that matters, because the failure mode it guards against
is the worst in electronics: a design that works on your bench,
at your temperature, today, and fails intermittently somewhere
warmer. When a design stops closing — a long combinational
path, a wide adder, a faster clock — the cures are Chapter 10's
discipline at scale: pipeline the path with registers, shorten
the logic between them, or lower the clock. What never works is
ignoring the report because the LED blinked.

## Gotchas

- **Unconstrained ports get pins anyway.** Quartus assigns them
  itself and says little. Constrain every port; check the
  fitter's pin report against the board manual, not against hope.
- **Active levels differ per device.** Buttons read low when
  pressed, LEDs light high, DIP switches have a DOWN-means-high
  convention to verify. Normalise at the boundary, as the
  counter does.
- **A `.sof` is volatile.** Power off, design gone. That is a
  feature while experimenting; program the EPCS config flash
  when a design should reload itself at power-up.
- **The FPGA is blank until configuration loads.** At power-up
  there is a brief window where outputs are not yet your circuit.
  Harmless for LEDs; design for it before connecting anything
  that can move.
- **Simulation-only Verilog does not synthesise.** Delays and
  `$monitor` are testbench material; synthesis ignores some and
  rejects others. Declaration initialisation (`reg x = 0`) is
  the exception that works on this FPGA, because configuration
  sets the registers' starting values.
- **Blocking versus nonblocking assignment.** In clocked blocks,
  use `<=` so every register samples the old values
  simultaneously, as flip-flops do. `=` in a clocked block models
  a sequence, and sequences are software.
- **A counter bit is not a clock.** Enables, not divided clocks,
  until PLLs are properly understood.
- **3.3 V logic, not 5 V tolerant.** The board's GPIO is 3.3 V.
  Chapter 7's level-shifting rules apply before connecting 5 V
  parts to the headers — and a 5 V USB-UART adapter is exactly
  the part that bites here; use a 3.3 V one.

## Summary

- The board is chosen by criteria: free toolchain for the device
  (no paid licence, no subscription), runs on Linux, buyable at
  a real distributor, beginner I/O onboard. On 2026-12-20 that
  was the Terasic DE0-Nano at DigiKey Canada; the Lattice
  iCE40UP5K evaluation board is the open-toolchain/macOS
  alternate, and the Verilog ports between them.
- Synthesis decides what, place-and-route decides where,
  constraints name the pins, and the timing report says whether
  it works at speed. Read all four outputs, every build.
- Blink is a counter and a comparator: 25,000,000 cycles is half
  a second at 50 MHz, a few dozen logic elements is the price.
- Simulate first with shrunken constants; a testbench is Verilog
  that never becomes hardware.
- The adder proves combinational logic needs no clock; the
  counter proves buttons need synchronising, debouncing and edge
  detection before logic can trust them.
- UART transmit is a shift register and a divider: 434 cycles
  per bit at 115200 baud, 0.006% error, honestly computed.
- Everything built here is a few dozen logic elements of
  22,320. The rest of the chip is where the CPU goes.

## Extensions

- Make blink breathe: PWM the LED (Chapter 3) with a duty cycle
  that ramps up and down, and notice the counter you already have
  is most of the circuit.
- Extend the adder: two 4-bit numbers need more switches than
  the board has, so take the second number from a counter, or
  chain the button counter into a seconds clock on the LEDs.
- Send your name over UART instead of `A`: a small ROM of bytes
  and an index counter. You have just built the output half of a
  computer terminal.
- Read the fitter report for each build and predict the
  logic-element count before synthesis. Being wrong is the
  education.
- Find a published soft-core CPU design for Cyclone IV and read
  its top-level module. The five pieces of Chapter 15 will be
  looking back at you.

## References

- Terasic, DE0-Nano user manual — pin assignments, active
  levels, GPIO headers, USB-Blaster and EPCS configuration.
- Intel/Altera, Quartus Prime Lite Edition documentation —
  free, no licence file; device support covers Cyclone IV,
  Cyclone V, Cyclone 10 LP and MAX 10, not Agilex; Windows and
  Linux hosts, no native macOS.
- Lattice, iCE40 UltraPlus family datasheet and
  ICE40UP5K-B-EVN user guide (FPGA-UG-02001) — the alternate
  board and its open IceStorm toolchain.
- DigiKey Canada listings checked 2026-12-20: DE0-Nano
  P0082-ND, ICE40UP5K-B-EVN 220-2134-ND, Cmod A7-35T — prices
  and stock in the table are that day's, and will move.
- Icarus Verilog documentation — simulation and testbenches.
- Learning more Verilog (links checked 2026-12-20):
  [HDLBits](https://hdlbits.01xz.net/wiki/Main_Page) for
  bite-sized exercises with instant checking;
  [Nandland's FPGA 101](https://nandland.com/fpga-101/) for
  beginner board tutorials;
  [ASIC World's Verilog tutorial](https://www.asic-world.com/verilog/veritut.html)
  as a language reference;
  [ZipCPU's tutorial](https://zipcpu.com/tutorial/) when you
  want the deeper end, including formal verification; and
  [EDA Playground](https://www.edaplayground.com/) to simulate
  Verilog in a browser (an account may be needed).
- Chapter 8 for the adder, Chapter 10 for counters and bounce,
  Chapter 14 for UARTs, Chapter 16 for the fabric this chapter
  fills.
