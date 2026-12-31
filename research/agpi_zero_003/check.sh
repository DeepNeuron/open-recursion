#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python3 measure.py > "$out/actual.json"
cmp report.json "$out/actual.json"
python3 independent.py
lean --version
export LEAN_PATH="$out"
(
  cd ../agpi_zero_002
  lean -o "$out/Canary.olean" Canary.lean
  lean -o "$out/Agency.olean" Agency.lean
)
lean -o "$out/Feedback.olean" Feedback.lean
lean Cost.lean
lean Transfer.lean
