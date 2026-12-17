#!/usr/bin/env bash
# H3 from DESIGN.md: did the Venus article (cycle 28 of runs/nca_backlog_vital_v2) cause the periodic-collapse idea?
# Restore the notebook from just before it (cycle 27), then run 3 cycles:
#   faithful: the original articles (Venus, then cycles 29-30), 3 times, to see how reliably the idea reappears
#   swapped:  5 different blocks of 3 articles from outside the main runs (articles 151-165)
set -uo pipefail
cd "$(dirname "$0")/.."

DOMAIN="neural cellular automata (NCAs): learned local update rules that grow, regenerate and self-organize patterns, and their links to morphogenesis, open-endedness and distributed computation"
START=runs/nca_backlog_vital_v2/notebook_027.json
mkdir -p runs/replay logs

replay() {
  name=$1; offset=$2
  .venv/bin/python pilot.py run --domain "$DOMAIN" --cycles 3 --backlog --start-notebook "$START" \
    --stimuli data/stimuli_vital.jsonl --stimulus-offset "$offset" --out "runs/replay/$name" > "logs/replay_$name.log" 2>&1 &
}

replay faithful_1 27
replay faithful_2 27
replay faithful_3 27
wait
replay swap_1 150
replay swap_2 153
replay swap_3 156
replay swap_4 159
replay swap_5 162
wait
echo "Replays finished."
