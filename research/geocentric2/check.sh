#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/geocentric2
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m research.geocentric2.score > "$tmp/report"
diff -u "$d/report.json" "$tmp/report"
python -m research.geocentric2.diagnostics > "$tmp/diagnostics"
diff -u "$d/diagnostics.json" "$tmp/diagnostics"
python -m research.geocentric2.score --lean > "$tmp/python"
lean --version | grep -F 'version 4.19.0,'
lean --root="$d" -o "$tmp/Blind.olean" "$d/Blind.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$d/panel.csv" > "$tmp/lean"
diff -u "$tmp/python" "$tmp/lean"
tail -1 "$tmp/lean"
python -m pytest tests/test_geocentric2.py -q
PYTHONPATH=. python tests/test_geocentric2.py "$tmp"
for case in x y always tie; do
  LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$tmp/$case.csv" > "$tmp/$case.lean"
  diff -u "$tmp/$case.python" "$tmp/$case.lean"
  echo "$case $(tail -1 "$tmp/$case.lean")"
done
