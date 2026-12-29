#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/irreversibility
lean --version
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for name in Irreversibility Draw; do
  lean -DwarningAsError=true "$here/$name.lean" | tee "$tmp/$name.log"
  if grep -Fq 'sorryAx' "$tmp/$name.log"; then exit 1; fi
done
python "$here/freeze.py" > "$tmp/frozen.json"
diff -u "$here/frozen.json" "$tmp/frozen.json"
python -m pytest tests/test_irreversibility.py -q
python "$here/stress.py"
python "$here/geometry.py" > "$tmp/geometry.txt"
diff -u "$here/geometry.txt" "$tmp/geometry.txt"
