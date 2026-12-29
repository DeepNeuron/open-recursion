#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/agpi004
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version | grep -F 'version 4.19.0,'
lean "$d/Shear.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
python -m research.agpi004.discovery > "$tmp/census"
python -m research.agpi004.attack > "$tmp/attack"
python -m research.agpi004.score > "$tmp/report"
diff -u "$d/census.json" "$tmp/census"
diff -u "$d/attack.json" "$tmp/attack"
diff -u "$d/report.json" "$tmp/report"
python -m research.agpi004.score --lean > "$tmp/python"
lean --run "$d/Replay.lean" "$d/panel.csv" > "$tmp/lean"
diff -u "$tmp/python" "$tmp/lean"
python -m pytest tests/test_agpi004.py -q
