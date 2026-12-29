#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/geocentric5
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m research.geocentric5.score > "$tmp/report"
diff -u "$d/report.json" "$tmp/report"
python -m research.geocentric5.attack > "$tmp/census"
diff -u "$d/census.json" "$tmp/census"
python -m research.geocentric5.score --lean > "$tmp/python"
lean --version | grep -F 'version 4.19.0,'
lean --root="$d" -o "$tmp/Transport.olean" "$d/Transport.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$d/frames.csv" "$d" > "$tmp/lean"
diff -u "$tmp/python" "$tmp/lean"
tail -1 "$tmp/lean"
python -m pytest tests/test_geocentric5.py -q
PYTHONPATH=. python tests/test_geocentric5.py "$tmp"
for case in public name slot wrong unflipped; do
  LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$d/frames.csv" "$tmp/$case" > "$tmp/$case/lean"
  diff -u "$tmp/$case/python" "$tmp/$case/lean"
  echo "$case $(tail -1 "$tmp/$case/lean")"
done
