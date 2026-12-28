#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/skill_value
python -m calibration.hermes_desk.skill_value.score >/dev/null
lean "$d/SkillValue.lean"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
lean --run "$d/Replay.lean" "$d/responses.csv" >"$tmp"
python - "$tmp" <<'PY'
import json
from pathlib import Path
import sys
from calibration.hermes_desk.skill_value.score import HERE
arms = json.loads((HERE/"scores.json").read_text())["arms"]
expected = {}
for k, r in arms.items():
    pair = r["vs_absent"]
    expected[k] = [r["correct"], pair["wins"], pair["losses"],
                   r["map_pairs"], r["mark_pairs"], r["order_flips"]]
rows = [line.split() for line in Path(sys.argv[1]).read_text().splitlines()]
if len(rows) != 8 or {a:list(map(int, xs)) for a,*xs in rows} != expected:
    raise SystemExit("Lean and Python disagree")
print("Lean replay agrees on 48 counts across eight arms.")
PY
