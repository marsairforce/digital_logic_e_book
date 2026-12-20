# Chapter 17 — Playing with an FPGA board

Status: draft

## Purpose

Chapter 16 made a promise: a real board on the bench, and
the LED blinking. This chapter keeps it. You will describe four
circuits in Verilog — a blinker, an adder you operate with buttons,
a debounced counter, and a serial transmitter — synthesise them
into lookup tables, and load them into an FPGA that then *is*
those circuits until you tell it to be something else.

Everything here is the same logic you have already built. The
adder is Chapter 8's. The counter is Chapter 10's. The debounce is
the switch problem from the logic chapters, solved in fabric —
the FPGA's programmable interior of LUTs, flip-flops and routing,
not its hard blocks or the board around it — instead of with a
capacitor. The only new thing is the medium:
instead of wiring gates, you describe them, and a tool does the
wiring inside the chip.

## Prerequisites

- Chapters 8 and 9: adders, truth tables, and the bench adder
- Chapter 10: flip-flops, counters, setup and hold, switch bounce
- Chapter 14: UARTs and agreed baud rates
- Chapter 16: LUTs, synthesis versus simulation, constraints and
  timing closure as words; this chapter makes them habits

## You will need

- An iCEBreaker FPGA board (below) and a micro-USB cable
- A computer that can run the open toolchain (Linux, macOS or
  Windows)
- No soldering, no breadboard, no extra parts: the board carries
  its own LEDs and buttons

## Choosing the board

An FPGA board is a commitment to a toolchain, and toolchains are
where beginner projects go to die: multi-gigabyte vendor downloads,
licence servers, accounts. So this book chooses by toolchain
first. The **iCEBreaker** (1BitSquared) carries a Lattice
iCE40UP5K — 5,280 four-input LUTs, which is room for everything in
this chapter many times over, and for a small CPU later — and it
can be programmed entirely with open-source tools: Yosys to
synthesise, nextpnr to place and route, IceStorm to pack and load
the bitstream. One USB cable powers it, programs it, and carries
its serial port. It has two onboard user LEDs, a user button, and a
snap-off section: a perforated end of the board carrying five
more LEDs and three more buttons. Leave it attached for these
builds; later it can be broken off and used as a plug-in Pmod
peripheral. So the first hour needs no wiring at all.

Honest costs, stated once: at about US$80 it is not the cheapest
board, it comes from a small vendor and a few resellers rather
than a big distributor (no DigiKey Canada listing at the time
of writing),
and prices move — check before ordering. The alternatives, so you
can judge:

| Board | FPGA | Toolchain | Why not primary here |
| --- | --- | --- | --- |
| Tang Nano 9K | Gowin, 8,640 LUTs | Open (Apicula), good not mature | Cheapest real option (~US$36); headers need soldering, docs uneven. The budget path |
| UPduino v3 | iCE40UP5K, same chip | Open (IceStorm), mature | ~US$36, but one RGB LED and no buttons: button labs start with wiring |
| ULX3S | Lattice ECP5, up to 84K LUTs | Open (Trellis), mature | The best *second* board; US$155+ and a feature list that overwhelms a first chapter |
| Basys 3 | Xilinx Artix-7 | Vendor Vivado in practice | Superb trainer I/O and DigiKey Canada stock, but a huge account-gated install dates the chapter to a vendor's licensing whims |

If your school already owns Basys 3 boards, use them happily —
the Verilog in this chapter is portable; only the constraint file
and the build commands change. That portability is the point of
describing circuits instead of wiring them.

![iCEBreaker board blocks](../images/ch17-fpga-board.svg)

Read the diagram as Chapter 16's story made physical. The FPGA is
SRAM-configured, so at every power-up it loads its bitstream from
the config flash: a separate flash chip that stores the bitstream
and feeds it to the SRAM FPGA as it wakes. The circuit you last
programmed reappears.
The FT2232H bridge is two devices in one: a programmer that
writes that flash, and a USB serial port wired to FPGA pins 6
(RX) and 9 (TX). The 12 MHz oscillator on pin 35 is the heartbeat
every design in this chapter counts.

## The toolchain, once

