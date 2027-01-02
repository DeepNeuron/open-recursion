#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/hephaestus027
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Boundary Online Lower; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "$here/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 12
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
export PYTHONOPTIMIZE=0
python -m research.hephaestus027.study > "$tmp/report.json"
python -m research.hephaestus027.challenges > "$tmp/examples.json"
cmp "$here/report.json" "$tmp/report.json"
cmp "$here/examples.json" "$tmp/examples.json"
python -m pytest tests/test_hephaestus027.py -q
