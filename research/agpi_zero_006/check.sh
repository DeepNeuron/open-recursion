#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python3 experiment.py > "$out/report.json"
cmp "$out/report.json" report.json
python3 independent.py
python3 dominance.py > "$out/dominance.json"
cmp "$out/dominance.json" dominance.json
lean --version
lean Remember.lean | tee "$out/axioms"
if grep -q sorryAx "$out/axioms"; then exit 1; fi