Install **OSS CAD Suite**, the bundle that packages Yosys,
nextpnr, IceStorm and Icarus Verilog together for Linux, macOS
and Windows. One download, no licence, no account; it unpacks
as an archive you activate (its README gives the one command
per operating system) rather than a graphical installer. Two
first-hour traps, named now so they do not ambush you: on
Windows, `iceprog` needs a libusbK driver on the board's first
USB interface (the Zadig tool installs it); on Linux, your user
needs permission for the USB device (a udev rule) and usually
membership of the `dialout` group for the serial port. The
board's documentation walks through both. Then the whole
flow for every build in this chapter is four commands:

```sh
yosys -p "synth_ice40 -top blink -json blink.json" blink.v
nextpnr-ice40 --up5k --package sg48 --json blink.json \
    --pcf icebreaker.pcf --asc blink.asc --freq 12
icepack blink.asc blink.bin
iceprog blink.bin
```

![Design flow](../images/ch17-fpga-flow.svg)

Synthesis decides *what* (Chapter 16): Yosys turns Verilog into a
netlist of LUTs and flip-flops — a machine-readable list of cells
and their connections, parts plus wiring with no geography yet.
Place-and-route decides *where*:
nextpnr assigns those cells to physical sites, wires the routing,
checks the design against the 12 MHz clock you declared with
`--freq 12`, and fails the build if timing does not close. The
flags name the part (`--up5k`, the FPGA) and its package
(`--package sg48`, the 48-pin chip on the board); `-top blink`
tells Yosys which module is the circuit's outer shell. Save each
listing in this chapter as the `.v` file its module is named for,
and change the top-module and file names in these four commands
to match the build you are making. `icepack`
turns the result into a bitstream; `iceprog` writes it to the
board's flash over USB. Unplug, replug: your circuit reloads
itself. That reload is Chapter 16's SRAM-configuration paragraph,
happening on your desk.

## Constraints: naming the pins

Verilog ports are names. The board is copper. The constraint file
— `.pcf`, physical constraint file — is where names meet pins:

```text
# icebreaker.pcf (the pins this chapter uses)
set_io CLK     35   # 12 MHz oscillator
set_io BTN_N   10   # onboard button, pressed = 0
set_io LEDR_N  11   # onboard red LED, lit when 0
set_io LEDG_N  37   # onboard green LED, lit when 0
set_io RX       6   # serial into the FPGA
set_io TX       9   # serial out of the FPGA
set_io LED[0]  26   # snap-off LEDs, lit when 1
set_io LED[1]  27
set_io LED[2]  25
set_io LED[3]  23
set_io LED[4]  21
set_io BTN1    20   # snap-off buttons, pressed = 1
set_io BTN2    19
set_io BTN3    18
```

Two lessons hide in this file. First, **active levels are part of
the hardware**: the onboard LEDs light when driven *low*, the
snap-off LEDs when driven *high*, and the `_N` suffix is the
convention that warns you. Second, every port must appear here:
nextpnr stops with an error naming any unconstrained port,
which is the tools protecting you from a pin assignment you did
not choose. Constrain every port, every time. The `-nowarn` flag
on each line (add it: `set_io -nowarn CLK 35`) silences the
opposite complaint — constraints for ports a given build does
not have, since this one file serves all four builds.

One geography warning: the five snap-off LEDs form a star, not a
row — `LED[0]` is the red one in the centre, `LED[1]` to `LED[4]`
the green ones around it. Binary values in the next builds are
read by weight, not by position: centre is the ones bit. (Some
example constraint files online number these LEDs differently;
this chapter follows the board documentation.) And **Pmod**,
which the board diagram mentions, is Digilent's small
peripheral-header standard: a 12-pin connector carrying eight
signals, power and ground, so display and switch modules plug
straight in — some need headers soldered first, which is why
they are extensions, not builds.

## Reading Verilog: a five-minute primer

Chapter 16 described HDL; here is just enough syntax to read the
listings. A `module` is a circuit with named ports: `input wire`
is a signal arriving, `output wire` one leaving, `output reg`
one driven by clocked logic. `wire` is a connection; `reg` is a
register — flip-flops — despite the name. A range like `[22:0]`
is a 23-bit bus, most significant bit first; `{a, b}` glues buses
together, and `frame[0]` picks one bit out. `assign` wires a
combinational expression to an output, permanently.
`always @(posedge CLK)` describes registers: on each rising
clock edge, every `<=` assignment samples its right-hand side
and updates simultaneously, as flip-flops do. Numbers carry
their width and base: `1'b1` is one bit, binary, value 1;
underscores are readability commas. That is genuinely most of
it; the rest is explained where it appears.

