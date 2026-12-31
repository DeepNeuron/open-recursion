#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 traces.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python3 independent.py > "$tmp/followup.json"
cmp followup.json "$tmp/followup.json"
lean --version
lean Writing.lean | tee "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
