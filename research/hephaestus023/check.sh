#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus023
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Coverage Readout Machines Irreversible; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 16
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
export PYTHONOPTIMIZE=0
python -m research.hephaestus023.machines > "$tmp/plans.json"
python -m research.hephaestus023.audit > "$tmp/report.json"
python -m research.hephaestus023.attacks > "$tmp/attacks.json"
for file in plans report attacks; do
  cmp "$here/$file.json" "$tmp/$file.json"
done
python -m pytest tests/test_hephaestus023.py -q
