#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
for file in Price Witness; do
  lean -j1 -DwarningAsError=true "research/hephaestus008/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -c 'depends on axioms' "$tmp/axioms")" = 9
test "$(grep -c 'does not depend on any axioms' "$tmp/axioms")" = 3
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus008.pooled > "$tmp/report.json"
cmp research/hephaestus008/report.json "$tmp/report.json"
python3 -m pytest tests/test_hephaestus*.py -q
