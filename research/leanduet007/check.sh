#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
lean --version
lean -DwarningAsError=true Translation.lean > "$tmp/axioms"
cmp axioms.txt "$tmp/axioms"
if grep -q 'sorryAx' "$tmp/axioms"; then exit 1; fi
python audit.py > "$tmp/audit"
cmp audit.json "$tmp/audit"
python bridge.py > "$tmp/cases"
cmp cases.json "$tmp/cases"
echo "Lean, dictionary, tracker census and complaint checks passed"
