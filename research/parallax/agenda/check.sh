#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
(cd ../evaluator_governance && lean -DwarningAsError=true -o "$build/Standards.olean" Standards.lean) | tee "$build/Standards"
for module in Agenda Matching Coverage Compression Attacks; do
  lean -DwarningAsError=true -o "$build/$module.olean" "$module.lean" | tee "$build/$module"
done
if grep -Eq 'sorryAx|ofReduceBool|native_decide|warning:|error:' "$build"/{Standards,Agenda,Matching,Coverage,Compression,Attacks}; then exit 1; fi
lean -DwarningAsError=true Replay.lean
for grid in verdicts budgets; do
  lean -DwarningAsError=true --run Replay.lean "$grid" > "$build/lean-$grid"
  python oracle.py "$grid" > "$build/python-$grid"
  cmp "$build/lean-$grid" "$build/python-$grid"
done
test "$(wc -l < "$build/lean-verdicts")" -eq 46875
test "$(wc -l < "$build/lean-budgets")" -eq 8192
python oracle.py | tee "$build/counts"
cmp counts.json "$build/counts"
python compression.py
