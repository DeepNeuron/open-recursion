#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export LEAN_PATH="$build"
lean --version | grep -F 'version 4.19.0,'
lean -DwarningAsError=true -o "$build/Development.olean" Development.lean | tee "$build/axioms"
if grep -E 'sorryAx|ofReduceBool|native_decide' "$build/axioms"; then exit 1; fi
lean -DwarningAsError=true --run Replay.lean > "$build/formal"
python ledger.py rows > "$build/ledger"
cmp "$build/formal" "$build/ledger"
test "$(wc -l < "$build/ledger")" -eq 83820
python ledger.py | tee "$build/counts"
cmp counts.json "$build/counts"
