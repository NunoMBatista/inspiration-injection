#!/usr/bin/env bash
# Finish the find+reflect runs of experiment 2, which stopped on 15 Dec when the API credit ran out
# (r1, r3) or on a cut-off reply (r2). Each resumes from its last saved notebook.
# Reflection gets no input, so a resumed run sees exactly what an uninterrupted one would.
set -uo pipefail
cd "$(dirname "$0")/.."

DOMAIN="neural cellular automata (NCAs): learned local update rules that grow, regenerate and self-organize patterns, and their links to morphogenesis, open-endedness and distributed computation"

for name in reflect_r1 reflect_r2 reflect_r3; do
  dir="runs/find/$name"
  last=$(ls "$dir"/notebook_*.json | sort | tail -1)       # e.g. runs/find/reflect_r1/notebook_039.json
  n=$((10#$(basename "$last" .json | cut -d_ -f2)))        # 39
  .venv/bin/python pilot.py run --domain "$DOMAIN" --cycles 50 --backlog --find-problems \
    --start-notebook "$last" --first-cycle $((n + 1)) --out "$dir" > "logs/find_${name}_resumed.log" 2>&1 &
done
wait

grep -h "Done" logs/find_*_resumed.log
echo "Problem-finding runs finished."
