# Chapter 21 — Everything is a bus

Status: draft

## Purpose

Look at the back of any computer, or the side of any
laptop, or inside any machine you own. Every hole in
the case is a **bus**: shared wires plus an agreement
about what the voltages on them mean, when they may
change, and who is allowed to drive. And every bus is
a **standard**: that agreement written down, argued
over by committees, and frozen into a connector shape
you can recognise across a room.

This is the last chapter, and it is a gallery. You have
already built the pieces — gates, registers, clocks,
drivers, differential pairs, termination, length
matching. Now zoom out and read the fossil record.
Every connector in this chapter is a snapshot of the
same pressures: speed, distance, cost, noise, and the
price of a pin. Generations of engineers answered
those pressures, and their answers keep rhyming.

Three through-lines organise everything that follows,
and if you remember nothing else, remember them:

1. **Parallel collapses to serial.** Buses that start
   wide and slow — a wire per bit — tend to end as one or
   a few fast serial lanes, because skew and crosstalk
   (Chapter 19) punish width.
2. **Single-ended gives way to differential.** One wire
   measured against ground becomes a pair measured
   against each other, because noise is common-mode
   and subtraction rejects it.
3. **The clock moves into the data.** A separate clock
   wire is one more thing to skew, so encoding
   guarantees transitions and the receiver recovers
   timing from the stream itself.

A standard is what happens when those three lines meet
a connector budget. Everything is a bus. Everything is
a standard. Let us walk the gallery.

## Prerequisites

- Chapter 14: UART, I2C, SPI — the small buses you
  have already wired
- Chapter 15: datapath, address/data/control buses,
  the colour code this chapter keeps
- Chapter 19: impedance, termination, differential
  signalling, propagation delay
- Chapter 20: differential routing, serpentines,
  reading a real board

## You will need

- Nothing to buy. This is a recognition chapter.
- Optional: a junk drawer. Every reader has one, and
  by the end of this chapter you will be able to name
  everything in it.
- Optional: a multimeter with continuity beep, for the
  bench exercise at the end.

