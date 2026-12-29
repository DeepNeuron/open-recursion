#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/agpi001
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m research.agpi001.score > "$tmp/report"
diff -u "$d/report.json" "$tmp/report"
python -m research.agpi001.score --lean > "$tmp/python"
lean --version | grep -F 'version 4.19.0,'
lean --root="$d" -o "$tmp/Physics.olean" "$d/Physics.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$d/observations.csv" > "$tmp/lean"
diff -u "$tmp/python" "$tmp/lean"
cat "$tmp/lean"
python -m pytest tests/test_agpi001.py -q
