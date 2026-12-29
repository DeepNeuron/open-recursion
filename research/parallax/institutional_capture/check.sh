#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export LEAN_PATH="$build"
lean --version | grep -F 'version 4.19.0,'
for module in Capture Remedy; do
  lean -DwarningAsError=true -o "$build/$module.olean" "$module.lean" | tee "$build/$module"
  if grep -Eq 'sorryAx|ofReduceBool|native_decide' "$build/$module"; then exit 1; fi
done
lean -DwarningAsError=true Replay.lean
lean -DwarningAsError=true --run Replay.lean > "$build/formal" || { head -30 "$build/formal" >&2; exit 1; }
python calendar_oracle.py rows > "$build/ledger"
cmp "$build/formal" "$build/ledger"
test "$(grep -c '^C,' "$build/formal")" -eq 151719
test "$(grep -c '^D,' "$build/formal")" -eq 1152
python calendar_oracle.py | tee "$build/counts"
cmp counts.json "$build/counts"
echo "All 152871 rows matched."
