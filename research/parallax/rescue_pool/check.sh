#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
(cd ../benevolent_monopoly && lean -DwarningAsError=true -o "$build/Bridge.olean" Bridge.lean) | tee "$build/axioms"
lean -DwarningAsError=true -o "$build/Pool.olean" Pool.lean | tee -a "$build/axioms"
for file in Contract.lean Horizon.lean; do
  lean -DwarningAsError=true "$file" | tee -a "$build/axioms"
done
if grep -Eq 'sorryAx|ofReduceBool|native_decide' "$build/axioms"; then exit 1; fi
lean -DwarningAsError=true Replay.lean
lean -DwarningAsError=true --run Replay.lean > "$build/lean"
python ledger.py rows > "$build/python"
cmp "$build/lean" "$build/python"
test "$(wc -l < "$build/lean")" -eq 20160
python ledger.py | tee "$build/counts"
cmp counts.json "$build/counts"
echo 'All 20160 reserve pairs matched.'
