# Chapter 16 — Programmable logic

Status: draft

## Purpose

Every *circuit* so far was decided at the factory. A 74HC00 is a
NAND gate forever. Even the ATmega328P, whose program you rewrite
freely, runs that program on a CPU its designers chose. This
chapter is about the other idea, the one that quietly runs the
modern world: ship silicon whose function is decided *later* — by
you, on your bench, or every time the power comes on.

The story runs from fuses you blow yourself, through electrons
trapped on a floating island of polysilicon, to the FPGA: a chip
that is mostly potential, waiting for a configuration file — a **bitstream** — to tell it
what circuit to be. It ends where Chapter 15 pointed. Why an FPGA?
Because you want to implement your own CPU architecture — the five
pieces, your datapath, your instruction set — and no factory will
ever sell you that chip. You have to become the factory.

This is mostly a history and recognition chapter. The bench work
is on paper: program a PAL by hand, fill in a lookup table. The
real board comes in the next chapter.

## Prerequisites

- Chapter 1: MOSFETs, threshold voltage, and the band gap
- Chapter 8: truth tables, sum of products, Karnaugh maps
- Chapter 10: flip-flops, registers, state machines
- Chapter 14: the microcontroller whose flash and EEPROM this
  chapter explains
- Chapter 15: the five pieces of a CPU, and why you might want
  your own

## You will need

- Paper and pencil. No purchases; the FPGA board is next chapter.

## Deciding later: the whole idea in one figure

![Programmable logic timeline](../images/ch16-pld-timeline.svg)

Read the timeline as one sentence: each generation moves the
decision later. Mask ROM decides at the factory. PROM decides on
your bench, once. EPROM decides on your bench, repeatedly, if you
own an ultraviolet lamp and patience. EEPROM and flash decide in
circuit, electrically. An SRAM FPGA decides at every power-up,
which is why the same chip can be a video controller on Monday and
your CPU on Tuesday.

Two different things get programmed along the way, and keeping
them separate keeps the history readable:

- **Memory**: storing bits. PROM, EPROM, EEPROM and flash are
  answers to "how do I keep data with no power?"
- **Logic**: storing a *circuit*. PAL, GAL, CPLD and FPGA are
  answers to "how do I keep a wiring diagram?"

The second family is built from the first family's tricks — a GAL
is floating gates arranged as logic, an FPGA's configuration is
stored in SRAM or flash — so we take memory first.

## Fused-link PROM: programming with a tiny explosion

A mask ROM has its bits fixed by a code photomask in the
factory. Fine for a million units; useless for ten. The
**PROM** — programmable read-only memory — moved the decision to
the bench. Radiation Inc. introduced a practical bipolar TTL PROM
in 1970 (64 words × 8 bits); Harris had fusible-link diode
matrices in use a few years earlier, so treat 1970 as "when it
became a product you could buy", not a bolt from the blue.

Inside, every bit cell contains a deliberate weak link — a
narrowed strip of nichrome (Signetics, MMI, Motorola) or
titanium-tungsten (TI) — in series with a diode or transistor.
Unprogrammed, the link is intact and the bit reads one way. To
program, a programmer applies a controlled high-current pulse to
the chosen cell. The narrow strip heats, melts, and opens:
permanently. You have blown a fuse far narrower than a hair, inside a
chip, on purpose. A 74S188 held 32 × 8 bits; programming it meant
up to 256 tiny decisions, each irreversible.

Sit with the consequences, because they shaped an era:

- **One-time programmable (OTP).** A mistake is a dead chip. You
  checked your table twice, then blew fuses.
- **The programmer was equipment.** PROM programmers were serious
  bench instruments with sockets, pulse generators and verify
  modes.
- **But the decision was yours.** A PROM could be a lookup table,
  a seven-segment decoder, a character generator, microcode for a
  CPU (Chapter 15), or the next-state table of a Chapter 10 state machine (add
  registers for the state itself) — any combinational function you
  could write as a truth table, in one chip, instead of a board of
  74-series.

