#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
lean --version
lean -DwarningAsError=true Lived.lean > "$tmp/axioms.txt"
if grep -q 'sorryAx' "$tmp/axioms.txt"; then exit 1; fi
cmp axioms.txt "$tmp/axioms.txt"
for job in audit challenge; do
  python "$job.py" > "$tmp/$job.json"
  cmp "$job.json" "$tmp/$job.json"
done
python - <<'PY'
import json
from pathlib import Path
import re
lean = Path("Lived.lean").read_text()
out = json.loads(Path("audit.json").read_text())
for key in ["ring", "line"]:
    rows = lean.split(f"def {key} : List Bin := [", 1)[1].split("]", 1)[0]
    table = [(int(x), int(y)) for x, y in re.findall(r"\((\d+),(\d+)\)", rows)]
    assert table == [(c['do'], c['watch']) for c in out[key]['cells']]
    assert tuple(map(sum, zip(*table))) == (540, 1350)
PY
echo "Affinity II proofs, ring and line replays, and independent tree counts passed"
