#!/usr/bin/env bash
# Post-panel corollary. Leave the registered replay and data intact.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -B - <<'PY'
from collections import Counter
import json
from pathlib import Path
import reader
import simulator

# Predict the two aggregate failures without recomputing any posterior.
cases = Counter()
for world in simulator.worlds():
    rows = tuple(simulator.pulse(world, i) for i in range(3))
    _, mandatory, _ = reader.split(rows)
    if len(mandatory) > 1:
        cases["single_contradiction"] += 1
    elif len(simulator.truth(world)) > 1:
        cases["single_false_certainty"] += 1
    else:
        cases["correct"] += 1
record = json.loads(Path("report.json").read_text())
for key in ("single_contradiction", "single_false_certainty"):
    if cases[key] != record["counts"][key]:
        raise ValueError(key)
print(dict(cases))
PY
cp Order.lean Ontology.lean "$tmp/"
cd "$tmp"
export LEAN_PATH=.
lean -DwarningAsError=true -o Order.olean Order.lean
for name in minimalFits onlyCandidate narrowPossible isolationRefutes wrongCertainty; do
    echo "#print axioms Provisional.$name" >> Ontology.lean
done
lean -DwarningAsError=true Ontology.lean | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
