#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
lean --version
lean -DwarningAsError=true Experience.lean > "$tmp/axioms.txt"
if grep -q 'sorryAx' "$tmp/axioms.txt"; then exit 1; fi
cmp axioms.txt "$tmp/axioms.txt"
for job in census lessons; do
  python "$job.py" > "$tmp/$job.json"
  cmp "$job.json" "$tmp/$job.json"
done
echo "Affinity III proofs, calibration census and advice covers passed"
