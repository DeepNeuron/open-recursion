#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
for module in Policy Standards Coherence Attacks; do
  lean -DwarningAsError=true -o "$build/$module.olean" "$module.lean" | tee "$build/$module"
done
if grep -Eq 'sorryAx|ofReduceBool|native_decide|warning:|error:' "$build"/{Policy,Standards,Coherence,Attacks}; then exit 1; fi
lean -DwarningAsError=true Replay.lean
for grid in menus channels; do
  lean -DwarningAsError=true --run Replay.lean "$grid" > "$build/lean-$grid"
  python oracle.py "$grid" > "$build/python-$grid"
  cmp "$build/lean-$grid" "$build/python-$grid"
done
test "$(wc -l < "$build/lean-menus")" -eq 15625
test "$(wc -l < "$build/lean-channels")" -eq 175616
python oracle.py | tee "$build/counts"
cmp counts.json "$build/counts"
python coherence.py --check
