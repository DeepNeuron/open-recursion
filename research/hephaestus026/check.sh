#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus026
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Distance Missing Attacks Sensitivity; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 21
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
export PYTHONOPTIMIZE=0
python -m research.hephaestus026.machines > "$tmp/lock.json"
cmp "$here/lock.json" "$tmp/lock.json"
python -m research.hephaestus026.audit > "$tmp/report.json"
python -m research.hephaestus026.sensitivity > "$tmp/sensitivity.json"
for file in report sensitivity; do
  cmp "$here/$file.json" "$tmp/$file.json"
done
python -m research.hephaestus026.recover "$here/lock.json"
python -m pytest tests/test_hephaestus026.py -q
