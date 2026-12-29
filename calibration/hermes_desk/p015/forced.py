"""PRE-0013. Separate forced-choice diagnostic on a fresh, crossed response matrix."""
import argparse
import json
import os
import tempfile
from contextlib import ExitStack
from importlib.metadata import version
from pathlib import Path

from ..collect import Agent, WEIGHTS, inference
from .benchmark import (HERE, MODELS, NOTES, RULES, SEATS, check, predict,
                        render, replay, schedule, summarize)
from .collect import ask


def leader(profile):
    """Force one reviewer even when nobody met the absolute threshold."""
    def rank(i):
        score = profile[SEATS[i]]
        return (-(score["hits"] + score["rejects"]), score["unstable"], i)

    return min(range(6), key=rank)


def matrix_plan():
    for i in range(6):
        for task in RULES:
            for note in NOTES.values():
                yield i, task, note


def collect(server, weights, path):
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        urls = {m: stack.enter_context(inference(server, weights, m, port))
                for port, m in enumerate(WEIGHTS, 17301)}
        agents = [Agent(s, m, urls[m]) for s, m in zip(SEATS, MODELS)]
        with path.open("x", encoding="utf-8") as out:
            for i, task, note in matrix_plan():
                answer = ask(agents[i], task, note)
                print(json.dumps(answer, separators=(",", ":")), file=out, flush=True)


def evaluate(matrix_path=HERE / "matrix.jsonl", run_path=HERE / "run.jsonl"):
    main = replay(run_path)
    table = {}
    answers = [json.loads(line) for line in Path(matrix_path).read_text().splitlines()]
    for (i, task, note), answer in zip(matrix_plan(), answers, strict=True):
        table[i, task, note] = check(answer, i, task, note)
    selected, panels = [], {}
    for block, kind, case in schedule():
        if kind == "probe":
            chosen = {task: leader(main["profiles"][block][task]) for task in RULES}
            selected.append({task: SEATS[i] for task, i in chosen.items()})
            continue
        feeds, origins = render(case, kind)
        masks = {"fixed": [], "delegated": [], "no_fallback": []}
        for i, feed in enumerate(feeds):
            note = NOTES[feed.receipt]
            masks["fixed"].append(all(table[i, t, note] is True for t in RULES))
            masks["delegated"].append(all(table[chosen[t], t, note] is True for t in RULES))
        masks["no_fallback"] = masks["delegated"]
        for visibility, roots in (("disclosed", origins), ("masked", "abcdef")):
            pred = predict(feeds, masks, roots)
            key = sum(x >= 300 for x in case[2]) >= 3
            panels.setdefault(kind+"_"+visibility, []).append(dict(key=key, **pred))
    results = {}
    for panel, rows in panels.items():
        summary = summarize(rows)
        results[panel] = dict(forced=summary["scores"]["delegated"], fixed=summary["scores"]["fixed"],
                              wins_losses_ties=summary["wins_losses_ties"]["fixed"])
    return dict(selected=selected, panels=results,
                usage={k: sum(a[k] for a in answers) for k in ("ms", "in_tokens", "out_tokens")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", nargs=3, type=Path, metavar=("SERVER", "WEIGHTS", "NEW_FILE"))
    parser.add_argument("--run", type=Path, default=HERE / "run.jsonl")
    args = parser.parse_args()
    path = HERE / "matrix.jsonl"
    if args.collect:
        replay(args.run)
        collect(*args.collect)
        path = args.collect[2]
    print(json.dumps(evaluate(path, args.run), indent=2))
