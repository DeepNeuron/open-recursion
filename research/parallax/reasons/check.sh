#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
for name in Certificate Discovery Incentive Blind Axioms Replay; do
  lean -DwarningAsError=true -o "$build/$name.olean" "$name.lean" | tee "$build/$name.log"
done
test "$(grep -c 'axioms' "$build/Axioms.log")" -eq 17
if grep -Eq 'sorryAx|ofReduceBool|native_decide|warning:|error:' "$build"/*.log; then exit 1; fi
lean --run Replay.lean > "$build/lean.rows"
python census.py rows > "$build/python.rows"
cmp "$build/lean.rows" "$build/python.rows"
test "$(wc -l < "$build/lean.rows")" -eq 73761
python census.py | cmp counts.json -
python attacks.py | cmp attacks.json -
echo 'Matched 67,200 proposal/world pairs, 6,561 partial panels and both frozen reports.'
