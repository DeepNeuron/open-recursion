#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python radius.py > "$out/actual.csv"
cmp "$out/actual.csv" radius.csv
lean -o "$out/Canary.olean" Canary.lean
export LEAN_PATH="$out"
lean -o "$out/Agency.olean" Agency.lean
lean Radius.lean
