#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus019
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Capacity Target Facts Lottery Packing Weighted Pair Distinction; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 43
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus019.attention > "$tmp/report.json"
python3 -m research.hephaestus019.weighted > "$tmp/weighted.json"
for file in report weighted; do
  cmp "$here/$file.json" "$tmp/$file.json"
done
python3 -m pytest tests/test_hephaestus*.py -q
