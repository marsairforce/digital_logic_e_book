# Datasheet manifest

Every datasheet this book relies on, with the exact revision its values
were verified against and the official source. See `README.md` in this
folder for how to rebuild a local PDF library from this list.

Local copies are **not** committed to this repo (see `.gitignore`).

Where the official-source column names a document number rather than a
link, search the manufacturer's site for that document number — it finds
the exact datasheet even when URLs change.

## Chapter 1 — diodes and transistors

Verified 23 October 2026; diode rows added 19 December 2026.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| MMBT3904 | onsemi | MMBT3904L, General Purpose Transistor, NPN Silicon | MMBT3904LT1/D Rev. 15, Sep 2026 | <https://www.onsemi.com/pub/Collateral/MMBT3904LT1-D.pdf> | onsemi-mmbt3904.pdf | Ch. 1 BJT table, worked example |
| MMDT3904 | Diodes Incorporated | MMDT3904, 40 V Dual NPN in SOT363 | DS30088 Rev. 19-2, Aug 2026 | <https://www.diodes.com/datasheet/download/MMDT3904.pdf> | diodes-mmdt3904.pdf | Ch. 1 BJT table |
| MMBT3906 | Diodes Incorporated | MMBT3906, 40 V PNP in SOT23 | DS30059 Rev. 23-2, Oct 2025 | <https://www.diodes.com/datasheet/download/MMBT3906.pdf> | diodes-mmbt3906.pdf | Ch. 1 BJT table |
| DMMT3906 (DMMT3906W) | Diodes Incorporated | DMMT3906W, 40 V Matched Pair PNP in SOT363 | DS30312 Rev. 13-2, Feb 2018 | <https://www.diodes.com/datasheet/download/DMMT3906W.pdf> | diodes-dmmt3906w.pdf | Ch. 1 BJT table |
| BC846BPN | Nexperia | BC846BPN, 65 V, 100 mA NPN/PNP general-purpose transistor | Product data sheet, accessed Oct 2026 (revision to record at next pass) | <https://www.nexperia.com/product/BC846BPN> | nexperia-bc846bpn.pdf | Ch. 1 BJT table |
| BSS123 | onsemi | BSS123, N-Channel Logic Level Enhancement Mode FET | BSS123/D Rev. 10, Nov 2021 | onsemi.com, document BSS123/D | onsemi-bss123.pdf | Ch. 1 MOSFET table |
| 2N7002DW | Diodes Incorporated | 2N7002DW, Dual N-Channel Enhancement Mode FET | DS30120 Rev. 8-2 | diodes.com, document DS30120 | diodes-2n7002dw.pdf | Ch. 1 MOSFET table, worked example |
| BSS84 | onsemi | BSS84LT1/D, MOSFET, Power, Single P-Channel, SOT-23, −50 V | Rev. 11, Jan 2020 | onsemi.com, document BSS84LT1/D | onsemi-bss84.pdf | Ch. 1 MOSFET table |
| BSS84AKS | Nexperia | BSS84AKS, 50 V, 160 mA dual P-channel Trench MOSFET | Rev. 1, 23 May 2011 | nexperia.com, BSS84AKS product page | nexperia-bss84aks.pdf | Ch. 1 MOSFET table |
| NTJD4105C | onsemi | NTJD4105C/D, MOSFET, Small Signal, Complementary, SC-88, 20 V / −8.0 V | Rev. 3, Jan 2025 | onsemi.com, document NTJD4105C/D | onsemi-ntjd4105c.pdf | Ch. 1 MOSFET table |
| 1N4148 | onsemi | Small Signal Diode — 1N91x, 1N4x48, FDLL914 | 1N914/D Rev. 6, Sep 2024 | onsemi.com, document 1N914/D | onsemi-1n4148.pdf | Ch. 1 diode family |
| 1N4007G | onsemi | Axial-Lead Glass Passivated Standard Recovery Rectifiers | 1N4001/D Rev. 18, Jun 2024 | onsemi.com, document 1N4001/D | onsemi-1n4007.pdf | Ch. 1 diode family (plain 1N4007 discontinued; G is orderable) |
| 1N5817 | Diodes Incorporated | 1N5817–1N5819 1.0A Schottky Barrier Rectifier | DS23001 Rev. 10-2, Apr 2023 | diodes.com, document DS23001 | diodes-1n5817.pdf | Ch. 1 diode family |
| SMV2025-079LF | Skyworks | SMV2025 Series hyperabrupt tuning varactor diodes | 201431G, 13 Apr 2026 | skyworksinc.com, document 201431G | skyworks-smv2025.pdf | Ch. 1 varactor example |
| BZX84C5V1 | Vishay | BZX84-Series small signal Zener diodes | Doc. 85763 Rev. 2.2, 13 Feb 2018 | vishay.com, document 85763 | vishay-bzx84.pdf | Ch. 1 Zener example |
| SMP1352-079LF | Skyworks | SMP1352 Series PIN diodes | 200052Q, 14 Apr 2026 | skyworksinc.com, document 200052Q | skyworks-smp1352.pdf | Ch. 1 PIN example |
| SMBJ5.0A | Vishay | SMBJ5.0A thru SMBJ188A TRANSZORB TVS | Doc. 88392, 9 Jan 2024 | vishay.com, document 88392 | vishay-smbj5.pdf | Ch. 1 TVS example |
| NSI50010YT1G | onsemi | NSI50010Y/D constant current regulator | Rev. 3, Sep 2025 | onsemi.com, document NSI50010Y/D | onsemi-nsi50010.pdf | Ch. 1 constant-current example; Ch. 10 |

