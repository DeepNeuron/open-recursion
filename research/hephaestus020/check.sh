#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus020
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
for file in Stop Diagonal Window; do
  lean -j1 -DwarningAsError=true "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 29
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python -m research.hephaestus020.detector > "$tmp/report.json"
cmp "$here/report.json" "$tmp/report.json"
python -m pytest tests/test_hephaestus020.py -q
