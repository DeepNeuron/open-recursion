#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export LEAN_PATH="$build"
lean --version | grep -F 'version 4.19.0,'
for module in Control Limit; do
  lean -DwarningAsError=true -o "$build/$module.olean" "$module.lean" | tee "$build/$module"
  if grep -Eq 'sorryAx|ofReduceBool|native_decide' "$build/$module"; then exit 1; fi
done
lean -DwarningAsError=true Replay.lean
lean -DwarningAsError=true --run Replay.lean > "$build/formal" || { head -30 "$build/formal" >&2; exit 1; }
python oracle.py rows > "$build/edge"
cmp "$build/formal" "$build/edge"
test "$(grep -c '^T,' "$build/formal")" -eq 65814
test "$(grep -c '^P,' "$build/formal")" -eq 21840
python oracle.py | tee "$build/counts"
cmp counts.json "$build/counts"
