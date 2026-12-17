#!/usr/bin/env bash
# Pilot on neural cellular automata: the two extreme conditions only.
# plain        = no backlog, no stimuli (the usual "LLM, propose a research problem")
# backlog (v2) = persistent notebook + one vital Wikipedia article per cycle, graded 0-3 with hunch notes
#
# v1 (runs/nca_backlog_random_v1) used fully random articles and a yes/no insight question:
# 0 insights in 50 cycles, notebook never changed. Kept as a negative result.
set -euo pipefail
cd "$(dirname "$0")/.."

DOMAIN="neural cellular automata (NCAs): learned local update rules that grow, regenerate and self-organize patterns, and their links to morphogenesis, open-endedness and distributed computation"
CYCLES=50

# The plain control is unchanged from v1, so only run it if it is missing
[ -f runs/nca_plain/final.json ] || \
  .venv/bin/python pilot.py run --domain "$DOMAIN" --cycles "$CYCLES" --out runs/nca_plain

# Every backlog run starts from the same initial notebook, so runs differ only in what they read
.venv/bin/python pilot.py run --domain "$DOMAIN" --cycles "$CYCLES" --backlog --stimuli data/stimuli_vital.jsonl \
  --start-notebook data/initial_notebook_nca.json --out runs/nca_backlog_vital_v2

# Blind rating sheet: rate rating_sheet.csv before opening rating_key.csv
.venv/bin/python pilot.py export runs/nca_plain runs/nca_backlog_vital_v2
