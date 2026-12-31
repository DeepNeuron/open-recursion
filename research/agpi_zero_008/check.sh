#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python3 experiment.py > "$out/report.json"
cmp report.json "$out/report.json"
python3 independent.py
lean --version
lean Anticipation.lean | tee "$out/axioms"
if grep -q sorryAx "$out/axioms"; then exit 1; fi
