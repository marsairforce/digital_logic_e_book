# Appendix H — A RISC-V computer on an FPGA

Every chapter of this book has been walking toward one machine.
Chapter 1 made a switch, Chapter 2 a gate, Chapter 10 memory,
Chapter 15 a CPU, Chapters 16 and 17 put logic in FPGA fabric, and
Chapter 21 showed the buses that tie a computer to its world.
This appendix assembles them: a small home computer, in the
spirit of the Sinclair, TRS-80 and Commodore machines — display,
keyboard, speaker, removable storage, and a prompt that waits
for you — built from a RISC-V **soft core** (a CPU described in
Verilog and synthesised into FPGA fabric, Chapter 16) on the
Chapter 17 board.

Honest scope first, because it shapes everything below: this is
an architecture and a roadmap, not build instructions. A full
treatment — every peripheral's Verilog, the boot code, the
monitor program — is almost its own book, and pretending
otherwise would cheat both. What an appendix can do is show the
whole machine at once, name every piece, give the order to
build them in, and prove the budget fits. A reader who finishes
it knows exactly what they would be signing up for, and where
each part was already taught.

![System blocks: RV32I core, boot ROM and SDRAM on address/data/control buses to VGA text, UART, PS/2, SPI microSD and PWM audio, then to display, terminal, keyboard, card and speaker](../images/app-h-riscv-system.svg)

## The machine, piece by piece

Count the pieces, as Chapter 15 taught: a CPU, memory, and
peripherals on a bus, with control deciding who talks. Here is
each one, and the chapter that covered it where the book did;
the genuinely new pieces are SDRAM, VGA timing, PS/2 and FatFs.

**The CPU** is a soft core implementing **RV32I**, the base
32-bit integer instruction set from Chapter 15: 32 registers,
load/store architecture, no multiply or divide unless the
optional M extension is added. That subset is a feature. The
compiler emits it, the core is small, and anything missing —
multiplication, floating point — is a library routine, exactly
as it was on the 8-bit machines this one honours.

**Memory** comes in three kinds, and the distinction matters.
Block RAM inside the FPGA (594 Kbit on the EP4CE22, Chapter 17)
holds a 16 KB boot ROM and 16 KB of fast RAM; it is initialised from the
bitstream, so the machine wakes up already knowing its first
instructions. The DE0-Nano's onboard 32 MB SDRAM is the main
memory — five hundred times a Commodore 64's 64 KB, and the
hardest peripheral in the machine to drive, because SDRAM has
refresh, banks and a timing protocol instead of simple
address-and-data pins. The EPCS serial configuration flash (EPCS16 on early boards,
EPCS64 on later ones — check the board revision) holds
the FPGA configuration itself; the computer exists because that
chip remembers the bitstream while the power is off.

**Peripherals** are memory-mapped (Chapter 15): each is a small
hardware block decoded at an address, and software talks to it
with ordinary loads and stores. A UART for the console, a VGA
text generator for the screen, a PS/2 receiver for the
keyboard, an SPI master for the microSD card, a PWM output for
sound, plus a timer and the board's LEDs and switches as GPIO
(general-purpose input/output pins).
None of these is large. Together they are the difference
between a CPU and a computer.

![Memory map: boot ROM 16 KB at 0x00000000, fast RAM 16 KB at 0x00010000, peripherals at 0x40000000, SDRAM 32 MB at 0x80000000](../images/app-h-riscv-memory-map.svg)

The addresses in the figure are a design choice, not a
standard — that is the point. Whoever builds this machine
*decides* where RAM lives, and the one rule is that the
hardware address decoder and the software linker script must
agree. The linker script is a text file telling the compiler
where code, data and stack go; it is the contract between the
two halves of the project, and most early bring-up bugs are
that contract being broken in one direction or the other.

## Choosing a core

Three open cores cover the design space, and recognising them
is most of what this appendix asks.

| Core | Character | Published size (configurations differ; not like-for-like) |
| --- | --- | --- |
| PicoRV32 | Size-optimised RV32IMC, plain Verilog, multi-cycle | 750–2000 LUTs on Xilinx 7-series |
| VexRiscv | Configurable pipelined RV32I with optional M, A, F, C, written in SpinalHDL (Scala generating Verilog) | ~500 LUTs small config, ~1900 full, Artix-7 |
| SERV | Bit-serial RV32I: computes one bit at a time | 198 LUTs iCE40, 239 Cyclone 10 LP |

**PicoRV32** is the natural first choice here: one Verilog file,
a simple native memory interface (address, data, valid, ready —
a valid/ready handshake: the core presents an address and
waits until memory says the data is ready), optional multiply and
compressed instructions, and a published size that is a
rounding error in 22,320 logic elements. Its cost is speed:
about four clock cycles per instruction with one-cycle memory,
because it trades cycles for area. At a 50 MHz board clock that
is about 12.5 million instructions a second; without the
look-ahead interface, or waiting on SDRAM, plan nearer ten
million or less.

