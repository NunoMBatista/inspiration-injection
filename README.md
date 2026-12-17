# Can an LLM be randomly inspired?

Research ideas often seem to come out of nowhere. You read something unrelated, a talk, a news story, a Wikipedia page, and suddenly it clicks with a problem you've been stuck on. But it only clicks because you were already stuck on something. Feynman's advice was to keep a dozen favourite problems in mind at all times, so that every new trick you hear can be tested against them.

Cognitive science has a name for this: opportunistic assimilation, the "prepared mind" view of insight (Seifert et al., 1995). Unsolved problems stay open in memory, and things you run into by chance later can get attached to them. Moss, Kotovsky and Cagan (2007) showed it in the lab: hints hidden in an unrelated task, given between attempts at unsolved problems, helped people solve them, mostly without people noticing the link. Random input on its own does much less. Exposing 592 people to random Wikipedia pages gave no improvement on creative tasks (Malthouse et al., 2022).

LLMs are often called recombination machines that can solve well-posed problems but can't find good ones, and random inputs barely help them either: random cross-domain sources raised originality for humans but showed little benefit for LLMs (Liu et al., 2026). My guess is that what's missing is the open problems. A chatbot has nothing unresolved, so a random input has nothing to attach to. This project is a test of opportunistic assimilation in an LLM: give it the open problems, then feed it chance.

So the experiment is simple. The model keeps a notebook: a file with up to 12 open problems it cares about, each with what it currently understands, what still confuses it, and any half-formed hunches it has picked up along the way. The notebook is the model's memory between cycles. It has no goal other than finding interesting problems (in the spirit of Stanley and Lehman's *Why Greatness Cannot Be Planned*), and it gets a stream of random Wikipedia articles. Every cycle it reads one article next to its notebook and says whether it connects to anything. Most of the time the honest answer is no. Then compare what it ends up with against a model that just proposes problems with no memory and no inputs.

## The analogy

Pease et al. (2013) break computational serendipity into parts, and the setup maps onto them one to one:

| Serendipity (Pease et al., 2013) | Here |
|---|---|
| prepared mind, including a "store of unsolved problems" | the notebook |
| a trigger that "arises partially due to chance" | one random Wikipedia article per cycle |
| the trigger is "reclassified as interesting" | the model rates the article 0-3 against its problems |
| a bridge (analogy, abduction, blending) | the hunch note explaining the connection |
| focus shift | a level-3 rating that rewrites a problem |
| the result is judged useful by external sources | blind ratings of the final problems by people who know the field |

The analogy breaks in two places. In people the matching happens without effort and often without awareness (Moss et al.), while here the model is asked outright, every cycle, whether the article connects. And Moss et al. planted hints that were relevant by design, while these articles are drawn at random. The second difference is the point: the question is whether open problems make random input useful.

## What happened so far

This is a pilot on neural cellular automata, with Claude Opus 5.5 and 50 cycles per condition.

The first version used fully random Wikipedia pages (mostly people, places and sports seasons) and a yes/no "did this give you a new insight?" question. It said no 50 times out of 50, and its notebook never changed.

The second version used Wikipedia's core concept articles and a graded answer: nothing, faint hunch, concrete idea, or "this changes the problem". It said nothing 31 times, faint hunch 14 times and concrete idea 5 times. The interesting part was that hunches stacked up. An article on irrigation (soil slowly salting until crops collapse) became a hunch about why trained NCAs drift and die after thousands of steps. Seventeen cycles later, Venus (heat building up until the whole surface resurfaces) turned it into a specific hypothesis, then climate tipping points added an early-warning test, and metabolism suggested a fix. None of those articles mention cellular automata.

To check that Venus actually caused its step, I restored the notebook from just before it and ran three more cycles, eight times. With the original articles, the build-up-and-collapse idea came back 3 out of 3 times. With five different sets of articles in place of Venus and the two after it, it came back 0 out of 5 times. The other articles produced their own, different hunches. So in this one chain, the idea depends on the specific article.

That's still one chain in one run. The full design, fixed before the main runs, is in [DESIGN.md](DESIGN.md): all four combinations of notebook on/off and articles on/off, three runs each, a thinking-time control (notebook, no articles), and blind ratings. A second experiment tests problem finding: the model starts with 8 problems and may add its own. The runs are mostly done; results come after the blind ratings.

## References

- Liu, Q. E., Dubova, M., Conklin, H., Harada, T., & Griffiths, T. L. (2026). Assessing the effect of cross-domain mapping on creativity in humans and large language models. arXiv:2603.19087.
- Malthouse, E., Liang, Y., Russell, S., & Hills, T. (2022). The influence of exposure to randomness on lateral thinking in divergent, convergent, and creative search. *Cognition*, 218, 104937.
- Moss, J., Kotovsky, K., & Cagan, J. (2007). The influence of open goals on the acquisition of problem-relevant information. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 33(5), 876–891.
- Pease, A., Colton, S., Ramezani, R., Charnley, J., & Reed, K. (2013). A discussion on serendipity in creative systems. *Proceedings of the Fourth International Conference on Computational Creativity (ICCC)*.
- Seifert, C. M., Meyer, D. E., Davidson, N., Patalano, A. L., & Yaniv, I. (1995). Demystification of cognitive insight: Opportunistic assimilation and the prepared-mind perspective. In R. J. Sternberg & J. E. Davidson (Eds.), *The Nature of Insight*. MIT Press.
- Stanley, K. O., & Lehman, J. (2015). *Why Greatness Cannot Be Planned: The Myth of the Objective*. Springer.

## Files

| | |
|---|---|
| `pilot.py` | the whole experiment: fetch articles, run one condition, export a blind rating sheet |
| `analyze.py` | connection levels per run, replay outcomes, cost |
| `DESIGN.md` | hypotheses, conditions and measures, fixed before the main runs, plus dated amendments |
| `data/` | the two starting notebooks and the exact article sets every run used |
| `scripts/` | the shell scripts that ran the pilot, the main runs, the replays and the problem-finding runs |

The articles in `data/` are Wikipedia extracts (CC BY-SA 4.0). Run outputs stay out of the repo until the blind ratings are done.

## Running it

```bash
uv venv .venv && uv pip install -p .venv -r requirements.txt
ant auth login                      # or set ANTHROPIC_API_KEY
bash scripts/run_pilot.sh
```

`run` takes `--backlog` and `--stimuli` to switch the two ingredients on and off, `--start-notebook` and `--stimulus-offset` to replay from any saved point, and `--find-problems` to let the model add new problems of its own. `fetch-stimuli` downloads a fresh article set if you want different articles.