![Bus lifelines on one shared time axis, grouped peripheral, video, storage, network and system: each bar runs from a standard's introduction to its general fade from new equipment, with an arrowhead where it is still in use](../images/ch21-bus-timeline.svg)

Read the lifelines with the right scepticism: a bar's
end is a general fade from new equipment, not a death
certificate. RS-232 and VMEbus still earn their keep in
industrial racks, VGA refuses to leave the server room,
and somewhere a floppy disk is updating an aeroplane.

## The idea: wires plus an agreement

A bus has three parts, and only one of them is copper.
The **physical layer** is voltages, currents, timing
and connector shape. The **protocol** is the agreement:
who talks, who listens, how a transfer starts and ends,
what an error looks like. The **standard** is both of
those, published, so that a device built in one country
can still talk to a host built in another decades
later — when the standard is kept.

That last part is the miracle and the trap. Standards
outlive their reasons. A connector shape can persist
for decades after the electrical design behind it has
been replaced twice — which is why the same USB-C hole
can be a 480 Mbit/s port, a 40 Gbit/s tunnel, a video
output, or a 240 W power inlet, and the shape alone
will not tell you which. Reading a connector is
reading history, and history needs context.

Keep the book's colour code in mind as you read:
cyan address, green data, orange control. Many buses
in this gallery multiplexed those three onto shared
wires, then serialised the lot. In packetised buses
the three jobs still ride inside, wearing different
clothes; video and power never had an address to
begin with.

## Why serial won

![Left: parallel wires arriving at a receiver with skew against one clock edge. Right: a differential eye diagram with encoding overheads 8b/10b, 128b/130b and PAM4 compared below](../images/ch21-bus-parallel-serial.svg)

Parallel feels obviously faster: eight wires, eight
bits at once. At low speed it is. But Chapter 19
showed the catch — every wire is a transmission line
with its own delay, and the delays never match
exactly. The difference is **skew**: bits of the same
word arriving at different times. As the bit period
shrinks toward the skew, the receiver's one clock
edge can no longer catch all the bits valid at once.
Widen the bus and you add pins, crosstalk, connector
cost, and more chances to skew. The parallel bus does
not slow down gracefully; it hits a wall.

Serial spends the same budget differently: one pair,
driven hard, differentially, terminated properly,
with equalisation — receiver circuitry that undoes
the cable's frequency-dependent loss — if needed.
No skew between bits of a word, because there is
only one bit at a time; skew within the pair and
between lanes remains, and is budgeted. Need more
bandwidth? Add a second lane and bond them in
protocol, where deskew — realigning lanes in a
buffer — is arithmetic, not prayer. That is PCIe,
USB 3.2 and DisplayPort alike: serial lanes, counted.
Ethernet mostly chose one fat link per cable instead.

The clock wire dies in the same transition. A separate
clock is just one more skewed wire, so fast serial
links embed timing in the data with a **line code**:
an encoding chosen so the stream transitions often
enough for the receiver's clock-recovery circuit to
stay locked, and stays near DC balance so
transformers and AC coupling keep working. 8b/10b
spent 20% of the line rate to guarantee both.
128b/130b spends about 1.5% and scrambles instead,
making transitions and balance statistical rather
than guaranteed. PAM4 sends two bits per symbol on
four voltage levels; the smaller eye is why fast
users of it, PCIe 6.0 among them, add forward error
correction — extra check bits that repair errors
instead of retransmitting. The
**eye diagram** — many bit periods overlaid — is how
you see whether any of it worked: an open eye is
margin, a closing eye is Chapter 19 collecting its
debt.

## Peripheral buses

![Connector silhouettes: DB-25, DE-9, PS/2 mini-DIN, Centronics 36, DIN-5, FireWire 400, and USB-A, B, Mini-B, Micro-B and USB-C with pin counts](../images/ch21-bus-connectors-peripheral.svg)

### RS-232, RS-422, RS-485: the serial elders

**RS-232** (1960) connected a computer to a modem, and
its assumptions show: single-ended signals swinging
volts either side of ground, one device each way,
modest speed, short cable. It defined the DB-25, then
the DE-9 everyone calls DB-9, and a forest of modem
control signals — DTR, DSR, RTS, CTS — that mostly
survive today as transmit, receive, ground and
optimism. Your Chapter 14 UART shares RS-232's
asynchronous framing at logic levels — RS-232 itself
is the electrical standard, not the protocol;
the MAX232-style level shifter is the bridge.

**RS-422** (1975) asked what changes if the signal is
differential: distance and speed, immediately — up to
about 10 Mbit/s short, or 100 kbit/s over roughly
1.2 km. **RS-485** (1983) made the drivers
tri-stateable so many devices could share one pair,
and thereby became the industrial world's default
wiring: building automation, stage lighting (DMX512
is RS-485 with a protocol hat on), factory floors.
Same story as Chapter 19, told in older silicon:
differential wins wherever noise and distance matter.

### The parallel port and Centronics

The printer port was parallel in the literal sense:
eight data wires, strobe, acknowledge, busy — a byte
at a time, handshaked, over a DB-25 at the computer
and a 36-contact **Centronics** connector at the
printer, named for the printer company that
popularised it. IEEE 1284 later standardised faster
bidirectional modes (EPP, enhanced parallel port;
ECP, extended capabilities port; IEEE 1284, 1994)
reaching a few megabytes per second. It died of its own width:
25 pins, a fat cable, one device, and USB offering
the same job on four wires with power included.

### PS/2, DIN, and the keyboard that interrupts

IBM's Personal System/2 (1987) shrank the keyboard
connector to a 6-pin mini-DIN, purple for keyboard,
green for mouse — colour as keying, because the plugs
are otherwise identical. Electrically it is a small
synchronous serial link, device-clocked, and it has
one virtue USB took years to match: the keyboard can
interrupt the host the instant a key falls. USB
keyboards are polled by the host, so PS/2 kept a
latency and rollover edge gamers noticed, and BIOS
setup screens kept it alive past its funeral. Its round
cousin, the 5-pin DIN, carried MIDI (1983) — a
31.25 kbit/s current-loop serial link, opto-isolated
at the receiver, still the way synthesisers talk —
and a generation of audio cables before it.

### USB: one bus to replace the drawer

USB (1996) was designed to replace serial, parallel,
game and keyboard ports with one hot-pluggable,
host-scheduled, powered bus. The generations are a
compressed replay of this whole chapter:

| Generation | Year | Rate | What changed |
| --- | --- | --- | --- |
| USB 1.0/1.1 | 1996/98 | 1.5 / 12 Mbit/s | one differential pair, half-duplex |
| USB 2.0 | 2000 | 480 Mbit/s | same pair, driven harder |
| USB 3.0 | 2008 | 5 Gbit/s | separate TX/RX pairs, 8b/10b |
| USB 3.1 | 2013 | 10 Gbit/s | 128b/132b, one lane |
| USB 3.2 | 2017 | 20 Gbit/s | two lanes, USB-C only |
| USB4 | 2019 | 20 / 40 Gbit/s | DisplayPort tunnel; PCIe tunnel optional |
| USB4 2.0 | 2022 | 80 Gbit/s | PAM3 signalling, 120/40 asymmetric mode |

The connector gallery tells the same story: chunky
Type-A and Type-B, Mini-B, Micro-B, and finally
USB-C — 24 pins, reversible, carrying power delivery
up to 240 W and alternate modes that are literally
other buses (DisplayPort, Thunderbolt) wearing the
shell. USB's naming chaos — the same 5 Gbit/s mode
has worn three names — is what happens when a
standard's marketing outruns its engineering.
Thunderbolt deserves its own line: Intel and Apple's
PCIe-plus-DisplayPort tunnel, first on Mini
DisplayPort, now on USB-C, and the reason a single
cable can dock a laptop.

### FireWire: the technically better loser

IEEE 1394, Apple's **FireWire** (standardised 1995),
did almost everything right: 400 Mbit/s when USB
managed 12, peer-to-peer instead of host-scheduled,
isochronous channels that guaranteed bandwidth for
video, bus power, daisy-chaining. Sony's i.LINK
4-pin variant dropped the power pins for camcorders.
FireWire 800 (2002) doubled the rate on a 9-pin
connector. It lost anyway — to cost, licensing
friction, and USB being good enough and everywhere.
Keep FireWire in mind whenever someone argues the
best engineering wins. Standards are ecosystems, and
ecosystems have gravity.

## Video buses

![Connector silhouettes: VGA DE-15, DVI, HDMI, DisplayPort, S-video, RJ45, BNC, SATA data and power, and M.2 edge with pin counts](../images/ch21-bus-connectors-video-storage.svg)

Video is the hungriest bus in the building. It
stayed parallel and analogue for two decades, then
serialised and never looked back.

IBM's **MDA** and **CGA** (both 1981) sent digital
TTL-level signals over DE-9: monochrome text
at 720×350, colour graphics at 320×200 with four
colours if you were lucky. **EGA** (1984) reached
640×350 with sixteen colours from a palette of 64.
**VGA** (1987) changed the deal: analogue RGB plus
separate syncs on the DE-15, 640×480 and upward,
with a RAMDAC converting framebuffer numbers to
voltages — Chapter 18's DAC, working at pixel rate.
The framebuffer is the memory holding the image;
the RAMDAC is that DAC plus palette lookup, in one
chip.
Analogue was flexible and resolution-agnostic, and
it scaled for twenty years, but every conversion
between digital framebuffer and digital panel through
an analogue cable was a small act of vandalism
against the image.

**DVI** (1999) fixed that with **TMDS** —
transition-minimised differential signalling, three
serial differential pairs plus a clock pair, its own
8-to-10-bit code — and kept four analogue pins
around a flat ground blade for compatibility, which
is why DVI connectors come in flavours (DVI-D
digital-only, DVI-I integrated, single and dual
link) and passive adapters work exactly when the
analogue pins are present. **HDMI** (2002) took TMDS,
shrunk the connector to 19 pins, added audio and
consumer-electronics control, and went to live in
televisions; later versions raised the rate to
18 Gbit/s (HDMI 2.0) and 48 Gbit/s (HDMI 2.1, with a
new fixed-rate link encoding). **DisplayPort** (2006)
is the computer industry's answer: packetised lanes,
1.62 to 20 Gbit/s per lane across versions, daisy-
chaining, royalty-free, and happy to tunnel through
USB-C. The bevelled corner on the DisplayPort plug
and the bevelled bottom of HDMI are keying you can
feel in the dark — connector shape as user interface.

Recognition shelf: **S-video** split brightness and
colour onto separate coaxial signals in a 4-pin
mini-DIN;
**SCART**, Europe's 21-pin everything-connector,
carried composite, S-video, RGB and audio in one
chunky shell and proved a standard can be
comprehensive and still be a regional dialect.

## Storage buses

Storage replayed the parallel-to-serial story in
public, twice.

Early hard disks were barely buses at all: **MFM**
(modified frequency modulation) and RLL (run-length
limited) drives took raw encoded bitstreams from the
controller, which lived on a card; the drive was a
motor, heads and hope. **Floppy** interfaces were
similarly raw — step, direction, read data — which is
why a floppy controller is a small computer and why
the 34-pin ribbon with its twisted section (the twist
swaps drive-select and motor lines, keying by cable
surgery)
survived for decades. **IDE** (1986) moved the controller onto the drive
on a 40-pin parallel interface, standardised as ATA
in 1994; generations climbed to Ultra ATA/133 —
133 MB/s over a ribbon that from Ultra ATA/66 grew
80 conductors, half of them grounds interleaved to
fight crosstalk. Read that again: the parallel bus
was spending half its copper on not interfering with
itself. The wall was visible.

**SCSI** (1986) was the serious parallel bus: shared,
arbitrated, terminated at both ends — Chapter 19's
termination discipline as daily practice — climbing
from 5 MB/s to Ultra-320's 320 MB/s on wide 16-bit
cables with connectors that changed every generation
(Centronics-style, then high-density 50- and 68-pin,
then SCA, a single connector carrying data and
power). **SATA** (2003)
serialised ATA: one differential pair each way,
8b/10b, 1.5 then 3 then 6 Gbit/s, a 7-pin data
connector and 15-pin power, both L-keyed so they
cannot be forced in backwards. **SAS** did the same
for SCSI's command set in servers, to 22.5 Gbit/s,
keyed so SATA drives fit SAS controllers but not the
reverse — compatibility as a one-way valve, expressed
in plastic. **Fibre Channel** took storage networking
serial from the start, copper for short hops and
optical for distance, generations named 1GFC to
128GFC — names, note, not exact line rates.

Then storage stopped pretending to be a disk.
**NVMe** (2011) is a protocol for flash memory
running over PCIe lanes: no seek time to hide, so no
single command queue — tens of thousands of queues,
submitted in parallel. It arrives on M.2 cards whose
key notch limits what fits and how many lanes are
available — but does not prove which bus the card
speaks — or
U.2 connectors in servers, or plain PCIe slots.
eSATA, SATA's external cousin, is the cautionary
tale in between: electrically fine, mechanically
fragile, eaten by USB 3 and Thunderbolt. The lesson
repeats: the bus that wins is the one whose ecosystem
shows up.

## Network buses

### Dial-up: the bus was a phone call

A modem — modulator-demodulator — turned bits into
audio tones for a voice telephone line, and the
standards ladder is a history of squeezing: 300 baud
Bell 103, 1200, 2400, V.32bis at 14.4 kbit/s, V.34 at
28.8, V.34bis 33.6, and V.90's nominal 56 kbit/s
downstream (53.3 in US practice), which
worked by noticing the phone network was digital in
the middle and only analogue at your end. The
connector was the 6P2C phone jack everyone calls
RJ11, the protocol was negotiation screeches, and the lesson is permanent: a bus is
whatever the medium allows, and cleverness moves to
whichever end can afford it.

### Token Ring versus Ethernet

IBM's **Token Ring** (IEEE 802.5, 1985) was orderly:
a token circulates, only its holder may transmit,
4 then 16 Mbit/s, deterministic, well-behaved under
load. **Ethernet** (1973 at Xerox PARC, IEEE 802.3
in 1983) was a brawl: listen, transmit, detect
collisions, back off randomly, retry. Token Ring
was arguably better engineering. Ethernet was
cheaper, simpler, and — the decisive move — kept
reinventing its physical layer while keeping its
frame concept and name.

Watch the generations, because they are this
chapter in miniature. **10BASE5** (1983): thick
yellow coax, vampire taps (clamps that pierce the
cable to reach the centre conductor), a shared bus in the most
literal sense, terminated at both ends, one bad
connector and the segment dies. **10BASE2**: thinner
coax, BNC T-connectors, cheaper, same fragility.
**10BASE-T** (1990): twisted pairs and RJ45,
star-wired through hubs, 100 m segments — the bus
became point-to-point links and switches quietly
replaced the shared medium altogether, taking
collisions with them. **100BASE-TX** (1995) ran
100 Mbit/s on two pairs with MLT-3, a three-level
code. **1000BASE-T** (1999) used all four pairs both
ways at once, PAM-5 symbols (five levels, PAM4's
cousin), echo cancellation — subtracting your own
transmission to hear the other end — the analogue
underneath, doing algebra. **10GBASE-T** (2006)
pushed 10 Gbit/s over Cat 6A cable with PAM-16 and
serious DSP (digital signal processing), while fibre versions ran ahead to
40, 100, 400 Gbit/s and beyond on serial lanes,
exactly like PCIe with longer cables. The name
stayed "Ethernet" through all of it. Standards are
brands as much as specifications, and a brand that
absorbs its successors never has to win a format war
twice.

## System buses

Inside the box, the same story at higher stakes.

The **Apple II** (1977) put its CPU bus on eight
50-pin slots at about 1 MHz — address, data, control,
power, nearly raw 6502 — and invited the world to
build cards. That openness made the machine. IBM's
PC bus (1981) did the same for the 8088 at 4.77 MHz,
8 bits wide; the **AT bus** (1984) extended it to
16 bits and 24 address lines, backward compatible,
and the clone industry named it **ISA** and kept it
for two decades, jumpers, IRQ (interrupt request line) conflicts
and all.

Desktop slots were only one branch. The industrial
branch is the **backplane**: a passive board of
connectors at the back of a rack crate, into which
whole computer, memory and I/O cards plug side by
side — no motherboard, the bus *is* the chassis.
**VMEbus** (1981, from Motorola's 68000 work;
ANSI/IEEE 1014) is its long-lived standard:
Eurocard mechanics — 3U and 6U cards, the U a
rack-height unit — on rugged 96-pin DIN 41612
connectors, an asynchronous parallel bus (each
transfer handshaked, not clocked) peaking at
40 MB/s, later doubled by VME64. It ran factories,
laboratories, medical and military racks for
decades, because a crate whose CPU card can be
swapped without scrapping the I/O cards ages
gracefully. Its would-be universal successor,
**Futurebus+** (IEEE 896, 1991), specified cache
coherence and live insertion years early and
mostly died of committee; VME simply kept shipping.

Rivals came and mostly went: IBM's **Micro Channel**
(1987, technically fine, licensed like a toll road),
**EISA** (1988, ISA-compatible 32-bit, server-priced),
**VESA Local Bus** (1992, the CPU bus extended to a
slot, fast and electrically rude), **NuBus** (from MIT, IEEE 1196 in 1987, adopted by
Apple for the Macintosh II, clean and processor-
independent). **PCI** (1992) won by being a proper
standard: 32 bits at 33 MHz for 132 MB/s, burst
transfers, bus mastering (a card running transfers
itself instead of asking the CPU), configuration
space so cards could describe themselves — plug and
play instead of jumpers, mostly. **AGP** (1997) was
PCI's graphics-only side road. **PCMCIA** (1990) and
its 32-bit successor **CardBus** (1995) took the
idea portable: credit-card-sized slots,
hot-swappable, the ancestor of every
laptop expansion since. The crate world adopted
PCI too: **CompactPCI** (1994) put PCI electricals
on Eurocard mechanics and a passive backplane —
VME's chassis discipline with the desktop's bus.

**PCI Express** (2003) serialised the system bus and
never looked back: point-to-point differential
lanes, ×1 to ×16, each lane full-duplex, generations
doubling per-lane rate — 2.5, 5, 8, 16, 32, 64 and,
in the 2025 specification, 128 GT/s (gigatransfers
per second) — with the encoding evolution from the
figure above: 8b/10b, then 128b/130b, then PAM4
with forward error correction. The edge connector's
notch and length announce the lane count; a ×1 card
fits a ×16 slot and the link trains at the narrower
width and the slower speed, compatibility expressed
as geometry. NVMe storage, GPUs, network cards,
Thunderbolt controllers — the modern computer is a
PCIe tree with peripherals hanging off it, and the
address/data/control jobs from Chapter 15 ride
inside packets now.

## Microcontroller buses

At the small end, Chapter 14 already wired these;
here they sit in the family portrait. **UART** is
asynchronous framing at logic levels, clock agreed
in advance. **I2C** (1982, Philips) is two open-drain
wires, addressed devices, clock stretching (a device
holding the clock low to buy time), 100 kbit/s to a
few Mbit/s — a bus in the truest shared sense,
arbitration and all.
**SPI** trades pins for speed: separate data each
way, a clock, a chip-select per device, no
addressing, no acknowledgement, as fast as the
devices allow. **1-Wire** runs data over a single conductor plus
ground, with parasite power stolen from the data
line and a factory ROM ID per device. **CAN**
(controller area network, 1986, Bosch) is the
differential, multi-master, error-checking bus cars
run on, alongside LIN and automotive Ethernet,
designed so a faulty node cannot babble the bus to
death. Same pressures, smaller numbers: pins cost,
noise exists, somebody must arbitrate.

## Power connectors are standards too

![Power connector silhouettes for recognition only: IEC C14 inlet, C5 cloverleaf, C7 figure-8, NEMA 5-15, barrel jack, JST/Molex housing and IDC ribbon header](../images/ch21-bus-connectors-power.svg)

Recognition only in this section — the book's
low-voltage promise stands, and nothing here is
wiring instruction. Mains connectors are look-only:
do not probe, open, or continuity-test mains cords,
outlets, or power supplies. But notice the moment
every computer person has had: staring at a weird
power cord and realising, *ah, that is a standard
too.*

The desktop's **IEC C14** inlet and its **C13** cord
are one of a family: **C5/C6** the three-lobed
"cloverleaf" on laptop bricks, **C7/C8** the
"figure-8" with no earth pin. The C13 cord is often
mis-called a kettle lead; the actual hot-condition
kettle coupler is **C15/C16**, rated for hotter pins,
keyed one way — a C15 cord fits a C14 inlet, a C13
cord is blocked from a C16 inlet, because the shape
refuses the unsafe substitution. IEC 60320 shapes
encode current, temperature class and earthing —
not voltage, which remains your job to check.
North America's wall outlet, **NEMA 5-15R**, is rated
125 V and 15 A on a nominal 120 V system, the wider
neutral slot and earth pin making polarity physical.
Other NEMA configurations key other voltages and
currents the same way. Shape is safety, standardised:
the connector refuses many dangerous combinations
before any human has to remember a rule.

At low voltage the same discipline continues.
**Barrel jacks** look standardised and mostly are
not — diameter says little about voltage or
polarity, which is why Chapter 20's silkscreen
virtue matters. **JST and Molex** housings — maker
families, not one standard — key polarity and pin
count in plastic, in a dozen pitches (pin spacings).
**IDC ribbon headers** key with a bump and a pin-1
stripe. Every one is a tiny agreement, doing quietly
what PCIe does at 32 GT/s: making the right
connection easy and the wrong one hard.

## Bench exercise: read the junk drawer

No purchases. Take the cables and boards you already
own — low-voltage cables and boards only, everything
unplugged, mains cords and supplies look-only — and,
for each connector, answer from shape alone:
which bus, which generation, parallel or serial,
single-ended or differential, where is the clock,
what is keyed and why. Then verify one with the
multimeter: continuity-check an unplugged USB
cable's shell and power pins, or a SATA cable's
grounds. Never a mains cord. You are not
testing the cable. You are testing whether the
gallery stuck.

Gotchas worth carrying out of the chapter:

- Same shell, different bus: USB-C and M.2 both lie
  by omission. Read the fine print, not the shape.
- Same bus, different shell: SCSI and DVI changed
  connectors while keeping the protocol. Adapters
  exist; signal integrity may not survive them.
- "Serial" on a datasheet means one bit at a time,
  nothing more. RS-232, SATA and PCIe are all serial
  and share almost nothing else.
- Bandwidth figures mix line rates and payload
  rates; check which. 6 Gbit/s SATA is at most
  600 MB/s of payload after 8b/10b, before protocol
  overhead — real transfers land below it.
- The best engineering does not always win.
  FireWire and Token Ring send their regards.

## Summary

Everything is a bus: wires plus an agreement,
frozen into a standard and a connector shape.
Parallel widened until skew and crosstalk stopped
it; serial lanes, differential pairs and embedded
clocks took over everywhere — peripherals, video,
storage, networks, the system bus itself. The
generations differ in speed and costume, not in
plot. You can now look at any connector on any
machine and read its history: what pressures shaped
it, what it replaced, and what will replace it.

That is the book, whole: a transistor switch, grown
into gates, registers, a processor, a programmable
fabric, converters, transmission lines, a board that
survives the world — and the buses that tie machines
together. Everything underneath is analog. Everything
on top is agreement. Build accordingly.

## References

- USB Implementers Forum, USB specifications and
  USB-C / Power Delivery documentation — generations,
  rates, alternate modes.
- PCI-SIG, PCI Express specifications — lane rates,
  encodings, form factors.
- ANSI/IEEE 1014 (VMEbus), IEEE 896 (Futurebus+),
  PICMG CompactPCI — the backplane standards.
- IEEE 802.3 (Ethernet), IEEE 802.5 (Token Ring),
  IEEE 1394 (FireWire) — the network and peripheral
  standards in their own words.
- TIA/EIA-232, -422, -485 — the serial elders.
- VESA DisplayPort and HDMI Forum specifications —
  video lane rates and connector keying.
- SATA-IO and NVM Express specifications — storage
  generations and the NVMe queue model.
- Chapter 14 for the small buses wired up close,
  Chapter 15 for address/data/control, Chapter 19
  for the physics every fast bus negotiates with,
  Chapter 20 for routing them once they reach a board.
