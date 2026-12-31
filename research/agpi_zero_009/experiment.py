"""Replay from this directory with python experiment.py."""
import json
from ecology import WORLDS, population, solve


def report():
    worlds = {name: solve(4, name) for name in WORLDS}
    optimum = worlds["primary"]["loss"]
    arms = {}
    for label in ("selected", "neutral"):
        rows = [population(i, label == "selected") for i in range(32)]
        arms[label] = {"by_seed": rows, "optimal": sum(r["loss"] == optimum for r in rows),
                       "joint": sum(r["joint"] for r in rows)}
    return {"worlds": worlds, "populations": arms,
            "late": [solve(k)["loss"] for k in range(1, 5)],
            "advance": [solve(k, advance=True) for k in range(1, 5)]}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
