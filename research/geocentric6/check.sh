#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/geocentric6
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m research.geocentric6.score --cards > "$tmp/cards"
diff -u "$d/cards.txt" "$tmp/cards"
python -m research.geocentric6.score > "$tmp/report"
diff -u "$d/report.json" "$tmp/report"
python -m research.geocentric6.attack > "$tmp/census"
diff -u "$d/census.json" "$tmp/census"
python -m research.geocentric6.score --lean > "$tmp/python"
lean --version | grep -F 'version 4.19.0,'
lean --root="$d" -o "$tmp/Discovery.olean" "$d/Discovery.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
replay() {
  LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$d/cards.txt" "$1" > "$tmp/lean"
  diff -u "$2" "$tmp/lean"
  tail -1 "$tmp/lean"
}
replay "$d" "$tmp/python"
python -m pytest tests/test_geocentric6.py -q
PYTHONPATH=. python tests/test_geocentric6.py "$tmp"
for case in transfer split ceiling fixed; do
  echo "$case"
  replay "$tmp/$case" "$tmp/$case/python"
done
