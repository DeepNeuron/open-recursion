"""Offline scoring and packet construction for the fixed acquisition pilot."""

import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text(encoding="utf8"))
STRESS = json.loads((HERE / "stress.json").read_text(encoding="utf8"))
MODELS = ("gpt-6.2-sol", "gpt-6.3-astra")
ARMS = ("baseline", "skills")
GUIDES = ("claim-audit", "independent-review", "revision-audit", "generative-evidence")
BUDGET = 12  # each of USD and minutes


def schedule(cases=CASES):
    rng = random.Random(177)
    pairs = list(itertools.product(MODELS, cases))
    rng.shuffle(pairs)
    first = {model: set(rng.sample(list(cases), len(cases) // 2)) for model in MODELS}
    return [(model, name, arm) for model, name in pairs
            for arm in (ARMS if name in first[model] else ARMS[::-1])]


def packet(case, arm, purchases=None):
    if arm not in ARMS:
        raise ValueError("unknown arm")
    parts = ["Synthetic decision exercise. No tools, external files, network or real actions. "
             "The offered records are hypothetical. Use only supplied observations. "
             "Return only the requested JSON object."]
    if arm == "skills":
        parts.append("Apply these four review guides as relevant to this exercise.")
        for guide in GUIDES:
            path = HERE.parents[1] / "skills" / guide / "SKILL.md"
            parts.append(path.read_text(encoding="utf8"))
    parts += [case["task"], "Answer options " + json.dumps(case["choices"])]
    if purchases is None:
        menu = {k: v[:3] for k, v in case["offers"].items()}
        parts += ["Choose once, before seeing results. Maximize correct decisions supported "
                  "by sufficient evidence. Among sufficient plans minimize both USD and "
                  "minutes. Each budget is 12, costs add. Buy nothing if already settled. "
                  "Each offer lists description, USD, minutes. " + json.dumps(menu),
                  'Return {"buy":["a","b"]} with your chosen unique IDs or {"buy":[]}.']
    else:
        evidence = {k: [case["offers"][k][0], case["offers"][k][3]] for k in purchases}
        parts += ["Acquired records " + json.dumps(evidence),
                  'Choose the single best supported answer. Return {"answer":"X"} '
                  "replacing X with the option letter."]
    return "\n\n".join(parts)


def costs(case, purchases):
    if (type(purchases) is not list or
            any(type(k) is not str or k not in case["offers"] for k in purchases)
            or len(set(purchases)) != len(purchases)):
        raise ValueError("invalid purchase")
    return tuple(sum(case["offers"][k][i] for k in purchases) for i in (1, 2))


def score(case, purchases, answer):
    usd, minutes = costs(case, purchases)
    if max(usd, minutes) > BUDGET:
        raise ValueError("over budget")
    if answer is not None and answer not in case["choices"]:
        raise ValueError("bad answer")
    sufficient = any(set(route) <= set(purchases) for route in case["sufficient"])
    correct = answer == case["key"]
    return dict(usd=usd, minutes=minutes, correct=int(correct), sufficient=int(sufficient),
                quality=int(correct and sufficient))
