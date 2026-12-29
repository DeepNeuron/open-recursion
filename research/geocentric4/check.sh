#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/geocentric4
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m research.geocentric4.score > "$tmp/report"
diff -u "$d/report.json" "$tmp/report"
python -m research.geocentric4.attack > "$tmp/census"
diff -u "$d/census.json" "$tmp/census"
python -m research.geocentric4.diagnostics > "$tmp/diagnostics"
diff -u "$d/diagnostics.json" "$tmp/diagnostics"
python -m research.geocentric4.score --lean > "$tmp/python"
lean --version | grep -F 'version 4.19.0,'
lean --root="$d" -o "$tmp/Lab.olean" "$d/Lab.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$d/panel.csv" > "$tmp/lean"
diff -u "$tmp/python" "$tmp/lean"
tail -1 "$tmp/lean"
python -m pytest tests/test_geocentric4.py -q
PYTHONPATH=. python tests/test_geocentric4.py "$tmp"
for case in oracle repeat; do
  LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$tmp/$case.csv" > "$tmp/$case.lean"
  diff -u "$tmp/$case.python" "$tmp/$case.lean"
  echo "$case $(tail -1 "$tmp/$case.lean")"
done
