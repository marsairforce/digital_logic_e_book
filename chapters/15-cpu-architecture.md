# Chapter 15 — Central processing units and computer architecture

Status: draft

## Purpose

Chapter 14 put a microcontroller in your hands and asked you to use
its CPU. This chapter opens the CPU up. The good news is that you
have already built most of it: the ALU of Chapter 8, the registers
and counters of Chapter 10, the clock discipline of Chapter 11, the
memory idea behind every latch. A central processing unit is those
parts arranged in a loop with one extra ingredient — a stored
program telling the arrangement what to do next.

That loop is the whole secret. Fetch an instruction from memory,
decode it, execute it, repeat. Everything else in this chapter —
registers, addressing modes, stacks, interrupts, RISC versus CISC,
RISC-V — is detail hung on that loop. By the end you will be able to
hand-execute a small program on paper, read an instruction-set
summary without flinching, and understand what the FPGA chapters
that follow are really offering: the chance to build this loop
yourself, in fabric, to your own design.

## Prerequisites

- Chapter 8: adders and the ALU, including the 74181
- Chapter 10: registers and counters
- Chapter 14: you have programmed a CPU; now we dissect one
- Binary and hexadecimal fluency from the early chapters

## You will need

- Paper and pencil. This is a paper chapter; the bench work is
  tracing, and it is real work.
- Optional: the Chapter 8 ALU build, if you still have it wired, to
  stare at while reading.
- Optional: any RISC-V simulator you like, for the extension. No
  purchases are required for this chapter.

## From ALU to CPU: what is missing?

Chapter 8's ALU takes two operands and a menu selection, and
produces a result and flags. It has no memory of what it did last,
no idea what to do next, and no way to be told a sequence. A
processor is five pieces, and the ALU is only the first of them:

1. **The ALU** — Chapter 8's arithmetic and logic, the piece that
   does the actual computing.
2. **Registers** — a small, fast bank of storage cells (Chapter 10
   flip-flops, organised) holding operands and results close to the
   ALU. The bank is the **register file**.
3. **A program counter (PC)** — a counter (Chapter 10 again) holding
   the address of the next instruction. Mostly it counts; branches
   load it with a new value.
4. **Control** — circuitry that reads the instruction word (held in
   the **instruction register**, IR) and splits it into fields: the
   **opcode**, which says which operation to perform, and the
   operand fields, which say which registers or values it acts
   on. Control then sequences the other four pieces through the
   steps, one clock edge at a time.
5. **Memory and a bus** — somewhere for instructions and data to
   live, and wires to fetch and store them.

![CPU datapath and control](../images/ch15-cpu-datapath.svg)

The wires are colour-coded by bus, a convention this book keeps:
cyan for the address bus, green for the data bus, orange for the
control bus. The legend in the figure names them, so a
black-and-white print still reads.

The split in the diagram is the oldest organising idea in computer
architecture: **datapath** versus **control**. The datapath is the
plumbing — registers, ALU, muxes, buses — that data flows through.
Control is the foreman: it looks at the instruction and the flags
and tells every mux and enable what to do this cycle. When people
say a CPU design is elegant or baroque, they are usually talking
about how much work control has to do.

