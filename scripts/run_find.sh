#!/usr/bin/env bash
# Experiment 2 (DESIGN.md, amendment 1): problem finding.
# Notebook starts with 8 of the 12 problems; the agent may note new questions and consolidates every 10 cycles.
# Same stimulus blocks as experiment 1: run 1 = articles 1-50, run 2 = 51-100, run 3 = 101-150.
set -uo pipefail
cd "$(dirname "$0")/.."

DOMAIN="neural cellular automata (NCAs): learned local update rules that grow, regenerate and self-organize patterns, and their links to morphogenesis, open-endedness and distributed computation"
mkdir -p runs/find logs

# Wait for experiment 1 to finish, so the two don't compete for API capacity
while pgrep -f "pilot.py run .*runs/main/" > /dev/null; do sleep 30; done

go() {
  name=$1; shift
  .venv/bin/python pilot.py run --domain "$DOMAIN" --cycles 50 --backlog --find-problems \
    --start-notebook data/initial_notebook_nca_8.json --out "runs/find/$name" "$@" > "logs/find_$name.log" 2>&1 &
}

go stim_r1 --stimuli data/stimuli_vital.jsonl --stimulus-offset 0
go stim_r2 --stimuli data/stimuli_vital.jsonl --stimulus-offset 50
go stim_r3 --stimuli data/stimuli_vital.jsonl --stimulus-offset 100
go reflect_r1
go reflect_r2
go reflect_r3
wait

grep -h "Done" logs/find_*.log
echo "Problem-finding runs finished."
