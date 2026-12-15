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

Every backlog run starts from the same initial notebook (`initial_notebook_nca.json`). Three runs per condition. Stimuli come from one fixed file of 200 vital articles: run 1 reads articles 1-50, run 2 reads 51-100, run 3 reads 101-150. Stimuli-only runs read the same blocks as backlog + stimuli runs.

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