Two historical pointers, both already in this book's bibliography.
The Apollo Guidance Computer (Chapter 6's RTL story) ran its whole
mission on a datapath built from NOR gates, its fixed program woven
into rope memory. The 74181 (Chapter 8) let a generation of
minicomputers buy the ALU as a 4-bit slice — four to a 16-bit
machine — and spend their design effort on control. Both machines
were built from gates you have met in this book. That is the point.

### Hardwired control versus microcode

Control itself comes in two flavours. **Hardwired control** is
combinational logic and a state machine — a counter-like circuit
that steps through a fixed sequence of states, Chapter 10 style —
wired to produce the right signals for each opcode: fast, and
painful to change. **Microcoded control** stores the sequence as a
tiny program in read-only memory (ROM): each machine instruction
runs a fixed sequence of **microinstructions**. Often slower, but
a complex instruction
set becomes a programming problem instead of a wiring problem, and
bugs can be fixed by changing ROM contents where the ROM is
changeable (mask ROM was not field-fixable). The great CISC
machines of the 1970s — VAX, System/360 class — were microcoded; the RISC reaction of the 1980s was largely
"make the instruction set simple enough for hardwired control, and
spend the transistors elsewhere." Keep that sentence; it explains
half of this chapter.

## The instruction cycle

![Fetch, decode, execute](../images/ch15-cpu-instruction-cycle.svg)

Every CPU you will ever meet runs some version of this loop:

- **Fetch.** Put the PC on the address bus, read memory, latch the
  word into the IR, advance the PC to the next instruction.
- **Decode.** Control examines the opcode and operand fields and
  works out what must happen.
- **Execute.** Read registers, run the ALU, or access memory, or
  change the PC (a branch), as the instruction demands.
- **Write back.** If the instruction has a destination register,
  store the result there; on flag machines, instructions that
  define flags update them.

Then fetch again. The boxes are stages, and real machines overlap them: even the
16 MHz ATmega328P (Chapter 14) fetches the next instruction while
executing the current one, so simple instructions retire at
roughly one per clock, while loads, branches and calls take
several. A modern desktop core does it
several instructions wide, out of order, billions of times a second.
The loop is the same. The engineering is in how much overlap and
speculation you dare to add — see the pipelining box below.

### Registers and flags

Registers are the CPU's workbench: few, fast, named in every
instruction. How many and how wide is an architectural fingerprint.
The 6502 of the Commodore era had essentially one accumulator
(the main working register, where results land), two index
registers, a stack pointer and a status register — and
used a page of fast memory, the zero page, as a substitute register
file. Programmers felt every one of those limits.
RISC-V's base integer set has 32 registers, `x0` to `x31`, each
32 bits wide in RV32I — and `x0` is hardwired to zero, a small
brilliance: "move", "clear", and "compare against zero" all become
ordinary arithmetic with `x0` as an operand.

**Flags** are one-bit memories of the last ALU result: zero (result
was zero), carry (unsigned overflow out of the top bit), sign (top
bit set), overflow (signed result out of range). Conditional
branches are flag tests: "branch if zero" is how loops know when to
stop. RISC-V, characteristically, has no flags at all — its branch
instructions compare two registers directly. One less piece of
hidden state, one less thing for control to track — and one less
for compilers, the programs that translate human-written code
into machine instructions, to keep in their heads.
Reasonable people built both kinds for fifty years; the argument
itself is the lesson.

### Addressing modes: where operands live

An instruction must say where its operands are. The menu of ways to
say it is the **addressing modes**, and it is where instruction sets
show their personality:

| Mode | Meaning | Example feel |
| --- | --- | --- |
| Register | operand is in a register | `add x5, x6, x7` |
| Immediate | operand is in the instruction | `addi x5, x6, 100` |
| Base + offset | operand is in memory at register + offset | `lw x5, 8(x6)` |
| PC-relative | target is PC + offset (branches) | `beq x5, x6, loop` |
| Indexed / scaled | base + index × size (array access) | x86 and ARM favourites |
| Memory-to-memory | both operands in memory | some CISC machines |

RISC-V keeps the menu short: arithmetic is register-to-register or
register-plus-immediate, and only explicit load/store instructions
touch memory. This **load/store architecture** is the RISC creed in
one line. CISC machines let arithmetic instructions reach into
memory directly, which makes assembly code denser and control
hardware much more complicated. Neither is "right"; they are
different allocations of complexity between hardware and compiler.

### The memory map and the bus cycle

The CPU sees memory as a numbered street of addresses — the
**memory map**. RAM lives at some addresses, ROM at others, and
memory-mapped peripherals (Chapter 14's GPIO and timer registers)
at others again: writing to an address flips a pin. Every fetch,
load and store is a **bus cycle**: address out, control signals
saying read or write, data back or forth, all timed against the
clock. Chapter 14's I²C and SPI buses were this same
idea at board level; inside the CPU it is the same idea at cycle
level. The buses capstone chapter will close that loop properly.

### Harvard versus von Neumann

Chapter 14 promised this argument. In a **von Neumann** machine,
instructions and data share one memory and one address space — the
programmer's model RISC-V presents, and the reason a program can, in
principle, modify itself. In a **Harvard** machine they live in
separate memories with separate buses: the ATmega executes from
flash and keeps variables in SRAM, and no instruction can fetch a
variable as code or store into the program. Harvard is why the
ATmega can fetch an instruction and access data in the same cycle,
and why its constants in flash need special instructions to read.
Modern desktop cores are von Neumann to the programmer and
modified-Harvard underneath, with separate instruction and data
caches feeding one memory — the cache box below cashes that in.

## The stack, subroutines, and interrupts

A program that cannot call a subroutine is a program that repeats
itself. Calling needs one piece of bookkeeping: remember where to
come back to. The universal solution is the **stack** — a region of
memory used last-in-first-out, with a **stack pointer (SP)** register
marking its top.

![The stack](../images/ch15-cpu-stack.svg)

How the return address is saved splits architectures. Some
machines push it in hardware — the ATmega, x86, the 6502. RISC-V
and ARM instead leave it in a **link register** (`ra`, x1, in
RISC-V): `jal` jumps and writes the return address there, `ret`
(which is `jalr x0, 0(ra)`) jumps back, and software pushes `ra`
onto the stack only when a nested call would overwrite it. Either
way, registers the caller wants preserved are pushed by convention. Nested calls are just more pushes; local variables
live in the frame each call reserves. When Chapter 14's firmware
called a function, this is what happened, whether the compiler
showed you or not. Stack overflow — pushes running off the end of
the reserved region — remains one of the classic embedded bugs,
precisely because the mechanism is so simple that, on a
microcontroller, typically nothing checks it for you. (Bigger
systems use memory protection to catch it.)

**Interrupts**, which Chapter 14 used from the programmer's side,
are the same machinery with a hardware trigger: an event (timer,
pin change, byte received) forces a call to a handler address, saving enough state that the
interrupted program resumes as if nothing happened. The details
vary: the ATmega pushes the PC and leaves the status register to
software; RISC-V saves the PC in a special register (`mepc`) and
pushes nothing, leaving the handler to save what it uses. The CPU
finishes the current instruction, saves state, jumps to the
handler — vectors to it, in the jargon — and the handler's return
restores everything. A CPU without interrupts
must poll; a CPU with them can sleep until the world needs it —
which is why Chapter 14's sleep modes and interrupt section were
really one subject.

## CISC versus RISC: two philosophies

By the late 1970s, instruction sets had grown enormous: hundreds of
instructions, many addressing modes, single instructions that copied
blocks of memory or evaluated polynomials. This was **CISC** —
complex instruction set computer — and it made sense when memory was
expensive (dense code saved bytes) and compilers were primitive (let
hardware do the hard parts). Microcode made it implementable. The
6502 and Z80 in home computers were modest, hardwired CISC — simple
control is partly why they were cheap; the VAX was the cathedral; x86 is the survivor, still carrying 1978's decisions in
every laptop, translated on the fly by hardware into simpler
internal operations.

The **RISC** reaction — reduced instruction set computer — argued
from measurements: compilers used a small subset of instructions
overwhelmingly, so make those few instructions simple, fixed-length,
register-based, and fast, and let the compiler compose the rest.
ARM is RISC's great commercial success, now in nearly every phone.

Neither label describes a modern chip cleanly — x86 cores decode
CISC into RISC-like micro-operations; ARM and RISC-V have grown
extensions for vectors, crypto and virtualisation. Treat CISC/RISC
as design philosophies, not tribes: where do you spend complexity,
in the instruction encoding, the control hardware, or the compiler?

## A short family tree: how we got here

RISC-V did not fall from the sky in 2010. It is the fifth
generation of one university's RISC line, and every choice in it is
an answer to something an earlier family got right, got wrong, or
got trapped by. The short version:

![A short CPU family tree](../images/ch15-cpu-family-tree.svg)

**Where does the program live? (1944–45).** Harvard's Mark I read
its instructions from paper tape, separate from its data — the
namesake of the Harvard split you met above — though a modern
Harvard machine still stores its program, just in its own memory. The 1945 EDVAC report
associated with John von Neumann described the stored-program
machine instead: instructions in the same memory as data, fetched
by the loop this chapter opened with. Almost everything since is
one of those two answers, or a negotiated peace between them.

**The CPU shrinks onto one chip (1971–74).** Intel's 4004 (1971,
4-bit, built for a calculator), 8008 (1972) and 8080 (1974) put
the ALU, registers, PC and control — four of the five pieces,
memory still outside — on one die; Motorola's 6800 arrived the
same year as the 8080 with a different personality — one supply,
easier system design. The lesson of the era: integration wins.
A CPU you can buy in a 40-pin package, as the 8080 and 6800 were,
beats a better CPU built from boards.

**Cheap enough for home computers (1975–76).** Engineers from the
6800 team left Motorola, joined MOS Technology, and shipped the
6502 in 1975 at a
price that made the Apple II, Commodore and BBC machines possible —
one accumulator, zero page as register file, every transistor
earning its keep. Federico Faggin left Intel, co-founded Zilog, and
the Z80 (1976) ran 8080 software with more registers and
instructions: the microprocessor era's first great lesson in **backward
compatibility**
as a feature. Sinclair, TRS-80 and CP/M machines followed.

**Compatibility becomes destiny (1978–79).** Intel's 8086 (1978)
began the x86 line; its cost-reduced sibling the 8088 went into
the IBM PC, and from then on x86 could never break its own past —
every generation since runs, in principle, 1978's instructions,
however baroque the translation hardware underneath becomes.
Motorola's 68000 (1979) was the elegant rival: 32-bit registers,
a flat address space (24 address lines, 16 MiB, no segments), the heart of the Macintosh, Amiga and early
workstations. It lost the desktop war to the installed base, not
to a better instruction set. Remember that whenever someone
claims the best architecture wins.

**The RISC reaction (1980–87).** At Berkeley, David Patterson's
group built RISC I (1982) from measurements of what compilers
actually used: few instructions, fixed length, load/store only,
hardwired control. At Stanford, John Hennessy's MIPS project
(1981 onward) reached similar conclusions by way of pipelining.
The commercial children followed: MIPS processors, Sun's SPARC
(1987, directly descended from Berkeley RISC), and ARM — designed
at Acorn in Britain, first silicon 1985, in the Archimedes in
1987 — which got real speed out of a tiny die and very low power,
and thereby eventually took the phone.

**Complexity finds new homes (1991–2001, recognition).** The
Apple–IBM–Motorola alliance (1991; first PowerPC chips 1992)
carried RISC into
Macintoshes and game consoles. Intel and HP's Itanium (2001)
tried the opposite bet — let the compiler schedule everything,
in wide instruction bundles — and taught the industry, expensively,
that compilers are not oracles. Both are worth recognising; neither
is this book's path.

**The open clean sheet (2010).** Which brings us to Berkeley
again. RISC-V began in 2010 as a teaching and research ISA with
one radical property: it is an open standard. ARM and x86 are
excellent architectures you may use only under licence, on the
owner's terms; RISC-V you may implement, modify, sell, or build
in an FPGA on your bench, owing nobody. The "V" is simply five —
the fifth Berkeley RISC design — and the design itself is forty
years of the lessons above, distilled: load/store, fixed formats,
no flags, no delay slots, no compatibility with anything except
its own future. That is the how and the why. Now the what.

## RISC-V, introduced properly

**RISC-V** is the clean-sheet RISC design from UC Berkeley (2010),
published as an open standard: anyone may implement it without a
licence. That openness, plus the clean design, is why it is the
architecture this book will build with in the FPGA chapters — you
can implement it, inspect it, and modify it, legally and practically,
in a way no proprietary ISA — instruction set architecture, the
programmer-visible contract of a CPU — allows.

The base integer set, **RV32I**, is small enough to hold in your
head:

- 32 registers, `x0`–`x31`, 32 bits each; `x0` always reads as zero.
- Fixed 32-bit instruction length in the base set, in a handful of
  formats (below). A compressed 16-bit extension exists; recognition
  only for now.
- Load/store architecture: arithmetic touches registers and
  immediates; only `lw`/`sw` and friends touch memory.
- No flags; branches compare registers directly.
- A deliberately small base, privileged architecture (the part
  operating systems use) kept separate, with extensions (multiply,
  floating point, atomics, vectors) added as named modules —
  RV32IM means base plus multiply — rather than by accretion.

![RV32I instruction formats](../images/ch15-cpu-riscv-formats.svg)

Look at the figure the way a hardware designer does. The opcode is
always the low 7 bits. The destination register `rd` and source
registers `rs1`/`rs2` sit in the same bit positions in every format
that has them. Decode can start reading registers before it even
knows exactly which instruction it has. That is not an accident; it
is what "designed for hardware" looks like, and it is why a teaching
RISC-V core fits comfortably in a small FPGA — which is the next
chapters' promise.

A taste of the assembly, adding two numbers and storing the result:

```asm
addi x5, x0, 40      # x5 = 40
addi x6, x0, 2       # x6 = 2
add  x7, x5, x6      # x7 = x5 + x6 = 42
sw   x7, 0(x10)      # memory[x10] = x7
```

Four instructions, each one fetch-decode-execute turn of the loop.

The core of RV32I fits in one table — this is the instruction-set
summary to read without flinching:

| Instruction | Meaning |
| --- | --- |
| `add rd, rs1, rs2` / `sub` | register arithmetic |
| `addi rd, rs1, imm` | add immediate (−2048…2047) |
| `lw rd, offset(rs1)` / `sw rs2, offset(rs1)` | load/store word (address multiple of 4) |
| `beq` / `bne` / `blt rs1, rs2, label` | branch on comparison |
| `jal ra, label` | call: jump, return address into `ra` |
| `jalr x0, 0(ra)` | return (written `ret`) |
| `lui rd, imm` | load upper immediate (build big constants) |

Everything else in the base set is variations on these themes:
logical operations, shifts, byte and halfword loads and stores.
You could hand-trace this on the datapath diagram, and below, you
will.

## Performance honesty: MHz is not speed

Clock rate is the easiest number to print on a box and one of the
least informative. Real performance is roughly:

```text
time = instructions × cycles-per-instruction × cycle-time
```

A CPU can win by executing fewer instructions (better compiler,
richer ISA), fewer cycles per instruction (pipelining, caches), or
shorter cycles (higher MHz) — and lose on any of the three while
advertising the others. The ATmega328P at 16 MHz retiring about an
instruction per cycle and a desktop core at 4 GHz retiring several
per cycle differ by far more than the 250× clock ratio suggests,
and by far less on a task dominated by waiting for memory. When a
datasheet or an advertisement leads with MHz alone, ask the other
two questions.

> **Recognition box — pipelining.** Overlap the instruction cycle
> like an assembly line: fetch the next instruction while decoding
> the current one and executing the previous. Throughput rises
> toward one instruction per cycle (or more, with multiple
> pipelines), at the cost of hazards — branches whose target is not
> known yet, results needed before they are written — and the
> prediction machinery to guess around them. Your FPGA core will
> likely start unpipelined and honest; that is a feature.
>
> **Recognition box — cache and the memory hierarchy.** Registers
> are fastest and scarcest; then L1 cache, L2, main memory, storage
> — each level larger, slower, cheaper per bit. Caches work because
> programs have locality: recently used and nearby addresses are
> likely to be used again. A startling fraction of a modern CPU die
> is cache and prediction, not arithmetic. The ALU you built is a rounding error
> in a modern core, which is either humbling or liberating,
> depending on temperament.

## Paper build: hand-execute a program

No parts required; this is the bench work of architecture.

Take the four-instruction program above, first instruction at
PC = 0, `x10` initially holding address `0x1000`, and trace it in
a table: PC, instruction, registers changed, memory changed, one
row per instruction. (Each instruction is 4 bytes, so the PC
steps 0, 4, 8, 12 — that is the +4 in the cycle figure; the
ATmega counts 16-bit instruction words instead.) Then extend it:
sum 1 to 10 into `x7`, starting from this skeleton —

```asm
addi x5, x0, 1       # counter
addi x6, x0, 11      # stop when counter reaches 11
addi x7, x0, 0       # running total
loop: add  x7, x7, x5
      addi x5, x5, 1
      blt  x5, x6, loop
```

Trace it and check your total: 55. You have just done, slowly and
in pencil, exactly what control hardware does at speed. Notice the
branch: in a pipelined machine the next fetch starts before the
comparison is known, so the machine must guess — that guess, and
its cost when wrong, is the pipelining hazard, met honestly.

**Extension.** Find the Chapter 8 ALU build or its schematic and
sketch, on paper, the additions that turn it into a stored-program
machine: a register file of 74-series latches, a PC from Chapter
10's counters, a ROM holding instructions, and control as a state
machine. Count the chips. That count is why the microprocessor was
invented, and why the FPGA chapters will feel like cheating.

**Extension.** Run the same sum loop in any RISC-V simulator and
single-step it, watching PC and registers. Compare against your
pencil trace. (Skip the `sw` to `0x1000` in a simulator, or point
`x10` at the simulator's data segment first — bare addresses that
are fine on paper may fault there.) Where trace and simulator
disagree, one of you has a bug, and it is instructive either way.

## Gotchas

- **The PC is a register, but a privileged one** — not in the
  register file, not an ALU operand, which is precisely why
  branches, calls, returns and interrupts exist as instructions:
  mechanically, "write a new PC with extra bookkeeping."
- **Flags are hidden state.** On flag machines, an innocent-looking
  instruction between a compare and its branch can destroy the
  comparison. RISC-V's flaglessness is a deliberate cure.
- **Stack direction and frame layout are conventions**, not physics.
  Most stacks grow down; the ABI (application binary interface)
  documents who saves what. Mixing conventions corrupts returns.
- **MHz marketing.** See performance honesty, above.
- **Endianness** — byte order within a word — is arbitrary,
  invisible until two machines exchange data, and then suddenly the
  only thing that matters. The buses chapter will meet it again.

## Summary

- A CPU is Chapter 8's ALU plus registers, a program counter,
  control, and memory, running fetch-decode-execute forever.
- Datapath does, control decides; hardwired versus microcoded is
  where the complexity lives.
- Addressing modes and load/store discipline are an ISA's
  personality; flags are hidden state some designs refuse.
- Stacks make subroutines and interrupts mechanical; the PC is just
  a register with good PR.
- CISC and RISC are allocations of complexity, not tribes. RISC-V
  is the open, clean-sheet RISC this book builds with next.
- Performance is instructions × cycles × cycle-time. MHz alone is
  advertising.

## Extensions

- Read the RV32I chapter of the RISC-V unprivileged specification.
  It is short, precise, and — unusually for a standard — readable.
- Look up the 6502's instruction set and count its registers and
  addressing modes against RV32I. Feel the era difference.
- Find a die photo of a modern CPU and estimate what fraction is
  cache. Then find the ALU. Good luck.

## References

- RISC-V International, *The RISC-V Instruction Set Manual,
  Volume I: Unprivileged Architecture* — the RV32I base and
  instruction formats above.
- Patterson & Hennessy, *Computer Organization and Design* — the
  standard text; the datapath/control and performance material here
  follows its framing. Recognition-level for this book; the RISC-V
  edition matches our direction.
- Computer History Museum, *The Silicon Engine* timeline —
  introduction dates for the 4004/8008/8080 and 6800 generation in
  the family tree.
- Patterson & Ditzel, "The Case for the Reduced Instruction Set
  Computer" (1980), and Waterman & Asanović, *The RISC-V
  Instruction Set Manual* historical notes — the Berkeley RISC
  line from RISC I to RISC-V.
- Appendix D of this book — AGC and 74181 sources for the historical
  pointers.
- Chapter 14 references — ATmega328P datasheet for the
  microcontroller-as-user view this chapter opens up.