That last point is the seed of everything in this chapter. A PROM
is a truth table in silicon: address in, stored word out. Chapter
8's pipeline — words, truth table, gates — with the gates replaced
by memory. Remember that when we reach lookup tables.

## EPROM: electrons on an island

Blowing fuses is final. What if the bit could be un-blown?

Dawon Kahng and Simon Sze proposed floating-gate MOS storage at
Bell Labs in 1967. Dov Frohman at Intel turned it into a product:
the 1702 EPROM of 1971, 256 × 8 bits, with a quartz window in the
package lid so you could see the die — and so ultraviolet light
could reach it.

![Floating-gate cell](../images/ch16-pld-floating-gate.svg)

The cell is a MOSFET with a twist Chapter 1 prepared you for. A
normal MOSFET's gate is wired to the outside world; its voltage
decides whether the channel conducts. Here there are *two* gates.
The **control gate** is wired normally. Between it and the
channel sits the **floating gate**: a slab of polysilicon
completely surrounded by silicon dioxide, connected to nothing.
Floating is literal. It is an island.

Programming is **hot-electron injection**. Apply a high voltage
to the control gate and drain — 25 V on the 2716 generation,
21 V, then 12.5 V as processes improved; the original 1702 wanted
roughly −47 V pulses, because 1971 was a different country — and
electrons racing through the channel gain enough energy to jump
onto the island. The wall they jump is worth naming precisely,
because Chapter 1 lets you check it: not silicon dioxide's own
band gap (about 9 eV), but the roughly 3.2 eV step between
silicon's conduction band and the oxide's — the barrier an
electron in the channel actually faces. That step is why oxide
insulates so well, and why getting electrons through takes
violence.

Once there, they stay. The oxide that was so hard to cross
inward is just as hard to cross outward, and with no wire there
is nowhere for charge to leak. Retention is specified in
decades — commonly 10 to 20 years on a datasheet, often longer
in practice.
The trapped negative charge raises the transistor's threshold
voltage: apply the normal read voltage to the control gate and
the channel refuses to conduct. The cell reads as 0. Unprogrammed
cells, island empty, conduct and read as 1. So the classic NMOS EPROM erases to all
1s and programs selected bits to 0 — a convention flash keeps to
this day. (The PMOS 1702 itself ran the other way: erased to 0s,
programmed to 1s. Conventions have birthdays.) The figure shows
the NMOS cell that became the classic.

Erasure is the famous part. Shine short-wave ultraviolet
(253.7 nm, the mercury line) through the quartz window for
fifteen to thirty minutes. Chapter 1's arithmetic: a 253.7 nm
photon carries 1240/253.7 ≈ 4.9 eV — comfortably over the 3.2 eV
barrier — so trapped electrons absorb photons and escape the
island. The whole chip
erases at once; there is no selective erase. Then you program it
again. The window got a sticky label in service, because sunlight
contains enough UV to erase slowly, and nobody wants firmware
that fades on a windowsill.

Windowless plastic OTP EPROMs existed too: usually the same die,
no window,
program once. Cheaper, and a quiet admission that most parts are
never erased.

## EEPROM and flash: tunnelling instead of jumping

UV erase is charming and impractical: remove chip, bake under a
lamp, reprogram, refit. The fix was to make the oxide thin enough
that electrons could get through *electrically, in both
directions*, by **Fowler–Nordheim tunnelling** — quantum
mechanics doing what the word "insulator" says should not happen.
Under a strong electric field the oxide's energy barrier becomes
a thin triangle, and electrons tunnel through it. No hot
electrons, no photons; just field, and patience measured in
milliseconds.

Siemens patented a tunnelling EEPROM in 1974; Eli Harari
demonstrated thin-oxide devices at Hughes in the late 1970s;
Intel's 2816 brought **EEPROM** — electrically erasable PROM —
to market around 1980. A select transistor per cell means any
byte can be erased and rewritten in circuit (internally an
erase-then-write; early parts like the 2816 still wanted a
separate high programming voltage, so "in circuit" improved with
age). That is the memory
in your Chapter 14 microcontroller holding calibration constants,
and in every device that remembers settings without a battery.
Endurance is typically 100,000 to a million cycles: plenty for
settings, not for RAM duty.