## Build 1: blink, honestly

Every FPGA chapter blinks an LED. Ours does it with the arithmetic
shown, because the arithmetic is the lesson: at 12 MHz, half a
second is 6,000,000 clock cycles, and counting them is a counter
(Chapter 10) with a comparator.

```verilog
module blink #(
    parameter HALF_PERIOD = 6_000_000  // 0.5 s at 12 MHz
) (
    input  wire CLK,
    output wire LEDG_N   // onboard green LED, lit when low
);
    reg [22:0] counter = 0;
    reg        led     = 1'b1;

    always @(posedge CLK) begin
        if (counter == HALF_PERIOD - 1) begin
            counter <= 0;
            led     <= ~led;
        end else begin
            counter <= counter + 1;
        end
    end

    assign LEDG_N = ~led;
endmodule
```

Read it as a circuit, not a program. `counter` and `led` are
registers — flip-flops, clocked on the rising edge of `CLK`. The
`always` block describes what their inputs are wired to: a
comparator against 5,999,999, a mux that either increments or
resets, a toggle. It all exists at once, all the time. The
`parameter` is a compile-time constant, there so the testbench
below can shrink half a second to ten cycles. The counter is 23
bits because 2^23 = 8,388,608 is the first power of two past
6,000,000; one bit fewer and the LED would never toggle, which is
the kind of bug simulation catches and staring does not.

![Blink waveform](../images/ch17-fpga-blink.svg)

Build it, load it, watch the green LED: half a second on, half a
second off. Then ask Yosys what you actually built. Its statistics
for this design report 32 LUT4 cells and 24 flip-flops — the
23-bit counter, its comparator and incrementer, and one toggle
flip-flop. Thirty-two lookup tables out of 5,280. The chapter's
remaining builds are the same order of size (the adder is 3
LUTs, the counter 33, the UART 58); the chip is mostly empty,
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
    wire ledg_n;
    blink #(.HALF_PERIOD(10)) dut (.CLK(clk), .LEDG_N(ledg_n));
    always #5 clk = ~clk;
    initial begin
        $timeformat(-9, 0, " ns", 8);
        $monitor("%0t LEDG_N=%b", $time, ledg_n);
        #215 $finish;
    end