## Chapter 2 — gates

Verified 23 October 2026.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| 74HC00 / 74HCT00 | Nexperia | 74HC00; 74HCT00 — Quad 2-input NAND gate | Rev. 11, 29 Apr 2025 | <https://www.nexperia.com/products/analog-logic-ics/logic/gates/nand-gates/serie/74hc00-74hct00> | nexperia-74hc00.pdf | Ch. 2 logic levels, noise margins, timing |

## Chapter 3 — transistor circuits cookbook

Verified 19 December 2026.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| 2N3904 | onsemi | NPN General-Purpose Amplifier | 2N3904/D Rev. 3, Oct 2024 | onsemi.com, document 2N3904/D | onsemi-2n3904.pdf | Ch. 3 Recipes 1–3, 5–7 |
| 2N3906 | onsemi | General Purpose Transistors, PNP Silicon | 2N3906/D Rev. 4, Feb 2010 | onsemi.com, document 2N3906/D | onsemi-2n3906.pdf | Ch. 3 Recipe 2 |
| BS170 | onsemi | Small Signal MOSFET | BS170/D Rev. 7, Nov 2017 | onsemi.com, document BS170/D | onsemi-bs170.pdf | Ch. 3 Recipe 1 (Rds(on) at 10 V only) |
| BSS138 | onsemi | N-Channel Logic Level Enhancement Mode FET | BSS138/D Rev. 7, Apr 2024 | onsemi.com, document BSS138/D | onsemi-bss138.pdf | Ch. 3 Recipes 1, 3, 7 |
| BSS84 | onsemi | P-Channel Enhancement Mode FET | BSS84/D Rev. 5, Oct 2021 | onsemi.com, document BSS84/D | onsemi-bss84-ch03.pdf | Ch. 3 Recipe 2 |
| IRLZ44N | Infineon | IRLZ44NPbF | Rev. 2.1, 12 Aug 2026 | infineon.com, IRLZ44N product page | infineon-irlz44n.pdf | Ch. 3 Recipes 1, 3 |
| TIP120 | onsemi | TIP120–TIP127 Plastic Medium-Power Complementary Silicon Transistors | TIP120/D Rev. 10, Jun 2024 | onsemi.com, document TIP120/D | onsemi-tip120.pdf | Ch. 3 Recipes 3–4 |
| DN2530 | Microchip | N-Channel Depletion-Mode Vertical DMOS FET | DS20005451A, 2016 | microchip.com, document DS20005451A | microchip-dn2530.pdf | Ch. 3 Recipe 5 |
| LND150 | Microchip | LND150/LND250 N-Channel Depletion-Mode DMOS FETs | DS20005454A, 2018 | microchip.com, document DS20005454A | microchip-lnd150.pdf | Ch. 3 Recipe 5 |

