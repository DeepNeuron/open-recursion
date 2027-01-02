#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus022
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Hull Persistence Order; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 19
if grep -E 'sorryAx|ofReduceBool|\[Unknown\.' "$tmp/axioms"; then exit 1; fi
python -m research.hephaestus022.unknown > "$tmp/report.json"
cmp "$here/report.json" "$tmp/report.json"
python -m research.hephaestus022.fixtures > "$tmp/samples.jsonl"
cmp "$here/evals/registry/data/pair-reset-detection/samples.jsonl" "$tmp/samples.jsonl"
python -m pytest tests/test_hephaestus022.py -q