Fujio Masuoka at Toshiba asked what happened if you gave up byte
erasure. His answer, filed in 1980 and presented through the
1980s, was **flash**: erase a whole block at once, program bits
within it, get far denser and cheaper memory. Two architectures
split the world:

- **NOR flash** (presented 1984, Intel commercial part 1988):
  cells effectively in parallel, random access, code can execute
  directly from it. The firmware memory.
- **NAND flash** (presented at IEDM 1987): cells in series
  strings, accessed a page at a time, much denser per dollar,
  needs error correction and block management. The storage
  memory — every SSD and SD card is NAND with a controller hiding
  its manners.

Both keep the EPROM conventions: erase to 1s, program to 0s,
endurance finite (order 100,000 cycles for single-level cells,
down to around 1,000 for dense multi-level NAND; NOR programs a
byte or word at a time, NAND a page at a time). Chapter 14 rated
your Nano's flash at 10,000 cycles and its EEPROM at 100,000 —
same floating-gate wear, different cell designs and guarantees.

## PAL and GAL: sum of products in silicon

Memory stores bits. Now store a circuit.

Chapter 8's pipeline ends in sum of products: AND terms ORed
together. The **PLA** (programmable logic array) built exactly
that structure in silicon — a plane of AND gates feeding a plane
of OR gates, with a fuse at every crossing. Signetics' 82S100
field-programmable PLA of 1975 offered 16 inputs, 48 shared
product terms and 8 outputs, both planes programmable. It worked,
and it was hot (about 600 mW of bipolar static power) and
expensive, because two programmable planes of fuses are a lot of
silicon to drive.

Monolithic Memories fixed it by subtraction. The **PAL**
(programmable array logic), project-managed by John Birkner with
circuit design by H. T. Chua, shipped in March 1978: programmable
AND plane, *fixed* OR plane. Each output gets a predetermined
group of product terms. You lose some freedom — a function needing
more terms than its output's allotment does not fit — and gain
speed and a price people would pay.

![PAL AND-OR plane](../images/ch16-pld-pal-plane.svg)

The figure is the whole idea. Inputs and their complements run as
columns; each product term is a row; an × is a fuse kept, a ○ a
fuse blown. Programming a PAL is choosing which × marks survive —
Chapter 8's Karnaugh map, rendered as hardware. The part numbers
told you the shape, with a catch: the 16 counts *array* inputs,
including output feedback. A PAL16L8 is a 20-pin part — 10
dedicated inputs, 6 pins that can be inputs or outputs, 2 outputs
— so 16 inputs only if you surrender most of the outputs. A
PAL16R8 spends its pins differently: 8 inputs, 8 registered
outputs (a D flip-flop each, fed back into the array), plus clock
and output-enable pins; suddenly one chip is a counter or a state
machine, Chapter 10 in a single package. Registered PALs
are where programmable logic stops being glue and starts being
machines.

PALs were still one-time, fuse-based parts: a mistake was a dead
chip, exactly like PROM. Lattice's **GAL** (generic array logic)
of 1985 swapped fuses for electrically erasable floating-gate
cells — EEPROM technology wearing logic clothes. A GAL16V8 could
be erased in under 100 ms and reprogrammed (100 cycles guaranteed,
20-year retention: honest datasheet numbers, not modern EEPROM
numbers), and its configurable output **macrocells** — an output stage that can be
combinational or registered, either polarity — let one part
emulate a shelf of PAL variants, combinational or registered,
either polarity. For a generation of designers the GAL16V8 was
the chip you reached for instead of a handful of 74-series, and
the first place many met the idea that hardware could be revised
like software.

## CPLD: many PALs and a switchboard

