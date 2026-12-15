"""Pilot: does a persistent problem backlog make random stimuli useful to an LLM?

Three subcommands:
  fetch-stimuli  download N random Wikipedia summaries once, so every condition sees the same stream
  run            run one condition (flags --backlog / --stimuli give the 2x2 design)
  export         pool the final problems of several runs into a shuffled, blind rating sheet
"""

import argparse
import csv
import json
import random
import time
from pathlib import Path

import anthropic
import requests
from pydantic import BaseModel

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()


# ---------- Output schemas (the model must answer in these shapes) ----------

class Problem(BaseModel):
    id: str
    question: str
    why_it_matters: str
    current_understanding: str
    open_confusions: str  # what still bothers the agent: the "hooks" a stimulus can catch on
    hunches: list[str] = []  # small half-formed notes collected from stimuli, so ideas can build up over time


class Notebook(BaseModel):
    problems: list[Problem]


class Collision(BaseModel):
    level: int        # 0 = nothing, 1 = faint hunch, 2 = concrete partial idea, 3 = changes how I see the problem
    problem_id: str   # which problem it touches, "" for level 0
    note: str         # the hunch or idea, "" for level 0


class Idea(BaseModel):
    question: str
    why_it_matters: str


class FinalProblem(BaseModel):
    question: str
    why_it_matters: str


class Final(BaseModel):
    problems: list[FinalProblem]


# ---------- Prompts ----------

def system_prompt(domain):
    return (
        f"You are a researcher in {domain}. Your only goal is to find research problems "
        "that are genuinely interesting and important, problems an expert would be glad to work on. "
        "There is no other objective: follow what seems interesting, and treat dead ends as stepping stones."
    )

BACKLOG_RULES = (
    "You keep a notebook of at most 12 open problems you care about (as Feynman kept his favourite problems). "
    "For each one you record your current understanding and what still confuses you. "
    "You may refine, split, merge, drop or replace problems, but change them only for a real reason."
)

LEVELS = (
    "Rate the strongest connection to one of your problems:\n"
    "0 = nothing connects (common, and fine)\n"
    "1 = a faint hunch: something possibly worth remembering, not yet clear\n"
    "2 = a concrete partial idea: a specific angle, mechanism or experiment for a problem\n"
    "3 = it changes how you see a problem: its question or understanding should be rewritten\n"
    "Read your earlier hunches too: an input can complete a hunch you noted before. "
    "Do not force connections; a decorative analogy is worse than a 0. "
    "For levels 1-3, give the problem id and write the note so it makes sense on its own later."
)

STIMULUS_RULES = "You just came across the text above. " + LEVELS
REFLECT_RULES = "Think about your notebook for a while, with no new input. " + LEVELS

REWRITE_RULES = (
    "You decided this changes how you see problem {pid}:\n{note}\n\n"
    "Return the updated notebook. Rewrite that problem (or split, merge or replace problems if that is really "
    "warranted), keep hunches that are still relevant, and leave the other problems as they are."
)


def ask(domain, prompt, schema):
    """One structured call. Returns the parsed object, or None if the model declined."""
    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        system=system_prompt(domain),
        messages=[{"role": "user", "content": prompt}],
        output_format=schema,
        output_config={"effort": "high"},
        # On a safety decline, retry on the model Anthropic recommends for that category
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        return None
    return response.parsed_output


# ---------- Subcommand: fetch-stimuli ----------

WIKI = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "stimulus-pilot/0.1 (research prototype)"}


def wiki_get(params):
    # Wikipedia rate-limits fast clients (HTTP 429): wait as long as it asks, then try again
    for attempt in range(6):
        response = requests.get(WIKI, params={**params, "format": "json"}, headers=HEADERS, timeout=30)
        if response.status_code != 429:
            break
        wait = int(response.headers.get("Retry-After", 30))
        print(f"  rate-limited, waiting {wait}s")
        time.sleep(wait)
    response.raise_for_status()
    time.sleep(2)
    return response.json()