## Chapter 4 — audio amplifiers

Verified 19 December 2026.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| LM386 | Texas Instruments | LM386 Low Voltage Audio Power Amplifier | SNAS545D, May 2004, rev. Aug 2023 | ti.com, document SNAS545D | ti-lm386.pdf | Ch. 4 bench build (N-3 grade, gain, power conditions) |
| TL071 | Texas Instruments | TL07xx Low-Noise, FET-Input Operational Amplifiers | SLOS080W, rev. Jul 2025 | ti.com, document SLOS080W | ti-tl07xx.pdf | Ch. 4 author's-bench example (AC figures maker/package-dependent) |
| BD139 / BD140 | STMicroelectronics | BD135–BD140 Complementary Low Voltage Transistor | Rev. 5, May 2008 | st.com, BD139 product page | st-bd139-bd140.pdf | Ch. 4 speaker output stage extension (onsemi BD140 discontinued — specify ST) |

## Chapter 5 — oscillators

Verified 19 December 2026.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| SN74HC14 | Texas Instruments | Hex Schmitt-Trigger Inverters | SCLS085L, rev. Feb 2025 | ti.com, document SCLS085 | ti-sn74hc14.pdf | Ch. 5 Schmitt RC oscillator (thresholds at 4.5 V) |
| SN74HCU04 | Texas Instruments | Hex Inverters (unbuffered) | SCLS079E, rev. Mar 2004 | ti.com, document SCLS079 | ti-sn74hcu04.pdf | Ch. 5 Pierce crystal oscillator |
| CD4046B | Texas Instruments | CMOS Micropower Phase-Locked Loop | SCHS043B, rev. Jul 2003 | ti.com, document SCHS043 | ti-cd4046b.pdf | Ch. 5 PLL recognition (Active) |
| TL071 | Texas Instruments | TL07xx Low-Noise, FET-Input Operational Amplifiers | SLOS080W, rev. Jul 2025 | ti.com, document SLOS080W | ti-tl07xx.pdf | Ch. 5 Wien / phase-shift oscillators |

## Chapter 6 — logic families (formerly Chapter 3)

Verified 23–24 October 2026.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| 74LS00 | onsemi | SN74LS00/D, Quad 2-Input NAND Gate | Rev. 7, Oct 2001 | <https://www.onsemi.com/pub/Collateral/SN74LS00-D.PDF> | onsemi-sn74ls00.pdf | Ch. 3 74LS00 table, noise margins, fan-out |
| CD4011B | Texas Instruments | CD4011B, CMOS Quad 2-Input NAND Gate | Product data sheet, accessed Oct 2026 (revision to record at next pass) | <https://www.ti.com/product/CD4011B> | ti-cd4011b.pdf | Ch. 3 4000-series CMOS figures |
| MC10101 | onsemi | MC10101/D, Quad 2-Input OR/NOR Gate (MECL 10K) | Rev. 7, Jan 2002 | onsemi.com, document MC10101/D | onsemi-mc10101.pdf | Ch. 3 ECL 10K figures |
| BSS126 | Infineon | BSS126I, SIPMOS Small-Signal Transistor | Rev. 2.2, 1 Jul 2022 | infineon.com, document BSS126I | infineon-bss126.pdf | Ch. 3 NMOS depletion load |
| NTS4409N | onsemi | NTS4409N/D, MOSFET Single N-Channel Small Signal, ESD Protection | NTS4409N/D | onsemi.com, document NTS4409N/D | onsemi-nts4409n.pdf | Ch. 3 NMOS NOT switch |
| NTJD4401N | onsemi | NTJD4401N/D, Dual N-Channel 20 V MOSFET, SC-88 / SOT-363 | NTJD4401N/D | onsemi.com, document NTJD4401N/D | onsemi-ntjd4401n.pdf | Ch. 3 NMOS NAND switches |

## Chapter 13 — magnetics