A **CPLD** (complex programmable logic device) is the GAL idea
scaled: multiple PAL-like blocks of macrocells joined by a
central programmable interconnect. Altera's MAX 5000 family
arrived in 1988 (EPROM-based, some in windowed packages, a lovely
fossil); MAX 7000 came in EPROM and EEPROM versions, with
in-system programming arriving on the 7000S in 1996; Xilinx's
flash-based XC9500 was announced in 1995.

Two properties define the CPLD niche:

- **Nonvolatile configuration.** The circuit is stored in
  floating gates on the chip. Power on, and it simply *is* the
  circuit — instant-on, no boot sequence, no external memory.
- **Predictable timing.** The global interconnect means pin-to-pin
  delay is roughly the same whatever path you use. For glue logic
  and state machines, that predictability is worth more than raw
  capacity.

Capacity is the limit: macrocells typically number in the tens
to hundreds (the largest later families stretch well past that,
and small soft CPUs — processors built out of the programmable
logic itself, not fixed silicon — in big CPLDs are a known
stunt). A CPLD replaces a board of 74-series beautifully. A CPU
is not the point.

## FPGA: the lookup table and the sea of routing

Ross Freeman co-founded Xilinx in 1984 and introduced the XC2064
in November 1985: 64 configurable logic blocks in an 8 × 8 array,
about a thousand gates' worth of logic, 85,000 transistors. It is
generally regarded as the first commercial **FPGA** —
field-programmable gate array. Each block held two 3-input
**lookup tables** (combinable, for many functions, into a 4-input
function) and a flip-flop.

The lookup table, LUT, is the PROM insight come home. A 4-input
LUT is 16 SRAM cells and a 16-to-1 mux: the inputs form an
address, the stored bit at that address is the output. It does
not implement your function with gates; it stores your truth
table and reads it. *Any* function of four variables fits, by
construction. Modern parts use 4- or 6-input LUTs — a 6-input LUT
is a 64-bit truth table — paired with flip-flops so sequential
logic (Chapter 10) is native, not an afterthought.

![FPGA fabric](../images/ch16-pld-fpga-fabric.svg)

Around the LUTs sits the real invention: **programmable
routing**. Channels of wire with programmable switches at the
crossings, so a block's output can reach most others' inputs —
routing is generous, not infinite, and congestion is real.
Most of an FPGA's silicon is routing and configuration, not
logic; you are buying a city grid and deciding where the roads
go. That is also why FPGAs are slower and hungrier than a custom
chip doing the same job — generality has a price, and the price
is transistors.

Configuration storage splits the family:

- **SRAM-configured** (Xilinx/AMD, Intel/Altera mainstream,
  Lattice ECP5): configuration lives in SRAM cells, vanishes at
  power-off, reloads from external flash at every boot.
  Reconfigurable without wear, but needs a boot memory and a
  moment to load.
- **Flash-configured** (Microchip/Microsemi ProASIC, IGLOO,
  PolarFire; Intel MAX 10 hybrid): nonvolatile, instant-on, no
  external memory, limited reconfiguration cycles. The CPLD's
  virtues at FPGA scale.
- **Antifuse** (Actel, from 1988): programming *creates* a
  permanent connection through an insulator — the fuse story run
  backwards. One-time, instant-on, radiation-tolerant; satellites
  approve.

And because some things are wasteful in LUTs, modern FPGAs carry
**hard blocks**: block RAM (dedicated SRAM for memories), DSP
slices — hard-wired digital-signal-processing blocks, fast
multiply-and-add — PLLs and clock managers, high-speed serial
transceivers, sometimes whole ARM processor systems. Recognition
only, for now: when a datasheet brags about DSP slices, it means
"we cast the multipliers in stone so your LUTs don't have to be."

## Why an FPGA: your own CPU

Chapter 15 ended with RISC-V introduced and a promise. Here is
the reason, stated plainly: **an FPGA lets you implement your own
custom CPU architecture.** Not emulate one, not run one as
software — build the datapath, the control, the register file,
the instruction set you designed, as circuitry, and watch it
execute. The five pieces stop being a diagram.

