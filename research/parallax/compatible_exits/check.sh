#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
(cd ../benevolent_monopoly && lean -DwarningAsError=true -o "$build/Bridge.olean" Bridge.lean) | tee "$build/base"
lean -DwarningAsError=true -o "$build/ExitCover.olean" ExitCover.lean | tee "$build/proofs"
if grep -Eq 'sorryAx|ofReduceBool|native_decide' "$build/base" "$build/proofs"; then exit 1; fi
lean -DwarningAsError=true Replay.lean
lean -DwarningAsError=true --run Replay.lean > "$build/lean" || { head -30 "$build/lean" >&2; exit 1; }
python assignments.py rows > "$build/python"
cmp "$build/lean" "$build/python"
test "$(grep -c '^S,' "$build/lean")" -eq 33864
test "$(grep -c '^M,' "$build/lean")" -eq 1098
python assignments.py | tee "$build/counts"
cmp counts.json "$build/counts"
echo "All 34962 rows matched."
