#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 measure.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python3 independent.py
lean --version
for file in Audit.lean Bound.lean; do
  lean "$file" | tee "$tmp/axioms"
  if grep -q 'sorryAx' "$tmp/axioms"; then exit 1; fi
done
