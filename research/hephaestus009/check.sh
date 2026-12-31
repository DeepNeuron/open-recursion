#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
for file in Partial Tail; do
  lean -j1 -DwarningAsError=true "research/hephaestus009/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -c 'depends on axioms' "$tmp/axioms")" = 9
test "$(grep -c 'does not depend on any axioms' "$tmp/axioms")" = 3
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus009.renewal > "$tmp/report.json"
cmp research/hephaestus009/report.json "$tmp/report.json"
test "$(python3 -m research.hephaestus009.drift)" = 3949
python3 -m pytest tests/test_hephaestus*.py -q