**VexRiscv** is the performance option: a real pipeline, caches
if wanted, privilege modes, the works — at the price of a
Scala-based generator toolchain between the reader and the
Verilog. **SERV** is the beautiful extreme: a bit-serial CPU
(Chapter 10's shift registers, applied to the CPU itself) that fits in a few hundred LUTs and runs correspondingly
slowly. For a machine whose charm is that you can read all of
it, SERV's documentation-first design is worth knowing about
even if PicoRV32 does the work.

## The peripherals, honestly

**UART console first.** Before any screen exists, the machine
needs a voice, and Chapter 14's UART is it: two pins, a
3.3 V TTL USB-serial adapter (TX and RX crossed, grounds
common — not RS-232 levels, not a 5 V adapter; Chapter 17's
GPIO is not 5 V tolerant), a terminal program, and `hello, world`
proves the core, the ROM, the bus and the compiler in one line
of text. Every later stage debugs through this port. Skipping
it to build the screen first is the classic way to own a black
rectangle and no information.

**VGA text mode** is the home-computer screen done the
home-computer way. Not a framebuffer of pixels — a character
RAM of 80 × 30 cells, each cell a character code plus colours,
and a font ROM of 8 × 16 glyphs; hardware scans it out at the
640 × 480, 60 Hz VGA timing (25.175 MHz pixel clock nominal;
a PLL — phase-locked loop, Chapter 5 — dividing the board's
50 MHz to 25 MHz gives 59.52 Hz, widely accepted but not the
standard timing, so check the actual PLL setting and monitor) and the CPU writes text by storing
bytes. Character RAM is 80 × 30 cells × 2 bytes = 4.8 KB and the
font 256 glyphs × 16 rows × 1 byte = 4 KB. Colour comes from a resistor DAC (Chapter 18's
R-2R idea, a few resistors per channel into the VGA connector's
75 Ω inputs) on GPIO pins. HDMI is the recognition-grade
alternative: it needs TMDS (transition-minimised differential signalling)
serialisation at ten times the pixel
clock (Chapter 21), which this FPGA generation does with
difficulty and no dedicated transceivers. VGA first — but check the actual monitor: many current
displays are HDMI/DisplayPort-only, and a native PS/2 keyboard
is likewise no longer a given (passive USB adapters only work
with dual-protocol keyboards).

**Keyboard: PS/2, not USB.** A PS/2 keyboard speaks a simple
synchronous protocol (clock and data, open-collector with
pull-ups, plus +5 V and ground — level-shift both signals for
the FPGA's 3.3 V pins, Chapter 7, bidirectionally if the host
sends commands) and a receiver is a shift register, framing
and parity checks, and a scancode table (make/break codes,
`E0` prefixes, synchronising the keyboard's clock into the
FPGA's clock domain). A USB
keyboard needs a USB host controller and protocol stack, which
is a substantial project hiding inside one peripheral (a USB
host-controller chip is the other route). The 8-bit machines had the keyboard wired to the
board; PS/2 is the closest honest equivalent.

**microSD over SPI** is the disk drive. SD cards support an SPI
mode (Chapter 14) at 3.3 V — power a raw socket from regulated
3.3 V with pull-ups, beware breakout boards with 5 V regulators
and level shifters, and initialise slowly before raising the
clock. The filesystem is software: FatFs, a small FAT
filesystem library written for exactly this class of machine,
turns sector reads into `f_open(&file, "GAME.BIN", FA_READ)` —
after an `f_mount` call and a small disk-I/O layer the reader
writes over the SPI master.
The hardware is one SPI master; the intelligence is all in the
boot ROM.

**Sound** is Chapter 18's PWM DAC: a timer toggling a pin, an
RC low-pass filter, and the small amplifier from Chapter 4
driving a speaker. One voice, square waves and sampled beeps —
which is to say, exactly the soundtrack this class of machine
is remembered by.

One safety rule covers every wire in this section: FPGA-side
signals are 3.3 V unless level-shifted, grounds are common
between board and peripheral, and the VGA resistor DAC is
designed for 0.7 V into the monitor's 75 Ω within the FPGA
pin's current limit (Chapter 7's discipline, Chapter 20's
virtue). Nothing here is mains; everything here can still kill
a pin if wired at the wrong voltage.

## Software: boot ROM, toolchain, monitor

The software stack has three layers. At the bottom, the **boot
ROM**: a few hundred lines that set the stack pointer, clear
memory, print a banner on the UART, initialise the SD card,
and load a program. It lives in block RAM, initialised from
the bitstream, so it is recoverable: reprogram the FPGA over
USB-Blaster and the machine is new again. The monitor and any
BASIC live on the microSD card and are loaded by this ROM,
which is what keeps the ROM small.

The **toolchain** is the free RISC-V GNU toolchain: GCC and
binutils cross-compiling on a desktop (bare-metal ELF target;
`-march=rv32imc -mabi=ilp32` matches a PicoRV32 with multiply
and compressed instructions enabled — the flags and the core
configuration must name the same subset), a linker script placing code
in the memory map above, a small startup file, and `objcopy`
turning the result into a binary — with a fixed load address
or a small header, since a raw binary alone does not say where
it belongs or where execution starts. It passes
Chapter 17's toolchain rule — free, no licence, runs on Linux —
and the same compiler that builds the boot ROM builds user
programs.

At the top, the **monitor**: the READY prompt. The honest
version is a small command interpreter — list files, load,
run, examine memory — and the nostalgic version is a BASIC
interpreter, which is a well-understood few thousand lines and
the single most satisfying program this machine could run.
Either way, this layer is where the computer stops being a
demonstration and starts being *yours*: the machine boots,
waits, and does what you type.

## The budget

Does it fit? Order-of-magnitude estimates, labelled as such —
nobody has synthesised this exact machine for this appendix,
and the numbers below are planning figures from the published
core sizes and the smallness of the peripherals, not a fitter
report.

| Block | Rough logic elements |
| --- | --- |
| PicoRV32-class core | 1,500–3,000 |
| VGA text generator | ~500 |
| UART, PS/2, SPI, PWM, timer, GPIO | a few hundred total |
| SDRAM controller | 500–1,000 |
| Bus decode and glue | a few hundred |
| **Total** | **order of 5,000 of 22,320** |

Block RAM is the tighter budget: 16 KB boot ROM, 16 KB fast
RAM, 4.8 KB character RAM and 4 KB font total about 41 KB,
roughly half of the 74 KB that 594 Kbit represents. Sizing
these deliberately — not discovering them at fit time — is
part of the design. The
conclusion is the interesting part — the home computer uses
roughly a quarter of a modest FPGA. Note the published core
sizes are LUT counts on other architectures; a Cyclone IV
logic element is a 4-input LUT, so these are planning
allowances until a Quartus fit says otherwise. The rest is room to grow:
a framebuffer, sprites, a second core, the multiply extension,
sound channels. The 8-bit machines were defined by scarcity;
this one is defined by abundance, and the design discipline is
choosing what *not* to add.

## The roadmap

![Roadmap: 1 UART, 2 VGA text, 3 keyboard, 4 SDRAM, 5 microSD and monitor, 6 sound and graphics](../images/app-h-riscv-roadmap.svg)

Build it in stages, each a working computer:

1. **UART.** Core, boot ROM, block-RAM stack and data, hello
   world on a terminal. The compiler, linker script and bus
   all get proven here.
2. **VGA text.** The machine gets its own screen; the console
   moves to it, UART stays as the debug port.
3. **Keyboard.** PS/2 in, echo to screen. Now it feels like a
   home computer, because you are typing at it.
4. **SDRAM.** The controller: refresh, timing, and arbitration
   between CPU and video. The hardest peripheral, given its
   own stage instead of hiding inside another.
5. **microSD and monitor.** SPI and FatFs load programs from
   files; commands first, then BASIC if the appetite is there.
   The READY prompt.
6. **Sound and graphics.** PWM audio, then pixels: a
   framebuffer in SDRAM (with the arbitration stage 4 built),
   sprites (hardware-drawn moving shapes) if the 1980s call.

The order is the lesson. Console before screen, because you
debug through it. Screen before storage, because you read
errors on it. SDRAM before storage, because loading programs needs
somewhere to put them; storage before language, because a
language with nowhere to save is a toy. Each stage boots on its own, so
stopping anywhere still leaves a computer — which, given how
projects actually go, may be the most important property in
this appendix.

## What this machine teaches

A Sinclair or a Commodore was a CPU, a handful of support
chips, and ROM software, and its owner could, in principle,
understand all of it. That property — a whole computer inside
one head — is what disappeared, and what this machine restores.
Every block in the diagram is a chapter of this book. The
transistors are Chapter 1, the gates Chapter 2, the counters
in the VGA timing Chapter 10, the CPU Chapter 15, the fabric
Chapter 16, the board Chapter 17, the DAC Chapter 18, the
signal integrity Chapter 19, the board it might one day live
on Chapter 20, and the connectors Chapter 21.

That is the real finish line of the book: not a machine you
buy, but one where nothing is magic, because you met every
piece on the way up.

## References

- PicoRV32, YosysHQ — size-optimised RV32IMC core, ISC licence:
  <https://github.com/cliffordwolf/picorv32>
- SERV, Olof Kindgren — bit-serial RV32I core, ISC licence:
  <https://github.com/olofk/serv>
- VexRiscv, SpinalHDL — configurable pipelined core, MIT licence:
  <https://github.com/SpinalHDL/VexRiscv>
- Terasic DE0-Nano — EP4CE22, 32 MB SDRAM, EPCS flash, GPIO headers:
  <https://www.terasic.com.tw/cgi-bin/page/archive.pl?Language=English&CategoryNo=165&No=593&PartNo=2>
- RISC-V GNU toolchain — GCC/binutils cross-compiler:
  <https://github.com/riscv-collab/riscv-gnu-toolchain>
- FatFs — generic FAT filesystem module for small embedded systems:
  <http://elm-chan.org/fsw/ff/doc/appnote.html>
