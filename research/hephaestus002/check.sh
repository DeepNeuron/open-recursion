#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -j1 -DwarningAsError=true Invention.lean | tee "$tmp/axioms"
test "$(grep -c 'depends on axioms' "$tmp/axioms")" = 8
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 synth.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
echo "Circuit synthesis and forward replay matched."