Verified 19 December 2026.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| RLB0914-471KL | Bourns | RLB0914 Series Radial Leaded Inductors | Datasheet accessed Dec 2026 (revision to record at next pass) | bourns.com, RLB0914 series page | bourns-rlb0914.pdf | Ch. 13 worked example and bench builds (470 µH, 560 mA rated, 1.0 A Isat, 1.3 Ω max DCR) |
| 3C95 (material) / EFD20 core | Ferroxcube | 3C95 material specification; EFD20/10/7 core data | Accessed Dec 2026 | ferroxcube.com, 3C95 material page | ferroxcube-3c95.pdf | Ch. 13 core materials (Bsat, Curie temperature) and AL worked example |

## Chapter 14 — microcontrollers

Verified 20 December 2026.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| ATmega328P | Microchip | ATmega48A/PA/88A/PA/168A/PA/328/P megaAVR Data Sheet | DS40002061B (2020) | microchip.com, ATmega328P product page | microchip-atmega328p.pdf | Ch. 14 reference part (memory, GPIO limits, ADC, timers, buses, sleep, BOD, ISP); also Ch. 12 |
| Arduino Nano (A000005) | Arduino | Nano official documentation; Nano V3.3 schematic | Accessed Dec 2026 | store.arduino.cc, A000005 | arduino-nano-a000005.pdf | Ch. 14 board facts (FT232RL, 3.3 V pin 50 mA, bootloader/usable flash, VIN 7–12 V recommended; Arduino pages conflict on VIN limits — do not print 20 V) |
| CSTCE16M0V53-R0 | Murata | Ceramic resonator specifications | Accessed Dec 2026 (part obsolete; CSTNE16M0V530000R0 listed alternative) | murata.com, CSTCE16M0V53-R0 | murata-cstce16m0v53.pdf | Ch. 14 Nano clock accuracy (±0.5% initial, ±0.3% temperature) |
| I²C-bus specification | NXP | UM10204 I²C-bus specification and user manual | Rev. 7.0, 1 Oct 2021 | nxp.com, UM10204 | nxp-um10204.pdf | Ch. 14 I²C rates and pull-up window |
| RP2040 | Raspberry Pi | RP2040 Datasheet | Accessed Dec 2026 | datasheets.raspberrypi.com | raspberrypi-rp2040.pdf | Ch. 14 recognition box |
| ESP32 | Espressif | ESP32 Series Datasheet | v5.3 | documentation.espressif.com | espressif-esp32.pdf | Ch. 14 recognition box; also Ch. 12 |

## Chapter 18 — ADC/DAC and op-amps

Verified 20 December 2026; DigiKey Canada prices/stock that day.

| Part | Manufacturer | Document | Revision checked | Official source | Local filename | Used in |
| --- | --- | --- | --- | --- | --- | --- |
| MCP6002 | Microchip | MCP6001/2/4 datasheet | DS20001733L | microchip.com | microchip-mcp6002.pdf | Ch. 18 primary op-amp (1.8–6.0 V, RRIO, ±4.5 mV offset max); DigiKey CA $0.72 in stock |
| LM358 | Texas Instruments | LM358 family datasheet | SLOS068AB (Oct 2024) | ti.com | ti-lm358.pdf | Ch. 18 comparator/ceiling trap; DIP $0.53, out of stock 2026-12-20 |
| TL071 | Texas Instruments | TL07xx datasheet | SLOS080W (Jul 2025) | ti.com | ti-tl071.pdf | Ch. 18 split-rail audio part; slew headline differs product page vs datasheet — quote document checked |
| ADS1115 | Texas Instruments | ADS1113/4/5 datasheet | SBAS444E (Dec 2024) | ti.com | ti-ads1115.pdf | Ch. 18 external ADC; inputs never above VDD+0.3 V |
| MCP3008 | Microchip | MCP3004/3008 datasheet | DS21295D | microchip.com | microchip-mcp3008.pdf | Ch. 18 external ADC, DIP-16 |
| MCP4725 | Microchip | MCP4725 datasheet | DS20002039E/F | microchip.com | microchip-mcp4725.pdf | Ch. 18 external DAC; VDD is reference, EEPROM code |

## Later chapters

Entries are added here as each chapter is verified, in the same format:
74xx families (Ch. 4), combinational parts (Ch. 5), sequential parts
(Ch. 6), and the Appendix A 74xx list.
