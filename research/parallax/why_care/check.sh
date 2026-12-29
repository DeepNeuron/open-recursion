#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/why_care
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true "$here/WhyCare.lean" | tee "$tmp/lean.log"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/lean.log"; then exit 1; fi
python -m pytest tests/test_why_care.py -q
for name in census attacks geometry; do
  python "$here/$name.py" > "$tmp/$name.json"
  diff -u "$here/$name.json" "$tmp/$name.json"
done
python "$here/verify_geometry.py"
