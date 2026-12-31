#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Caps Menu Optimal Evidence Audit Bounds; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "research/hephaestus018/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 27
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus018.precaution > "$tmp/report.json"
cmp research/hephaestus018/report.json "$tmp/report.json"
python3 -m pytest tests/test_hephaestus*.py -q
