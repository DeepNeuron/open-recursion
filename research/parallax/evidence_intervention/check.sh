#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
(cd ../governance_value && lean -DwarningAsError=true -o "$build/Governance.olean" Governance.lean) > "$build/base"
for module in Inquiry Panel Bridge Attacks; do
  lean -DwarningAsError=true -o "$build/$module.olean" "$module.lean" | tee "$build/$module"
done
if grep -Eq 'sorryAx|ofReduceBool|native_decide|warning:|error:' "$build"/{base,Inquiry,Panel,Bridge,Attacks}; then exit 1; fi
lean -DwarningAsError=true --run Replay.lean > "$build/lean"
python oracle.py --rows > "$build/python"
test "$(wc -l < "$build/lean")" -eq 65536
cmp "$build/lean" "$build/python"
python oracle.py | tee "$build/counts"
cmp counts.json "$build/counts"
