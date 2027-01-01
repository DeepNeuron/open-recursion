#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus021
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Ground Detector Challenge Repair; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 34
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python -m research.hephaestus021.closure > "$tmp/report.json"
python -m research.hephaestus021.challenge > "$tmp/challenge.json"
for file in report challenge; do
  cmp "$here/$file.json" "$tmp/$file.json"
done
python -m pytest tests/test_hephaestus021.py -q
