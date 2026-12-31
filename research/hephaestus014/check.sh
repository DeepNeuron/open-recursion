#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
for file in Choice Boundary Strategy Recovery Partial; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "research/hephaestus014/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 16
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus014.boundary > "$tmp/report.json"
cmp research/hephaestus014/report.json "$tmp/report.json"
python3 -m research.hephaestus014.partial
python3 -m pytest tests/test_hephaestus*.py -q
