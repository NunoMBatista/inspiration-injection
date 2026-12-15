# Can an LLM be randomly inspired?

Research ideas often seem to come out of nowhere. You read something unrelated, a talk, a news story, a Wikipedia page, and suddenly it clicks with a problem you've been stuck on. But it only clicks because you were already stuck on something. Feynman's advice was to keep a dozen favourite problems in mind at all times, so that every new trick you hear can be tested against them.

LLMs are often called recombination machines that can solve well-posed problems but can't find good ones. There's some evidence for this, and also evidence that feeding LLMs random inputs barely helps them (it helps humans a lot). My guess is that the missing piece is the backlog. A model with nothing unresolved has nothing for a random input to collide with.

So the experiment is simple. Give a model a notebook of open problems it cares about, no goal other than finding interesting problems (in the spirit of Stanley and Lehman's *Why Greatness Cannot Be Planned*), and a stream of random Wikipedia articles. Every cycle it reads one article and says whether it connects to anything. Most of the time the honest answer is no. Then compare what it ends up with against a model that just proposes problems with no memory and no inputs.

## What happened so far

This is a pilot on neural cellular automata, with Claude Opus 5.5 and 50 cycles per condition.

The first version used fully random Wikipedia pages (mostly people, places and sports seasons) and a yes/no "did this give you a new insight?" question. It said no 50 times out of 50, and its notebook never changed.

The second version used Wikipedia's core concept articles and a graded answer: nothing, faint hunch, concrete idea, or "this changes the problem". It said nothing 31 times, faint hunch 14 times and concrete idea 5 times. The interesting part was that hunches stacked up. An article on irrigation (soil slowly salting until crops collapse) became a hunch about why trained NCAs drift and die after thousands of steps. Seventeen cycles later, Venus (heat building up until the whole surface resurfaces) turned it into a specific hypothesis, then climate tipping points added an early-warning test, and metabolism suggested a fix. None of those articles mention cellular automata.

That's an anecdote, not a result. Things still to do:

- a control where the model gets the same thinking time but no articles, to check the hunches come from the inputs at all
- several runs per condition, rated blind by people who know the field
- replaying a chain with one article swapped out, to see if the idea still appears

## Running it

```bash
uv venv .venv && uv pip install -p .venv -r requirements.txt
ant auth login                      # or set ANTHROPIC_API_KEY
.venv/bin/python pilot.py fetch-stimuli --source vital --n 200 --out stimuli_vital.jsonl
./run_nca_pilot.sh
```

`pilot.py` is the whole thing. `run` takes `--backlog` and `--stimuli` to switch the two ingredients on and off, `--start-notebook` and `--stimulus-offset` to replay from any saved point, and `export` makes a shuffled rating sheet with the answer key in a separate file.
