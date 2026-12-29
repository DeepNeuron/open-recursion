#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/geocentric8
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m research.geocentric8.failures
python -m research.geocentric8.link_score > "$tmp/report"
diff -u "$d/engineering.json" "$tmp/report"
python -m research.geocentric8.link_score --check
python -m research.geocentric8.link_score --table > "$tmp/tables"
sed -n '/^<!-- counts -->$/,/^<!-- end counts -->$/p' "$d/README.md" | sed '1d;$d' | diff -u "$tmp/tables" -
python -c 'from research.geocentric8.design import audit; print(audit(), "expanded schedules checked")'
python -m research.geocentric8.attack > "$tmp/census"
diff -u "$d/census.json" "$tmp/census"
python -m research.geocentric8.link_score --lean > "$tmp/python"
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$tmp"
lean --root="$d" -o "$tmp/Resolution.olean" "$d/Resolution.lean" | tee "$tmp/proofs"
lean "$d/Report.lean" | tee -a "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
replay() {
  lean --run "$d/Replay.lean" "$1" > "$tmp/lean"
  diff -u "$2" "$tmp/lean"
  tail -1 "$tmp/lean"
}
lean --run "$d/Replay.lean" relation "$d/engineering" > "$tmp/readout"
diff -u "$tmp/python" "$tmp/readout"
python -m pytest tests/test_geocentric8.py -q
PYTHONPATH=. python tests/test_geocentric8.py "$tmp"
for case in bridge unknown talk action ceiling first copyfail stoploss; do
  echo "$case"
  replay "$tmp/$case" "$tmp/$case/python"
done
