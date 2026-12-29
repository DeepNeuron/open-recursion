"""Generate a fixed synthetic example for the two offline skill CLIs."""

import argparse
import json


ASSIGNED = tuple(f"case-{i:02}" for i in range(1, 11))
BASELINE = {"successes": 8, "trials": 10, "unknown": 0}
FIXTURE = "completed-only/v1"


def review(run_id):
    return {
        "id": f"check-{run_id}", "target": "candidate/v1", "complete": True,
        "nodes": {
            "run": {"kind": "run", "ref": run_id},
            "builder": {"kind": "artifact", "ref": FIXTURE},
            "export": {"kind": "execute", "inputs": ["run", "builder"]},
            "rate": {"kind": "calculate", "inputs": ["export"]},
            "claim": {"kind": "verdict", "inputs": ["rate"]},
        },
    }


def example():
    pair = {"left": review("run-A"), "right": review("run-B")}
    coverage, rates = [], []
    for check, timeouts in zip(pair.values(), [("case-09", "case-10"),
                                               ("case-03", "case-07")]):
        run_id = check["nodes"]["run"]["ref"]
        outcomes = {case: "timeout" if case in timeouts else "pass" for case in ASSIGNED}
        # Deliberate bug shared by both runs. The scorer sees only completions.
        scored = [case for case in ASSIGNED if outcomes[case] != "timeout"]
        missing = sorted(set(ASSIGNED) - set(scored))
        wins = sum(outcomes[case] == "pass" for case in scored)
        coverage.append({"run": run_id, "builder": FIXTURE, "outcomes": outcomes,
                         "scored": scored, "omitted": missing})
        # Audit each run separately. Only the first row uses the biased export.
        for label, trials, unknown in [
            ("export", len(scored), 0),
            ("plan", len(ASSIGNED), 0),
            ("unknown", len(ASSIGNED), len(missing)),
        ]:
            rates.append({
                "id": f"{run_id}/{label}",
                "claim": "Candidate success increased by 20 percentage points.",
                "source": f"Synthetic {run_id}, {label} denominator",
                "baseline": BASELINE,
                "candidate": {"successes": wins, "trials": trials, "unknown": unknown},
                "unit": "percentage_points", "change": 20,
            })
    return {"coverage": {"assigned": ASSIGNED, "runs": coverage},
            "pair": pair, "rates": rates}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section", choices=["coverage", "pair", "rates"])
    print(json.dumps(example()[parser.parse_args().section], indent=2))
