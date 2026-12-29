#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
(cd ../benevolent_monopoly && lean -DwarningAsError=true -o "$build/Bridge.olean" Bridge.lean) | tee "$build/axioms"
lean -DwarningAsError=true -o "$build/Price.olean" Price.lean | tee -a "$build/axioms"
lean -DwarningAsError=true Checkpoints.lean | tee -a "$build/axioms"
if grep -Eq 'sorryAx|ofReduceBool|native_decide' "$build/axioms"; then exit 1; fi
lean -DwarningAsError=true Replay.lean
lean -DwarningAsError=true --run Replay.lean > "$build/lean"
python incentives.py rows > "$build/python"
cmp "$build/lean" "$build/python"
test "$(grep -c '^M,' "$build/lean")" -eq 58320
test "$(grep -c '^B,' "$build/lean")" -eq 5760
python incentives.py | tee "$build/counts"
cmp counts.json "$build/counts"
echo 'All 64080 rows matched.'
