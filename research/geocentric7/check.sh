#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/geocentric7
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m research.geocentric7.score > "$tmp/report"
diff -u "$d/report.json" "$tmp/report"
python -m research.geocentric7.search > "$tmp/cert"
diff -u "$d/policies.json" "$tmp/cert"
python -m research.geocentric7.attack "$tmp/cert"
python -m research.geocentric7.diagnostic
python -m research.geocentric7.score --lean > "$tmp/python"
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$tmp"
for f in Bounds Fixed Intention; do
  lean --root="$d" -o "$tmp/$f.olean" "$d/$f.lean" | tee "$tmp/proofs"
  if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
done
replay() {
  lean --run "$d/Replay.lean" "$1" > "$tmp/lean"
  diff -u "$2" "$tmp/lean"
  tail -1 "$tmp/lean"
}
replay "$d" "$tmp/python"
python -m pytest tests/test_geocentric7.py -q
PYTHONPATH=. python tests/test_geocentric7.py "$tmp"
for case in shift touch constant lapse copyfail baseline tie; do
  echo "$case"
  replay "$tmp/$case" "$tmp/$case/python"
done
