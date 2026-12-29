#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export LEAN_PATH="$build"
lean --version | grep -F 'version 4.19.0,'
for module in Bridge Exit Marginal Dependence; do
  lean -DwarningAsError=true -o "$build/$module.olean" "$module.lean" | tee "$build/$module"
  if grep -Eq 'sorryAx|ofReduceBool|native_decide' "$build/$module"; then exit 1; fi
done
lean -DwarningAsError=true Replay.lean
lean -DwarningAsError=true --run Replay.lean > "$build/formal" || { head -30 "$build/formal" >&2; exit 1; }
python ledger.py rows > "$build/ledger"
cmp "$build/formal" "$build/ledger"
test "$(grep -c '^T,' "$build/formal")" -eq 20160
test "$(grep -c '^G,' "$build/formal")" -eq 4032
python ledger.py | tee "$build/counts"
cmp counts.json "$build/counts"
echo "All 24192 rows matched."
