#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python audit.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python supplement.py
cp Humility.lean Grid.lean "$tmp/"
python - <<'PY' >> "$tmp/Grid.lean"
import json
from pathlib import Path

prefix, data, plan = (json.loads(Path(name + ".json").read_text())
                      for name in ("prefix", "continuation", "forecast"))
for p, observed, f in zip(prefix, data, plan, strict=True):
    gap = f["case"][2]
    k = p["alarm"]
    if (p["blind"] is not None or k != 5 or p["bits"] != "1"*k
            or f["alarm"] != k or observed["runs"] != f["runs"]
            or f["runs"] != [gap,8] or f["first_zero"] != gap+1):
        raise ValueError("unexpected warning or outcome")
    n = observed["runs"][0]
    print(f"example : Humility.firstStop {n} (Humility.Grid.reply {gap}) := "
          f"(Humility.Grid.forecast {gap} {k} (by decide)).2.1")
PY
for t in needStates exactBudget locked warning sharp noBlindAlarm blindSpot undated \
         fromPosition viaEarly viaLate Grid.toCap Grid.forecast; do
    echo "#print axioms Humility.$t" >> "$tmp/Grid.lean"
done
(
  cd "$tmp"
  lean --version
  lean -DwarningAsError=true -o Humility.olean Humility.lean
  LEAN_PATH=. lean -DwarningAsError=true Grid.lean | tee axioms
  if grep -q sorryAx axioms; then exit 1; fi
)
if [[ $# == 1 ]]; then
    python -B project.py "$1" > "$tmp/projection.json"
    cmp projection.json "$tmp/projection.json"
    echo "LeanDuet agrees"
fi
