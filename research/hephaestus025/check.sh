#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus025
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Linkage Bounds Fingerprint; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 20
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
export PYTHONOPTIMIZE=0
python -m research.hephaestus025.challenge > "$tmp/report.json"
python -m research.hephaestus025.enumerate_tables > "$tmp/counts.json"
python -m research.hephaestus025.feedback > "$tmp/feedback.json"
for file in report counts feedback; do
  cmp "$here/$file.json" "$tmp/$file.json"
done
python -m research.hephaestus025.audit "$here/example.json"
python -m pytest tests/test_hephaestus025.py -q
