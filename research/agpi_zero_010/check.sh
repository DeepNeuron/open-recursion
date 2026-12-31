#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 capacity.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python3 independent.py
python3 accessibility.py
python3 layout.py > "$tmp/layout.json"
cmp layout.json "$tmp/layout.json"
lean --version
lean Growth.lean | tee "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
