#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python audit.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
cp Reflection.lean "$tmp/Audit.lean"
python - <<'PY' >> "$tmp/Audit.lean"
import json
from pathlib import Path
data = json.loads(Path("forecast.json").read_bytes())
table = data["model"]["table"]
if len(table) != 8 or any(type(x) is not int or x not in (0, 1) for x in table):
    raise ValueError("invalid table")
print("open JointDiscovery")
print("example : (List.range 8).map joint = " + str(table) + " := by decide")
PY
for name in joint_fits shared_mistake identify nearest_iff reflection earned \
            neither_alone finite_limit unique_axis viaData viaSpec; do
    echo "#print axioms JointDiscovery.$name" >> "$tmp/Audit.lean"
done
lean --version
lean -DwarningAsError=true "$tmp/Audit.lean" | tee "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
if [[ $# == 1 ]]; then
    python -B project.py "$1" > "$tmp/projection.json"
    cmp projection.json "$tmp/projection.json"
    echo "LeanDuet agrees"
fi