That is the honest dividing line. A microcontroller is a CPU
someone else designed, running your program. An FPGA is your
circuit, whatever it is: a CPU, a video generator with timing that would
strangle a microcontroller, forty parallel counters, a bus interface
for a standard that died in 1987. If you can describe it as logic
and state, it fits or it doesn't — and "doesn't fit" is a
capacity question, not a permission question.

The appendix dream — a RISC-V computer in an FPGA with monitor,
keyboard, speaker and SD card, a Sinclair/TRS-80/Commodore-class
machine built from this book's chapters — is exactly this
argument with peripherals attached. Next chapter puts a real
board on the bench and blinks the LED. The computer comes when
it comes.

## HDL: describing hardware is not programming

You do not draw a million LUTs. You describe the circuit in a
**hardware description language**, and tools translate.

- **Verilog** (Gateway Design Automation, developed 1983–84,
  IEEE 1364 in 1995): C-flavoured syntax, born for simulation.
- **VHDL** (US Department of Defense VHSIC programme, IEEE 1076
  in 1987): Ada-flavoured, verbose, explicit. The syntax is a
  personality test; the hardware does not care.

Both languages lead double lives, and confusing them is the
classic beginner wound:

- **Simulation**: the HDL is a model. Time advances, signals
  wiggle, testbenches poke inputs and check outputs, file I/O and
  delays are allowed. Nothing is built.
- **Synthesis**: a tool (Synopsys Design Compiler, 1987, was the
  early landmark) translates a restricted, hardware-shaped subset
  — register-transfer level, RTL: registers and the logic between
  them — into LUTs and flip-flops. Separate place-and-route tools
  then assign physical locations, wire the routing, and emit the
  bitstream. Synthesis decides *what*; place-and-route decides
  *where*.

The sentence to keep: **HDL is not software.** A software program
is a sequence of instructions executed in order. An HDL
description is a circuit that exists all at once; every `always` block (Verilog) or `process` (VHDL) is hardware
operating in parallel, forever. Writing
Verilog as if it were C produces circuits that are enormous,
slow, or simply not circuits at all — the synthesiser will tell
you, eventually, in its own dialect of error message.

## Timing and constraints: recognition

Software has no geography; hardware does. A signal crossing the
FPGA takes time, and at 100 MHz a clock period is 10 ns of
budget for logic *plus* routing. So FPGA work carries two extra
disciplines, named here so the words are familiar next chapter:

- **Constraints**: you tell the tools which physical pin is which
  signal, what clock frequency you intend, which paths are
  allowed to be slow. Unconstrained, the tools guess, and their
  guesses are legal but rarely what you wanted.
- **Timing closure**: the tools report whether every path meets
  its clock budget. Failing timing does not mean the circuit is
  wrong; it means it is wrong *at that speed*, which on the bench
  looks like intermittent, temperature-dependent madness — the
  worst kind.

Chapter 10's setup and hold times never went away. In an FPGA
they are simply checked by software, millions of paths at a time,
instead of by you with a datasheet and a pencil.

## Paper build 1: program a PAL by hand

Function: a three-input majority voter — output 1 when at least
two of A, B, C are 1. Chapter 8's pipeline gives
`M = A·B + B·C + A·C`, which is the figure earlier in this
chapter.

1. Draw the plane: six columns (A, A′, B, B′, C, C′), three rows.
2. Mark × where each term keeps a column: row 1 keeps A and B;
   row 2 keeps B and C; row 3 keeps A and C. Every other crossing
   is a blown fuse.
3. Check the row you did *not* need: no row keeps a complemented
   input, because majority never rewards a 0. If your function
   had been "exactly one input high", complements would appear.
4. Count the cost: 6 kept fuses, 12 blown. On a real PAL16L8 the
   output would be active-low, so you would program the
   complement function or accept inverted sense — read the part
   number before the truth table.

Extension: do the same for a full adder's sum and carry
(Chapter 8). Sum needs four product terms; carry needs three.
Two outputs, seven rows — one bit-slice of addition in a PAL
(the 74HC283 does four bits with carry lookahead; four slices
and the lookahead are your problem). A hint of why PALs ate the
glue-logic world.

