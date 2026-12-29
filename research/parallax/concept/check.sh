#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
for name in Concept Matched Path Transfer Axioms Replay TransferReplay; do
  lean -DwarningAsError=true -o "$build/$name.olean" "$name.lean" | tee "$build/$name.log"
done
test "$(grep -c 'axioms' "$build/Axioms.log")" -eq 28
if grep -Eq 'sorryAx|ofReduceBool|native_decide|warning:|error:' "$build"/*.log; then exit 1; fi
compare() {
  lean --run "$1.lean" > "$build/$1.rows"
  python "$2.py" rows > "$build/$2.rows"
  cmp "$build/$1.rows" "$build/$2.rows"
  test "$(wc -l < "$build/$1.rows")" -eq "$3"
  python "$2.py" | tee "$build/$2.json"
  cmp "$4.json" "$build/$2.json"
}
compare Replay oracle 19213 counts
compare TransferReplay transfer 512 transfer
