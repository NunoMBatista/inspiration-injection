# Design (fixed 15 Dec 2026, before the main runs)

This is written before running anything beyond the pilot, so the analysis can't drift toward whatever looks good.

## History

Pilot v1 used fully random Wikipedia pages and a yes/no insight question. It gave 0 insights in 50 cycles. I then changed two things at once: concept articles instead of random pages, and a graded 0-3 answer with stored hunches. That change was made after seeing v1, so v1 is reported as a negative result and v2 is the design from here on. The single v2 run already done counts as run 1 of the backlog + stimuli condition.

## Hypotheses

- **H1 (main).** Stimuli improve the rated quality of final problems more when the agent has a backlog than when it doesn't (a backlog × stimuli interaction).
- **H2 (process).** With a backlog, reading articles produces more connections (level 1 or higher) than the same number of cycles spent reflecting with no input. If this fails, the hunches come from thinking time, not from the inputs.
- **H3 (causal).** For the strongest idea chains, swapping out the article that triggered a step makes that idea disappear in most replays.

## Conditions

All four use Claude Opus 5.5, effort high, 50 cycles, domain "neural cellular automata", and the same final step (pick the 5 best problems).

| | no stimuli | stimuli |
|---|---|---|
| no backlog | **plain**: propose one problem per cycle | **stimuli-only**: read an article, propose one problem |
| backlog | **reflect**: think about the notebook, graded 0-3 | **backlog + stimuli**: read an article, graded 0-3 |

Every backlog run starts from the same initial notebook (`data/initial_notebook_nca.json`). Three runs per condition. Stimuli come from one fixed file of 200 vital articles: run 1 reads articles 1-50, run 2 reads 51-100, run 3 reads 101-150. Stimuli-only runs read the same blocks as backlog + stimuli runs.

## Measures

- Blind ratings of the final problems (novelty, significance, feasibility, 1-5). All final problems from all runs go into one shuffled sheet, with the answer key kept separate. Pilot rater: me. Paper: at least three NCA researchers.
- Per run: counts of levels 0-3 and the number of hunches (backlog conditions only).
- Token usage and cost per run.

## Analysis

H1: with 3 runs × 5 problems per condition, report condition means with run-level spread, and fit `rating ~ backlog * stimuli + (1 | rater) + (1 | run)` once there are several raters. Pilot-scale numbers are treated as descriptive only.
H2: compare the share of cycles at level ≥1 between backlog + stimuli and reflect, per run.
H3: for the cycle-28 step of the v2 chain (Venus), restore the notebook from cycle 27, give 5 different articles from outside the main blocks, and run 3 cycles each. Count how many replays still produce the periodic-collapse idea, judged blind by keyword and by me.

## What would count as a negative result

H1 fails if backlog + stimuli is not visibly better than both reflect and stimuli-only. H2 fails if reflect produces connections at a similar rate. Either outcome gets reported.

## Amendment 1 (15 Dec 2026, 16:35, during the main runs, before any problem-finding run)

**Why.** In the pilot, the backlog agent's final problems were all versions of the 12 problems it wrote at the start. The articles gave it new hypotheses and experiments for those problems, but it never asked a new question. Experiment 1 therefore tests opportunistic assimilation for *problem solving*: new angles on open problems. The project also cares about *problem finding*, so it gets its own experiment. Experiment 1 is unchanged.

**New rating column (both experiments).** Each final problem is also rated as: known problem / new angle on a known problem / new problem. This was added after the design was fixed and is reported as such.

**Experiment 2: problem finding.** Same model, domain, 50 cycles and stimulus blocks as experiment 1. Two conditions, three runs each:

- **find + stimuli**: notebook + one article per cycle
- **find + reflect**: notebook, no articles

Differences from experiment 1:
- Every cycle the agent may also write one *new question* not already in its notebook. These wait as candidates.
- Every 10 cycles a consolidation step lets the agent turn candidates or hunches into new problems, or replace or merge problems, keeping at most 12. Every new problem records its origin (the cycles and articles it came from).
- The starting notebook has 8 of the original 12 problems (chosen at random with a fixed seed: `data/initial_notebook_nca_8.json`), so there are free slots. The 4 left out (regeneration basins, open-endedness, limits of local computation, control interfaces) act as a check: if they come back as "new", the agent is rediscovering known themes.

**Hypothesis H4.** find + stimuli produces more new problems than find + reflect, and its new problems are rated as more novel. Each new problem's origin should trace back to specific articles, and replay (as in H3) can test the strongest ones.

**Measures.** New problems per run (added at consolidations, with origin), candidate questions per run, how many of the 4 left-out problems reappear, and blind ratings (including the new column) of the final problems.

**Negative result.** H4 fails if reflection produces as many new problems, and as novel, as articles do.

## Amendment 2 (15 Dec 2026, ~16:45 UTC): implementation fix, no design change

reflect_r3 crashed at cycle 15: a level-3 rewrite returns the whole notebook, and reflection notebooks had grown past the 16,000-token output limit, so the JSON came back truncated. We raised the output limit to 64,000 tokens and resumed the run from its cycle-14 notebook (`--first-cycle 15`). Without stimuli, the resumed run sees exactly what an uninterrupted run would. Its `usage.json` counts only the resumed part. Experiment 2 had not started yet and runs with the new limit. If reflect_r1 or reflect_r2 crash the same way, they are resumed the same way.

## Amendment 3 (15 Dec 2026, evening): interrupted problem-finding runs, no design change

The API credit ran out during experiment 2. All three find+stimuli runs finished. find+reflect r1 and r3 stopped at cycles 39 and 21 when requests were refused. r2 crashed at cycle 10, when a consolidation reply came back cut off at about 8,000 tokens, well under the output limit (likely long thinking; not confirmed). `ask` now retries once when a reply can't be parsed. The three runs resume from their last saved notebooks once the credit refills (`scripts/run_find_resume.sh`), the same way as in Amendment 2. Costs for the interrupted parts were not logged.