## Paper build 2: fill a lookup table

A 4-input LUT stores 16 bits. Program it as a 4-input majority
variant: output 1 when at least three of A, B, C, D are 1.

1. List addresses 0000 to 1111 (A most significant). The stored
   bit is 1 exactly for 0111, 1011, 1101, 1110 and 1111.
2. Write the 16 bits in address order: `0000 0001 0001 0111`
   grouped by four — check yours against that.
3. Now the insight: change the function to XOR of all four
   inputs. Nothing rewires. You rewrite 16 bits. The LUT does not
   know or care which function it is; the truth table *is* the
   circuit.

That last sentence is the FPGA in miniature, and the PROM of
1970 saw it first.

## Gotchas

- **OTP means OTP.** Fused PROMs, PALs and antifuse FPGAs do not
  forgive. The GAL/FPGA habit of "just recompile" is younger than
  the parts that taught designers to check twice.
- **Erase-to-1, program-to-0** is the floating-gate convention.
  Code that assumes erased memory reads 0x00 will meet 0xFF and
  have a confusing afternoon.
- **SRAM FPGAs are blank at power-up** until configuration loads.
  Outputs during that window are whatever the board design says
  they are; design for it, especially if something can move.
- **HDL that simulates is not HDL that synthesises.** Delays,
  file I/O and testbench constructs are model-only. If the
  synthesiser ignores or rejects a construct, it is telling you
  the truth about hardware.
- **Fitting is not timing.** A design can fit in the device and
  still fail its clock. Read the timing report; it is Chapter
  10's discipline at industrial scale.
- **Endurance is finite** wherever floating gates store the
  decision: flash blocks, EEPROM bytes, GAL cycles. Design
  update rates accordingly.

## Summary

- Programmable logic moves the design decision later: factory,
  bench, field, every power-up.
- Fused-link PROM (1970) made the truth table a chip you
  programmed yourself, once, by blowing tiny fuses.
- EPROM (Frohman, 1971) trapped electrons on a floating gate
  over a 3.2 eV barrier; 4.9 eV UV photons gave them the energy
  to leave.
- EEPROM and flash tunnel electrically instead; byte erase for
  settings, block erase for storage, NOR for code, NAND for
  density.
- PAL (1978) cast sum-of-products in silicon with a fixed OR
  plane; GAL (1985) made it erasable; CPLD scaled it with
  macrocells and instant-on configuration.
- FPGA (Freeman, 1985) is lookup tables — stored truth tables —
  in programmable routing, plus hard blocks for what LUTs do
  badly.
- Why an FPGA: implement your own CPU architecture, your circuit
  exactly, with no factory's permission.
- HDL describes circuits, not sequences; simulation models,
  synthesis builds, constraints and timing closure keep it
  honest.

## Extensions

- Find a die photo of an EPROM and locate the window, the array,
  and the sense amplifiers, which turn a cell's faint signal
  into a solid logic level. The quartz lid makes it the most
  photogenic chip in this book.
- Look up the GAL16V8 datasheet's macrocell diagram and map it
  onto the PAL figure: same plane, configurable output.
- Read Ken Shirriff's reverse-engineering of the XC2064 and count
  how much of the die is routing. Then reconsider what you are
  buying in a modern FPGA.

## References

- Computer History Museum, "1971: Reusable semiconductor ROM
  introduced" — PROM and EPROM introduction dates.
- IEEE Spectrum, "Chip Hall of Fame" entries on the EPROM, NAND
  flash and the Xilinx XC2064 FPGA; IEEE Milestone material on
  the first FPGA.
- Signetics 82S100 datasheet — FPLA structure, product terms and
  power; Lattice GAL16V8 datasheet — erase time, endurance and
  retention figures.
- EE Journal, "How the FPGA Came to Be" series — PAL, Actel
  antifuse and FPGA history.
- Chapter 1 references for band gap and photon energy; Chapter 8
  for sum of products; Chapter 15 for the CPU this chapter
  promises to let you build.
