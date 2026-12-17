#!/usr/bin/env bash
# Main runs from DESIGN.md: the full 2x2, three runs per condition.
# Run 1 of "plain" and of "backlog + stimuli" already exist from the pilot (runs/nca_plain, runs/nca_backlog_vital_v2).
# Stimulus blocks: run 1 = articles 1-50, run 2 = 51-100, run 3 = 101-150.
set -uo pipefail
cd "$(dirname "$0")/.."

DOMAIN="neural cellular automata (NCAs): learned local update rules that grow, regenerate and self-organize patterns, and their links to morphogenesis, open-endedness and distributed computation"
mkdir -p runs/main logs

# go NAME [extra flags]: one 50-cycle run in the background, output in logs/NAME.log
go() {
  name=$1; shift
  .venv/bin/python pilot.py run --domain "$DOMAIN" --cycles 50 --out "runs/main/$name" "$@" > "logs/$name.log" 2>&1 &
}

# Wave 1
go plain_r2
go plain_r3
go stimonly_r1 --stimuli data/stimuli_vital.jsonl --stimulus-offset 0
go stimonly_r2 --stimuli data/stimuli_vital.jsonl --stimulus-offset 50
go stimonly_r3 --stimuli data/stimuli_vital.jsonl --stimulus-offset 100
wait

# Wave 2
go reflect_r1 --backlog --start-notebook data/initial_notebook_nca.json
go reflect_r2 --backlog --start-notebook data/initial_notebook_nca.json
go reflect_r3 --backlog --start-notebook data/initial_notebook_nca.json
go backstim_r2 --backlog --start-notebook data/initial_notebook_nca.json --stimuli data/stimuli_vital.jsonl --stimulus-offset 50
go backstim_r3 --backlog --start-notebook data/initial_notebook_nca.json --stimuli data/stimuli_vital.jsonl --stimulus-offset 100
wait

grep -h "Done" logs/*.log
echo "All runs finished."