def vital_titles():
    """The ~1,000 Level-3 vital articles: core concepts across all fields, chosen by Wikipedia editors."""
    titles, params = [], {"action": "query", "titles": "Wikipedia:Vital_articles/Level_3",
                          "prop": "links", "plnamespace": 0, "pllimit": "max"}
    while True:
        data = wiki_get(params)
        page = next(iter(data["query"]["pages"].values()))
        titles += [link["title"] for link in page.get("links", [])]
        if "continue" not in data:
            return titles
        params = {**params, **data["continue"]}


def fetch_stimuli(args):
    extract = {"prop": "extracts", "exintro": 1, "explaintext": 1, "exlimit": 20}
    stimuli = []

    if args.source == "random":
        # Fully random articles: mostly people, places and sports. One request gives 20.
        while len(stimuli) < args.n:
            pages = wiki_get({"action": "query", "generator": "random", "grnnamespace": 0, "grnlimit": 20, **extract})
            stimuli += [{"title": p["title"], "text": p["extract"]} for p in pages["query"]["pages"].values() if p.get("extract")]
            print(f"{min(len(stimuli), args.n)}/{args.n}")
    else:
        # A random sample of vital articles (shuffled, so the order is random too)
        titles = random.sample(vital_titles(), min(args.n + 20, 900))  # a few spare in case some lack intro text
        for i in range(0, len(titles), 20):
            pages = wiki_get({"action": "query", "titles": "|".join(titles[i:i + 20]), "redirects": 1, **extract})
            stimuli += [{"title": p["title"], "text": p["extract"]} for p in pages["query"]["pages"].values() if p.get("extract")]
            print(f"{min(len(stimuli), args.n)}/{args.n}")
            if len(stimuli) >= args.n:
                break
        random.shuffle(stimuli)  # the API returns each batch in alphabetical order

    # Write only at the end, so a failed fetch never leaves a half-written file
    with open(args.out, "w") as f:
        for item in stimuli[:args.n]:
            f.write(json.dumps(item) + "\n")


# ---------- Subcommand: run ----------