endmodule
```

```sh
iverilog -o blink_tb blink.v blink_tb.v && vvp blink_tb
```

The output shows `LEDG_N` toggling at 95 ns and 195 ns — every
100 ns, ten clock cycles at the testbench's 10 ns period, exactly
the shrunken half-period you asked for (the first toggle lands
at 95 rather than 100 because the clock starts low, so its first
rising edge is at 5 ns). That is the whole verification story in miniature:
shrink the constants, check the behaviour, then build the real
thing. A design that has never simulated is a hypothesis.

## Build 2: Chapter 8's adder, in fabric

Now a circuit you have wired with 74-series parts (Chapter 9). Two 2-bit
numbers from the buttons, sum on the snap-off LEDs:

```verilog
module adder (
    input  wire BTN_N,   // onboard button, pressed = 0
    input  wire BTN1,    // snap-off buttons, pressed = 1
    input  wire BTN2,
    input  wire BTN3,
    output wire [4:0] LED  // snap-off LEDs, lit when 1
);
    wire [1:0] a = {BTN2, BTN1};
    wire [1:0] b = {BTN3, ~BTN_N};
    wire [2:0] sum;
    assign sum = a + b;
    assign LED = {2'b00, sum};
endmodule
```

No clock, no registers: this is pure combinational logic, Chapter
8's truth table as three LUTs and carry cells — dedicated fast
paths that hand the carry from bit to bit. Note the `~BTN_N`:
normalising active levels at the boundary, so inside the design
"pressed" means 1 everywhere. Hold buttons to make 3 + 3 and
watch the sum read 110 in binary — centre LED off, the next two
green ones lit, by weight not position — the same answer the
bench adder gave, from a chip that was a blinker a minute ago and will
be something else a minute from now. That is the FPGA proposition
in one gesture.

## Build 3: a button you can trust

Buttons bounce (Chapter 10), and buttons are asynchronous: they
change whenever a finger decides, not on clock edges. Feeding one
straight into clocked logic invites metastability — a flip-flop
caught sampling a signal mid-change, resolving late or wrong.
The fabric cure has three stages, and you will reuse it forever:

```verilog
module counter (
    input  wire CLK,
    input  wire BTN1,        // snap-off button, pressed = 1
    output wire [4:0] LED    // snap-off LEDs, lit when 1
);
    // Two-flop synchroniser: the button is not synchronous to CLK.
    reg [1:0] sync = 2'b00;
    always @(posedge CLK) sync <= {sync[0], BTN1};

    // Debounce: accept a new level only after 20 ms of stability.
    reg        stable = 1'b0;
    reg [17:0] timer  = 0;   // 12 MHz * 20 ms = 240,000 cycles
    always @(posedge CLK) begin
        if (sync[1] == stable) begin
            timer <= 0;
        end else if (timer == 239_999) begin
            stable <= sync[1];
            timer  <= 0;
        end else begin
            timer <= timer + 1;
        end
    end

    // Rising-edge detector + counter.
    reg       stable_d = 1'b0;
    reg [4:0] count    = 0;
    always @(posedge CLK) begin
        stable_d <= stable;
        if (stable & ~stable_d)
            count <= count + 1;
    end

    assign LED = count;
endmodule
```

Stage one, the **synchroniser**: two flip-flops in series, so if
the first goes metastable it has a full clock period to resolve
before the second samples it. Stage two, the **debouncer**: a new
level must persist for 20 ms — 240,000 cycles, hence an 18-bit
timer — before it is believed; bounce, which lives in the first
few milliseconds, never survives. Stage three, the **edge
detector**: compare the debounced level with its previous value
and count only the rising edge, so holding the button counts
once. Press BTN1 and the five LEDs count in binary, one per
press, wrapping from 31 back to 0. Then bypass the debouncer —
wire `stable` straight from `sync[1]` — and press again: counts
of two or three per press, when they happen, are bounce made
visible. That experiment is worth more than the paragraph.

## Clocks and PLLs: recognition

The board gives you 12 MHz and this chapter spends it directly.
Real designs often want other frequencies — 48 MHz for USB, a
pixel clock for video — and FPGAs carry **PLLs** (phase-locked
loops, Chapter 5's oscillator discipline in hard silicon) that
multiply and divide the incoming clock cleanly. The iCE40UP5K has
one; the open toolchain can instantiate it — place a copy in your
design and wire up its ports. Recognition only for now, with one
warning that is not optional: **never divide a clock by counting
and use the result as a clock.** A counter bit used as a clock
arrives late, skewed — the same edge reaching different
flip-flops at noticeably different times — and unanalysed, and
timing closure becomes fiction. Count to make *enables* — "do
this every 6,000,000 cycles" — and let one real clock run
everything, as every build in this chapter does.

## Build 4: talking back — UART transmit

Stretch build, and the first taste of peripherals: send the
letter `A` over the USB serial port once a second, at 115200
baud. A baud is one symbol per second; here one symbol is one
bit, so 115200 baud is 115200 bits per second. Chapter 14 relied
on agreed baud rates; here is the framing it deferred. A UART
line idles high. Each byte travels as a frame:
one **start bit** (low, so the receiver can find the edge), the
eight data bits **least significant first**, and one **stop bit**
(high, back to idle) — the arrangement called 8N1: eight data
bits, no parity, one stop. No clock wire; both ends agree the
bit rate in advance and the start edge re-synchronises them
every byte. The divider arithmetic is the same honesty as
blink: 12,000,000 / 115200 = 104.17, so count 104 cycles per bit
and accept a 0.16% rate error, far inside what a UART tolerates.

```verilog
module uart_tx (
    input  wire CLK,
    output reg  TX = 1'b1   // idle high
);
    localparam DIV = 104;   // 12 MHz / 115200 = 104.17, use 104
    reg [6:0]  baud_count = 0;
    reg [3:0]  bit_index  = 0;
    reg [9:0]  frame      = 10'b1_01000001_0;  // stop, 'A', start
    reg [23:0] pause      = 0;

    always @(posedge CLK) begin
        if (pause != 0) begin
            pause <= pause - 1;
            TX    <= 1'b1;
        end else if (baud_count == DIV - 1) begin
            baud_count <= 0;
            TX         <= frame[0];
            frame      <= {frame[0], frame[9:1]};
            if (bit_index == 9) begin
                bit_index <= 0;
                pause     <= 12_000_000;  // one second between letters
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
serialisation. Load it, open a serial terminal at 115200 baud, 8N1, on the
board's serial interface (the FT2232H presents two USB devices:
the programmer and the serial port; pick the serial one), and
watch `A` arrive about once a second. A
seven-segment display on a Pmod header is the same shape of
exercise — a decoder truth table (Chapter 8) plus a multiplexing
counter — and is left as an extension.

