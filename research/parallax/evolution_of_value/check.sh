#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/evolution_of_value
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true "$here/Value.lean" | tee "$tmp/lean.log"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/lean.log"; then exit 1; fi
python -m pytest tests/test_evolution_of_value.py -q
for name in panel stress dependencies; do
  python "$here/$name.py" > "$tmp/$name.json"
  diff -u "$here/$name.json" "$tmp/$name.json"
done
python "$here/audit.py"
