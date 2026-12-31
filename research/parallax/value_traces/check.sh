#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
for name in Recovery Cohort Traces Axioms Replay; do
  lean -DwarningAsError=true -o "$build/$name.olean" "$name.lean" | tee "$build/$name.log"
done
test "$(grep -c 'axioms' "$build/Axioms.log")" -eq 20
if grep -Eq 'sorryAx|ofReduceBool|native_decide|warning:|error:' "$build"/*.log; then exit 1; fi
lean --run Replay.lean > "$build/lean.rows"
python orders.py rows > "$build/python.rows"
cmp "$build/lean.rows" "$build/python.rows"
test "$(wc -l < "$build/lean.rows")" -eq 117649
python orders.py | cmp counts.json -
python controls.py | cmp controls.json -
python cohorts.py | cmp cohorts.json -
echo 'Matched 117,649 archives. Replayed controls and 19,683 cohort panels.'
