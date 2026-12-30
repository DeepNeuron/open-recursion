#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -j1 -DwarningAsError=true Separation.lean | tee "$tmp/axioms"
test "$(grep -c 'depends on axioms' "$tmp/axioms")" = 11
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 experiment.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
echo "Exact support and minimax replay matched."
