#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=research/parallax/wild
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m research.parallax.wild.score > "$tmp/results"
cmp "$tmp/results" "$d/results.json"
python -m research.parallax.wild.bounds > "$tmp/bounds"
cmp "$tmp/bounds" "$d/bounds.txt"
python -m research.parallax.wild.score --replay > "$tmp/python"
lean --version | grep -F 'version 4.19.0,'
lean --root="$d" -o "$tmp/Bounds.olean" "$d/Bounds.lean" | tee "$tmp/log"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/log"; then exit 1; fi
export LEAN_PATH="$tmp"
lean --run "$d/Replay.lean" "$d/panel.csv" > "$tmp/lean"
cmp "$tmp/python" "$tmp/lean"
python -m pytest tests/test_parallax_057.py -q
