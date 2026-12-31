#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 experiment.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python3 independent.py
receipt=$(python3 memory.py record "$tmp/case" 'Synthetic classroom A' 0000 111010)
head=$(python3 memory.py review "$tmp/case" "$receipt" 'Later simulator disclosure' 0000)
cmp example.jsonl "$tmp/case"
python3 memory.py recall "$tmp/case" "$head" > /dev/null
python3 memory.py status "$tmp/case" "$head"
lean --version
export LEAN_PATH="$tmp"
(
  cd ../agpi_zero_004
  lean -o "$tmp/Audit.olean" Audit.lean
  cd ../agpi_zero_005
  lean Responsibility.lean
) | tee "$tmp/axioms"
if grep -q 'sorryAx' "$tmp/axioms"; then exit 1; fi
