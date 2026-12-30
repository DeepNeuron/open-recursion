#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true Routes.lean
cp Language.lean "$tmp/Audit.lean"
for name in no_exchange mutual_view assemble sound_answer repair repaired_claim \
            involution two_unasked neither_alone no_uniform_pair balance decode \
            retained language_gain move_anchor; do
    echo "#print axioms Mutual.$name" >> "$tmp/Audit.lean"
done
lean -DwarningAsError=true "$tmp/Audit.lean" | tee "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
python evaluate.py
python panel.py > "$tmp/report.json"
cmp "$tmp/report.json" report.json
python - <<'PY'
from hashlib import sha256
from pathlib import Path
import inverse, json, panel
r = json.loads(Path("projection.json").read_text())
if (r["routes_sha256"] != sha256(Path("Routes.lean").read_bytes()).hexdigest()
        or r["comparisons"] != 3 or r["slots"] != {"alpha":[4,7],"beta":[5,8],"gamma":[6,9]}):
    raise ValueError("unexpected projection")
n = inverse.verify(panel.trials)
if n != 6912:
    raise ValueError(n)
print(n, "cases verified")
PY
if [[ $# == 1 ]]; then
    python -B evaluate.py "$1" > "$tmp/projection.json"
    cmp projection.json "$tmp/projection.json"
    echo "Fresh LeanDuet projection agrees"
fi
