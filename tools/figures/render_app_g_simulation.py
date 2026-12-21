#!/usr/bin/env python3
"""Appendix G figure: one design, three benches.

House block style (blockstyle.py): rounded blocks, orthogonal
routing, plain arrowheads. The same counter design proved in
simulation, in HDL/FPGA fabric, and in 74HC on the bench.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import blockstyle as bs

fig, ax = plt.subplots(figsize=(9.2, 3.4))
ax.set_xlim(0, 100)
ax.set_ylim(0, 37)
ax.set_aspect("equal")
ax.axis("off")

bs.block(ax, 2, 13, 27, 13, "SIMULATE", "Logisim-evolution\nideal logic, chronogram", fc=bs.PALE_BLUE)
bs.block(ax, 36.5, 13, 27, 13, "DESCRIBE", "Verilog + Icarus\nChapter 17 FPGA", fc=bs.LAVENDER)
bs.block(ax, 71, 13, 27, 13, "BUILD", "74HC on the bench\nthresholds, bounce, smoke", fc=bs.PEACH)

bs.route(ax, [(29, 19.5), (36.5, 19.5)], label="same design", ly=22.5)
bs.route(ax, [(63.5, 19.5), (71, 19.5)], label="same design", ly=22.5)
bs.route(ax, [(84.5, 13), (84.5, 5), (15.5, 5), (15.5, 13)],
         label="what the bench teaches goes back into the model", ly=5)

fig.tight_layout(pad=0.2)
fig.savefig("images/app-g-three-benches.svg", bbox_inches="tight")
fig.savefig("images/app-g-three-benches.png", dpi=200, bbox_inches="tight")
print("wrote images/app-g-three-benches.svg/.png")
