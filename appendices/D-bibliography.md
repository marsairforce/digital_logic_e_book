# Appendix D — Bibliography and further reading

Per-chapter references live at the end of each chapter, and those are
the authority for every rating, pinout and datasheet revision quoted
in the text. This appendix is the shorter shelf behind the whole
book: the works it leans on, and where to go next. Editions below
were checked in December 2026; older editions of the standard texts
are usually fine, and often much cheaper second-hand.

## The roots

- Forrest M. Mims III, *Getting Started in Electronics*, Master
  Publishing, ISBN 978-0-945053-28-6 (first published 1983) — the
  book this one is written in the spirit of: simple, down to earth,
  build first. A complete first course in 128 hand-drawn pages,
  ending with 100 circuits to build.

## Online resources

- SparkFun, *How to Read a Schematic* — a friendly symbol-by-symbol
  tour (diodes, transistors, logic gates, ICs and the miscellany)
  for the reader who wants the whole symbol zoo on a few pages,
  including the fuller MOSFET symbol forms Chapter 1 introduces.
  <https://learn.sparkfun.com/tutorials/how-to-read-a-schematic/schematic-symbols-part-2>

## The standard texts

- Paul Horowitz and Winfield Hill, *The Art of Electronics*,
  3rd edition, Cambridge University Press, 2015,
  ISBN 978-0-521-80926-9 — the depth reference: transistor and
  device chapters especially, and the classic one-page logic-family
  comparison Chapter 6's table is modelled on.
- Ronald J. Tocci, Neal S. Widmer and Gregory L. Moss,
  *Digital Systems: Principles and Applications*, 12th edition,
  Pearson, 2016, ISBN 978-0-13-422013-0 — the bench-and-technician
  standard text: number systems, gates, combinational and
  sequential circuits, and systematic fault-finding in prototype
  circuits. The closest match to this book's level, taken further.
- John F. Wakerly, *Digital Design: Principles and Practices*,
  5th edition, Pearson, 2018, ISBN 978-0-13-446009-3 — the
  design-practice standard text: the same gates and flip-flops,
  but aimed at designing systems, from HDLs at the top down to
  electrical circuits at the bottom. Pick this one when the
  question changes from "how does this chip work?" to "how do I
  design the machine?"

You do not need both Tocci and Wakerly. Tocci if you want more of
what this book does; Wakerly if you want the next subject.

## Manufacturers (primary sources for every rating in this book)

- Nexperia — logic portfolio, datasheets and application notes; the
  source of Appendix A's active device list
- Texas Instruments — logic family guides and datasheets
- onsemi, Diodes Incorporated, Toshiba — datasheets for the transistor
  and single-gate parts used in the builds

A datasheet outranks every other source in this appendix, including
this book. Where a chapter quotes a number, its reference list names
the manufacturer document and revision the number came from; if a
newer revision disagrees, believe the newer revision and treat the
chapter as due for a fix.

## History

### The Apollo Guidance Computer (Chapter 6)

Chapter 6's RTL material rests on the AGC being built entirely from
dual 3-input NOR gates. These are the sources behind that claim, in
the order to read them:

- Ken Shirriff, "Inside the Apollo Guidance Computer" series —
  the most readable entry point: die photos of the dual NOR gate,
  the +4 V logic supply, and the two IC types in the machine.
  <https://www.righto.com/2019/01/inside-apollo-guidance-computers-core.html>
- Eldon C. Hall, *Journey to the Moon: The History of the Apollo
  Guidance Computer*, AIAA, 1996, ISBN 978-1-56347-185-8 — Hall led
  the AGC hardware design at MIT; this is the first-hand account of
  the all-NOR decision and of Apollo's push on the young IC
  industry.
- David A. Mindell, *Digital Apollo: Human and Machine in
  Spaceflight*, MIT Press, 2008, ISBN 978-0-262-13497-2 — the
  scholarly history: how the computer, its designers and its crews
  fitted together. Wider than the logic, and the better for it.
- The Virtual AGC Project, Electrical/Mechanical page — the primary
  documents themselves: scans of the original Apollo engineering
  drawings and theory-of-operation manuals, with modern CAD
  transcriptions. This is where a claim about the AGC's circuitry
  goes to be checked.
  <https://virtualagc.github.io/virtualagc/ElectroMechanical.html>

### The 74181 ALU (Chapter 8)

- Texas Instruments, *SN54181, SN54LS181, SN74181, SN74LS181 —
  Arithmetic Logic Units/Function Generators*, SDLS136,
  December 1972, revised March 1988 — the datasheet, and the
  authority for the function table Chapter 8 works through. Read
  the table for the exact variant in hand: the active-high and
  active-low columns are easy to swap, and the chapter's warnings
  about carry polarity come straight from here.
- Ken Shirriff, "Inside the vintage 74181 ALU chip: how it works
  and why it's so strange", March 2017 — why the 32 functions are
  not arbitrary: the 16 logic functions are every Boolean function
  of two variables, and the arithmetic functions are those same
  functions added to A. The explanation Chapter 8 borrows.
  <https://www.righto.com/2017/03/inside-vintage-74181-alu-chip-how-it.html>
- Ken Shirriff, "Inside the 74181 ALU chip: die photos and reverse
  engineering", January 2017 — the chip opened up: the gate
  circuitry behind the function table, transistor by transistor.
  <https://www.righto.com/2017/01/die-photos-and-reverse-engineering.html>
