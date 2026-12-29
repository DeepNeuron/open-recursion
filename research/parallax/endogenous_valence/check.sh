#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/endogenous_valence
lean --version
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean -j1 -s32768 -DwarningAsError=true "$here/Race.lean" | tee "$tmp/Race.log"
if grep -Fq 'sorryAx' "$tmp/Race.log"; then exit 1; fi
cp "$here/Count.lean" "$tmp/"
python "$here/kernel.py" "$tmp"
(
  cd "$tmp"
  export LEAN_PATH="$tmp"
  for file in Count.lean Block*.lean; do
    lean -j1 -s32768 -DwarningAsError=true -o "${file%.lean}.olean" "$file"
  done
  lean -j1 -s32768 -DwarningAsError=true Tally.lean | tee Tally.log
  if grep -Fq 'sorryAx' Tally.log; then exit 1; fi
)
python -m pytest tests/test_endogenous_valence.py -q
python "$here/attacks.py" > "$tmp/attacks.json"
diff -u "$here/attacks.json" "$tmp/attacks.json"
