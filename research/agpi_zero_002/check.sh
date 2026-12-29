#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python score.py > "$out/replay.json"
cmp "$out/replay.json" report.json
python independent.py
lean --version
lean -o "$out/Canary.olean" Canary.lean
LEAN_PATH="$out" lean Agency.lean
