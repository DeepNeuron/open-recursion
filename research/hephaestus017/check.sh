#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for f in Cube Transfer Price Cases Silence; do
  lean -j1 -DwarningAsError=true -o "$tmp/$f.olean" "research/hephaestus017/$f.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 22
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus017.transfer > "$tmp/report.json"
cmp research/hephaestus017/report.json "$tmp/report.json"
python3 -m pytest tests/test_hephaestus*.py -q
