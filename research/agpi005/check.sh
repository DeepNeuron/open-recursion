#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/agpi005
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version | grep -F 'version 4.19.0,'
lean "$d/Universality.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
python -m research.agpi005.universe > "$tmp/worlds"
python -m research.agpi005.attack > "$tmp/trees"
python -m research.agpi005.score > "$tmp/report"
for name in worlds trees report; do
  diff -u "$d/$name.json" "$tmp/$name"
done
python -m research.agpi005.score --lean > "$tmp/python"
lean --run "$d/Replay.lean" "$d/panel.csv" > "$tmp/lean"
diff -u "$tmp/python" "$tmp/lean"
python -m pytest tests/test_agpi005.py -q
