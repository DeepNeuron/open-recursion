#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
for file in Library Generate; do
  lean -j1 -DwarningAsError=true "research/hephaestus012/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 14
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 -m research.hephaestus012.generate > "$tmp/report.json"
cmp research/hephaestus012/report.json "$tmp/report.json"
python3 -m pytest tests/test_hephaestus*.py -q
