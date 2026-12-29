#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/forgetting
lean --version
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for name in Decision Channel Price Threshold; do
  lean -DwarningAsError=true "$here/$name.lean" | tee "$tmp/$name.log"
  if grep -Fq 'sorryAx' "$tmp/$name.log"; then exit 1; fi
done
for name in census bridge; do
  python "$here/$name.py" > "$tmp/$name.json"
  diff -u "$here/$name.json" "$tmp/$name.json"
done
python -m pytest tests/test_cost_of_forgetting.py -q
