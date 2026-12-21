# A Book to Learn Digital Logic and Electronics

📖 **Read it online:** <https://marsairforce.github.io/digital_logic_e_book/>

A practical handbook of digital logic, written from the bench up: starting
with the transistor as a switch, putting transistors to work in practical
circuits, amplifiers and oscillators, building logic gates from real
components, walking through the logic families of each era, and arriving at working
systems — adders, an ALU, counters and clocks — built from 74-series parts.

The approach is plain language and hands-on, in the spirit of Forrest Mims'
*Getting Started in Electronics*, with the accuracy and references to back
it up: every rating is checked against a manufacturer datasheet, and every
chapter ends with its sources.

> Status: twenty-one chapters and eight appendices drafted and published;
> the microcontroller clock module chapter is still provisional. See
> [BOOK_OUTLINE.md](BOOK_OUTLINE.md) for the full plan. The VitePress
> site on GitHub Pages is built by GitHub Actions on merge to main.

## Contents

- [Preface — who this book is for, and the fundamentals refresher](chapters/00-preface.md)
  (voltage, current, resistance, capacitors, inductors, semiconductors)

1. [Transistors as switches](chapters/01-transistors-as-switches.md)
2. [From a switch to a gate](chapters/02-from-a-switch-to-a-gate.md)
3. [Transistor circuits cookbook](chapters/03-transistor-circuits-cookbook.md)
4. [Audio amplifiers](chapters/04-audio-amplifiers.md)
5. [Oscillators](chapters/05-oscillators.md)
6. [Logic families through history](chapters/06-logic-families-through-history.md)
7. [The 74 series in practice](chapters/07-the-74-series-in-practice.md)
8. [Combinational building blocks](chapters/08-combinational-building-blocks.md)
9. [Combinational building blocks on the bench](chapters/09-combinational-building-blocks-on-the-bench.md)
10. [Sequential logic: memory, counters and clocks](chapters/10-sequential-logic.md)
11. [Clocks: from blinking to timekeeping](chapters/11-clocks.md)
12. [Microcontroller clock module](chapters/12-microcontroller-clock-module.md)
13. [Magnetics: inductors and transformers](chapters/13-magnetics.md)
14. [Microcontrollers](chapters/14-microcontrollers.md)
15. [Central processing units and computer architecture](chapters/15-cpu-architecture.md)
16. [Programmable logic](chapters/16-programmable-logic.md)
17. [Playing with an FPGA board](chapters/17-fpga-bench.md)
18. [Analog-to-digital and digital-to-analog conversion](chapters/18-adc-dac.md)
19. [Impedance and transmission lines](chapters/19-impedance-transmission-lines.md)
20. [PCB design and virtue](chapters/20-pcb-design-and-virtue.md)
21. [Everything is a bus](chapters/21-everything-is-a-bus.md)

### Appendices

- [Appendix A — 74xx reference table](appendices/A-74xx-reference.md)
- [Appendix B — Obsolete and hard-to-find parts](appendices/B-obsolete-parts.md)
- [Appendix C — Glossary](appendices/C-glossary.md)
- [Appendix D — Bibliography and further reading](appendices/D-bibliography.md)
- [Appendix E — Package reference](appendices/E-package-reference.md)
- [Appendix F — Getting started with an oscilloscope](appendices/F-oscilloscope.md)
- [Appendix G — Simulation: the third bench](appendices/G-simulation.md)
- [Appendix H — A RISC-V computer on an FPGA](appendices/H-riscv-computer.md)

## How this repo is organised

- `chapters/` — the book, one Markdown file per chapter
- `appendices/` — reference material
- `notes/` — the author's collected fragments; the quarry the chapters are
  built from, kept unedited
- `templates/` — the chapter template every chapter follows
- `schematics/` and `images/` — KiCad sources and exported figures
  (added as chapters gain their circuits)
- `datasheets/` — your own local PDF library (not committed; see
  `datasheets/README.md`) and `datasheets/manifest.md`, the index of
  every datasheet this book relies on, with its verified revision and
  official source
- [BOOK_OUTLINE.md](BOOK_OUTLINE.md) — vision, structure, where each note
  fragment belongs, and the editorial conventions (citations, figures,
  numbers, voice)
