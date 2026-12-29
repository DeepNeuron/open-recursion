#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
(cd ../evaluator && lean -DwarningAsError=true -o "$build/Bounds.olean" Bounds.lean) | tee "$build/Bounds"
for module in Calibration Sampling Sponsor Transfer; do
  lean -DwarningAsError=true -o "$build/$module.olean" "$module.lean" | tee "$build/$module"
done
if grep -Eq 'sorryAx|ofReduceBool|native_decide|warning:|error:' "$build"/{Bounds,Calibration,Sampling,Sponsor,Transfer}; then exit 1; fi
lean -DwarningAsError=true Replay.lean
for grid in records sampling; do
  lean -DwarningAsError=true --run Replay.lean "$grid" > "$build/lean-$grid"
  python oracle.py "$grid" > "$build/python-$grid"
  cmp "$build/lean-$grid" "$build/python-$grid"
done
test "$(wc -l < "$build/lean-records")" -eq 59049
test "$(wc -l < "$build/lean-sampling")" -eq 10720
python oracle.py | tee "$build/counts"
cmp counts.json "$build/counts"
