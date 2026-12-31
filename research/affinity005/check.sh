#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset PYTHONOPTIMIZE
lean --version
lean -DwarningAsError=true Memory.lean > "$tmp/reports"
if grep -q 'sorryAx' "$tmp/reports"; then exit 1; fi
cmp axioms.txt "$tmp/reports"
python -B audit.py > "$tmp/results"
cmp audit.json "$tmp/results"
echo "Affinity V proof reports and four-regime replay passed"