def run(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stimuli = [json.loads(line) for line in open(args.stimuli)] if args.stimuli else []
    stimuli = stimuli[args.stimulus_offset:]
    if args.stimuli and len(stimuli) < args.cycles:
        raise SystemExit(f"Only {len(stimuli)} stimuli left for {args.cycles} cycles.")

    config = {k: v for k, v in vars(args).items() if k != "func"}  # func is the subcommand handler, not a setting
    json.dump(config, open(out / "config.json", "w"), indent=2)
    log = open(out / "log.jsonl", "a")

    if args.backlog:
        # Start from a saved notebook (for counterfactual replay) or write a fresh one
        if args.start_notebook:
            notebook = Notebook.model_validate_json(open(args.start_notebook).read())
        else:
            notebook = ask(args.domain, BACKLOG_RULES + "\n\nWrite your initial notebook of 12 open problems.", Notebook)
        (out / "notebook_000.json").write_text(notebook.model_dump_json(indent=2))
    else:
        ideas = []  # stateless conditions just accumulate independent ideas

    for cycle in range(1, args.cycles + 1):
        stimulus = stimuli[cycle - 1] if stimuli else None
        stimulus_text = f"You just came across this:\n\n# {stimulus['title']}\n{stimulus['text']}\n\n" if stimulus else ""

        if args.backlog:
            rules = STIMULUS_RULES if stimulus else REFLECT_RULES
            prompt = (f"{BACKLOG_RULES}\n\nYour notebook:\n{notebook.model_dump_json(indent=2)}\n\n"
                      f"{stimulus_text}{rules}")
            result = ask(args.domain, prompt, Collision)
            problems = {p.id: p for p in notebook.problems}

            if result and result.level in (1, 2) and result.problem_id in problems:
                # Small notes are filed by code: cheap, and the rest of the notebook stays untouched
                source = stimulus["title"] if stimulus else "reflection"
                problems[result.problem_id].hunches.append(f"[cycle {cycle}, {source}, level {result.level}] {result.note}")
            elif result and result.level == 3:
                # Only a level-3 insight rewrites the notebook (a second call)
                rewrite = ask(args.domain, prompt + "\n\n" + REWRITE_RULES.format(pid=result.problem_id, note=result.note), Notebook)
                if rewrite is not None:
                    notebook = Notebook(problems=rewrite.problems[:12])

            (out / f"notebook_{cycle:03d}.json").write_text(notebook.model_dump_json(indent=2))
            entry = {"cycle": cycle, "stimulus": stimulus, "result": result.model_dump() if result else "refused"}
            flag = f"level {result.level} {result.problem_id}" if result else "refused"
        else:
            prompt = f"{stimulus_text}Propose one research problem worth working on."
            result = ask(args.domain, prompt, Idea)
            if result is not None:
                ideas.append(result)
            entry = {"cycle": cycle, "stimulus": stimulus, "result": result.model_dump() if result else "refused"}
            flag = "-"

        log.write(json.dumps(entry) + "\n")
        log.flush()
        print(f"cycle {cycle}/{args.cycles}  {stimulus['title'] if stimulus else ''}  {flag}")

    # Same final selection step for every condition: pick the 5 best from what was accumulated
    pool = notebook.model_dump_json(indent=2) if args.backlog else json.dumps([i.model_dump() for i in ideas], indent=2)
    final = ask(args.domain, f"Here is everything you have:\n{pool}\n\nSelect the 5 most interesting and important "
                             "research problems. Restate each clearly and on its own.", Final)
    (out / "final.json").write_text(final.model_dump_json(indent=2))
    print(f"Done. Final problems in {out / 'final.json'}")


# ---------- Subcommand: export ----------

def export(args):
    rows = []
    for run_dir in args.runs:
        for p in json.load(open(Path(run_dir) / "final.json"))["problems"]:
            rows.append({"run": run_dir, "question": p["question"], "why_it_matters": p["why_it_matters"]})
    random.shuffle(rows)

    # Rating sheet hides which run each problem came from; the key file maps it back
    with open(args.sheet, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "question", "why_it_matters", "novelty_1to5", "significance_1to5", "feasibility_1to5"])
        for i, r in enumerate(rows, 1):
            w.writerow([i, r["question"], r["why_it_matters"], "", "", ""])
    with open(args.key, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "run"])
        for i, r in enumerate(rows, 1):
            w.writerow([i, r["run"]])
    print(f"{len(rows)} items -> {args.sheet} (key in {args.key})")


# ---------- CLI ----------

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = parser.add_subparsers(required=True)

p = sub.add_parser("fetch-stimuli")
p.add_argument("--source", choices=["vital", "random"], default="vital",
               help="vital = core concept articles; random = any article (mostly people, places, sports)")
p.add_argument("--n", type=int, default=200)
p.add_argument("--out", default="stimuli.jsonl")
p.set_defaults(func=fetch_stimuli)

p = sub.add_parser("run")
p.add_argument("--domain", required=True, help='e.g. "machine learning for protein design"')
p.add_argument("--cycles", type=int, default=50)
p.add_argument("--backlog", action="store_true", help="keep a persistent notebook of open problems")
p.add_argument("--stimuli", help="stimuli.jsonl; omit for the no-stimulus conditions")
p.add_argument("--stimulus-offset", type=int, default=0, help="skip the first k stimuli (for replay)")
p.add_argument("--start-notebook", help="notebook_XXX.json to start from (for counterfactual replay)")
p.add_argument("--out", required=True, help="output folder for this run")
p.set_defaults(func=run)

p = sub.add_parser("export")
p.add_argument("runs", nargs="+", help="run folders to pool")
p.add_argument("--sheet", default="rating_sheet.csv")
p.add_argument("--key", default="rating_key.csv")
p.set_defaults(func=export)

args = parser.parse_args()
args.func(args)
