#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/recursive_coevolution_ii
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

lean --version
lean -j1 -DwarningAsError=true "$here/Transformation.lean" | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 22
if grep -Eq 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python "$here/audit.py" > "$tmp/report.json"
cmp "$tmp/report.json" "$here/report.json"
python -m pytest tests/test_recursive_coevolution_ii.py -q