## Timing closure, honestly

Every clocked build here closes timing trivially: 12 MHz is a
gentle clock, and nextpnr's report will show a maximum frequency
far above it. (The adder has no clock and therefore no timing
report; combinational logic's only deadline is the next thing
that samples it.) Read that report anyway. It is the habit that matters,
because the failure mode it guards against is the worst in
electronics: a design that works on your bench, at your
temperature, today, and fails intermittently somewhere warmer.
When a design stops closing — a long combinational path, a wide
adder, a faster clock — the cures are Chapter 10's discipline at
scale: pipeline the path with registers, shorten the logic
between them, or lower the clock. What never works is ignoring
the report because the LED blinked.

## Gotchas

- **Unconstrained ports stop the build.** That error is a
  friend. Constrain every port; check the `.pcf` against the
  board documentation, not against hope.
- **Active levels differ per LED and button.** The `_N` suffix is
  information. Normalise at the boundary, as the adder does.
- **The FPGA is blank until configuration loads.** At power-up
  there is a brief window where outputs are not yet your circuit.
  Harmless for LEDs; design for it before connecting anything
  that can move.
- **Simulation-only Verilog does not synthesise.** Delays and
  `$monitor` are testbench material; Yosys ignores some and
  rejects others. Declaration initialisation (`reg x = 0`) is
  the exception that works on this FPGA, because configuration
  sets the registers' starting values.
- **Blocking versus nonblocking assignment.** In clocked blocks,
  use `<=` so every register samples the old values
  simultaneously, as flip-flops do. `=` in a clocked block models
  a sequence, and sequences are software.
- **A counter bit is not a clock.** Enables, not divided clocks,
  until PLLs are properly understood.
- **3.3 V logic, not 5 V tolerant.** The iCEBreaker's I/O is
  3.3 V. Chapter 7's level-shifting rules apply before connecting
  5 V parts to Pmod headers.

## Summary

- The board is chosen by toolchain: iCEBreaker plus the open
  Yosys/nextpnr/IceStorm flow, one USB cable, no licence, no
  soldering. Tang Nano 9K is the budget path; Basys 3 the
  school-lab path; the Verilog ports between them.
- Synthesis decides what, place-and-route decides where,
  constraints name the pins, and the timing report says whether
  it works at speed. Read all four outputs, every build.
- Blink is a counter and a comparator: 6,000,000 cycles is half a
  second at 12 MHz, 32 LUTs is the price.
- Simulate first with shrunken constants; a testbench is Verilog
  that never becomes hardware.
- The adder proves combinational logic needs no clock; the
  counter proves buttons need synchronising, debouncing and edge
  detection before logic can trust them.
- UART transmit is a shift register and a divider: 104 cycles per
  bit at 115200 baud, 0.16% error, honestly computed.
- Everything built here is a few dozen LUTs of 5,280. The rest of
  the chip is where the CPU goes.

## Extensions

- Make blink breathe: PWM the LED (Chapter 3) with a duty cycle
  that ramps up and down, and notice the counter you already have
  is most of the circuit.
- Extend the adder to 4 bits with a DIP-switch Pmod, or chain the
  counter into a seconds clock on the five LEDs.
- Send your name over UART instead of `A`: a small ROM of bytes
  and an index counter. You have just built the output half of a
  computer terminal.
- Read the Yosys statistics for each build and predict the LUT
  count before synthesis. Being wrong is the education.
- Find a published iCE40 soft-core CPU design and read its
  top-level module. The five pieces of Chapter 15 will be looking
  back at you.

## References

- 1BitSquared, iCEBreaker board documentation and pinout —
  pin assignments, active levels, snap-off Pmod section.
- Lattice, iCE40 UltraPlus family datasheet — LUT counts, PLL,
  I/O voltage limits.
- Project IceStorm, Yosys and nextpnr documentation; OSS CAD
  Suite releases — the open toolchain and its commands.
- Icarus Verilog documentation — simulation and testbenches.
- Chapter 8 for the adder, Chapter 10 for counters and bounce,
  Chapter 14 for UARTs, Chapter 16 for the fabric this chapter
  fills.
