# Build helpers for the book's figures and schematics.
# Python dependencies are declared in pyproject.toml
# (matplotlib, numpy, sexpdata); install with e.g.
#   python3 -m pip install matplotlib numpy sexpdata
# or use a venv / uv. Override the interpreter with PYTHON=...

PYTHON ?= python3
FIGDIR := tools/figures
RENDER_SCRIPTS := $(sort $(wildcard $(FIGDIR)/render_*.py))
BUILD_SCRIPTS := $(sort $(wildcard $(FIGDIR)/build_*.py))

.PHONY: help figures schematics check

help:
	@echo "make figures     - regenerate every figure in images/ from tools/figures/render_*.py"
	@echo "make schematics  - rebuild and validate every schematics/*.kicad_sch"
	@echo "                   (note: rebuilds churn UUIDs in the .kicad_sch files;"
	@echo "                    build a single panel instead, e.g."
	@echo "                    $(PYTHON) $(FIGDIR)/build_ch03_cookbook.py 2c)"
	@echo "make check       - rumdl lint (if available) + book structure check"

figures:
	@for s in $(RENDER_SCRIPTS); do \
		echo "== $$s"; \
		$(PYTHON) $$s || exit 1; \
	done

schematics:
	@for s in $(BUILD_SCRIPTS); do \
		echo "== $$s"; \
		$(PYTHON) $$s || exit 1; \
	done

check:
	@if command -v rumdl >/dev/null 2>&1; then \
		rumdl check chapters appendices README.md tools/figures/README.md; \
	else \
		echo "rumdl not found, skipping Markdown lint"; \
	fi
	npm run check:book
