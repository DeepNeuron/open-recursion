#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Closure History Grid Questions; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "research/hephaestus016/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 21
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus016.standing > "$tmp/report.json"
cmp research/hephaestus016/report.json "$tmp/report.json"
python3 -m pytest tests/test_hephaestus*.py -q
