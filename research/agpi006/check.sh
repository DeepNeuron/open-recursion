#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/agpi006
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version | grep -F 'version 4.19.0,'
lean "$d/Emergence.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
python -m research.agpi006.scale > "$tmp/worlds"
python -m research.agpi006.attack
python -m research.agpi006.fourth > "$tmp/fourth"
python -m research.agpi006.score > "$tmp/report"
for name in worlds fourth report; do
  diff -u "$d/$name.json" "$tmp/$name"
done
python -m research.agpi006.score --lean > "$tmp/python"
lean --run "$d/Replay.lean" "$d/panel.csv" > "$tmp/lean"
diff -u "$tmp/python" "$tmp/lean"
python -m pytest tests/test_agpi006.py -q
