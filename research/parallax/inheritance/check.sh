#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
for name in Handoff Ring Bounds Axioms Replay; do
  lean -DwarningAsError=true -o "$build/$name.olean" "$name.lean" | tee "$build/$name.log"
done
test "$(grep -c 'axioms' "$build/Axioms.log")" -eq 23
if grep -Eq 'sorryAx|ofReduceBool|native_decide|warning:|error:' "$build"/*.log; then exit 1; fi
lean --run Replay.lean > "$build/lean.rows"
python census.py rows > "$build/python.rows"
cmp "$build/lean.rows" "$build/python.rows"
test "$(wc -l < "$build/lean.rows")" -eq 68405
python census.py | cmp counts.json -
python interventions.py | cmp controls.json -
echo 'Matched 68,405 subsets. Replayed the census and interventions.'
