#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/origin_of_caring
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
for name in Caring Limits; do
  lean -DwarningAsError=true "$here/$name.lean" | tee "$tmp/$name.log"
  if grep -Fq 'sorryAx' "$tmp/$name.log"; then exit 1; fi
done
python -m pytest tests/test_origin_of_caring.py -q
python "$here/attacks.py" > "$tmp/attacks.json"
diff -u "$here/attacks.json" "$tmp/attacks.json"
