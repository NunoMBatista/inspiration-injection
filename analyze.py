"""Process measures from DESIGN.md: connection levels per run (H2), replay outcomes (H3) and cost.

Usage: .venv/bin/python analyze.py
"""

import json
from collections import Counter
from pathlib import Path

# Run folders per condition (run 1 of plain and backlog+stimuli come from the pilot)
CONDITIONS = {
    "plain": ["runs/nca_plain", "runs/main/plain_r2", "runs/main/plain_r3"],
    "stimuli-only": ["runs/main/stimonly_r1", "runs/main/stimonly_r2", "runs/main/stimonly_r3"],
    "reflect": ["runs/main/reflect_r1", "runs/main/reflect_r2", "runs/main/reflect_r3"],
    "backlog+stimuli": ["runs/nca_backlog_vital_v2", "runs/main/backstim_r2", "runs/main/backstim_r3"],
}

# Words that mark the periodic-collapse idea the Venus article triggered in the original run
COLLAPSE_IDEA = ["oscillat", "periodic", "relaxation", "integrate-and-fire", "resurfac", "sawtooth", "recurrent collapse"]


def load_log(run):
    return [json.loads(line) for line in open(Path(run) / "log.jsonl")]


def levels(run):
    """Counter of levels 0-3 for a backlog run (refusals counted separately)."""
    return Counter(e["result"]["level"] if e["result"] != "refused" else "refused" for e in load_log(run))


def cost(run):
    path = Path(run) / "usage.json"
    return json.load(open(path))["cost_usd"] if path.exists() else None


print("H2: share of cycles with a connection (level >= 1), backlog conditions")
for condition in ["reflect", "backlog+stimuli"]:
    for run in CONDITIONS[condition]:
        if not (Path(run) / "log.jsonl").exists():
            continue
        c = levels(run)
        n = sum(c.values())
        connected = sum(v for k, v in c.items() if k in (1, 2, 3))
        print(f"  {condition:16} {Path(run).name:22} {connected:2}/{n} connected   levels {dict(sorted(c.items(), key=str))}")

print("\nH3: does the periodic-collapse idea appear in the replays from cycle 27?")
for run in sorted(Path("runs/replay").glob("*")):
    if not (run / "log.jsonl").exists():
        continue
    hits = []
    for e in load_log(run):
        r = e["result"]
        if r != "refused" and r["level"] >= 1 and any(w in r["note"].lower() for w in COLLAPSE_IDEA):
            hits.append(f"cycle {e['cycle']} ({e['stimulus']['title']}, level {r['level']})")
    titles = ", ".join(e["stimulus"]["title"] for e in load_log(run))
    print(f"  {run.name:12} [{titles}]  ->  {'; '.join(hits) if hits else 'no'}")

print("\nCost (runs with usage logging)")
total = 0
for condition, runs in CONDITIONS.items():
    costs = [cost(r) for r in runs if cost(r) is not None]
    total += sum(costs)
    print(f"  {condition:16} {costs}")
replay_costs = [cost(r) for r in Path("runs/replay").glob("*") if cost(r) is not None]
total += sum(replay_costs)
print(f"  replays          {round(sum(replay_costs), 2)}\n  total logged     ${round(total, 2)}")
