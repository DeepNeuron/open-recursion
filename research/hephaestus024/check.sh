#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus024
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Ranks Cycle Limits Stability; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 20
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
export PYTHONOPTIMIZE=0
python -m research.hephaestus024.synth > "$tmp/plans.json"
cmp "$here/plans.json" "$tmp/plans.json"
python -m research.hephaestus024.replay > "$tmp/report.json"
cmp "$here/report.json" "$tmp/report.json"
"${CXX:-g++}" -std=c++17 -O3 -Wall -Wextra -Werror "$here/budgets.cpp" -o "$tmp/audit"
"$tmp/audit" | tee "$tmp/budgets.txt"
cmp "$here/budgets.txt" "$tmp/budgets.txt"
python -m pytest tests/test_hephaestus024.py -q
