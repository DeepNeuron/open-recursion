#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
(
  cd research/hephaestus002
  lean -j1 -DwarningAsError=true -o "$tmp/Invention.olean" Invention.lean
  python3 synth.py > "$tmp/prior.json"
  cmp report.json "$tmp/prior.json"
  cd ../hephaestus003
  for file in Obstruction Optimal Witness; do
    lean -j1 -DwarningAsError=true "$file.lean"
  done
) | tee "$tmp/axioms"
test "$(grep -c 'depends on axioms' "$tmp/axioms")" = 18
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus003.instrument > "$tmp/current.json"
cmp research/hephaestus003/report.json "$tmp/current.json"
python3 -m pytest tests/test_hephaestus00{1,2,3}.py -q
