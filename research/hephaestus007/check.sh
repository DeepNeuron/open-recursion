#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for path in 006/Evidence 007/Signal 007/Boundary; do
  lean -j1 -DwarningAsError=true -o "$tmp/${path#*/}.olean" "research/hephaestus$path.lean"
done | tee "$tmp/axioms"
test "$(grep -c 'depends on axioms' "$tmp/axioms")" = 7
test "$(grep -c 'does not depend on any axioms' "$tmp/axioms")" = 6
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus007.certify > "$tmp/report.json"
cmp research/hephaestus007/report.json "$tmp/report.json"
python3 -m pytest tests/test_hephaestus*.py -q
