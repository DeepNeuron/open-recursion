#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for path in 002/Invention 005/Contact 005/Origin; do
  lean -j1 -DwarningAsError=true -o "$tmp/${path#*/}.olean" "research/hephaestus$path.lean"
done | tee "$tmp/axioms"
test "$(grep -c 'depends on axioms' "$tmp/axioms")" = 19
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus005.origin > "$tmp/report.json"
cmp research/hephaestus005/report.json "$tmp/report.json"
python3 -m pytest tests/test_hephaestus00{1,2,3,5}.py -q
