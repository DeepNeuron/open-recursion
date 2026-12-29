#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/identity_option
lean --version
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for name in Transfer Valence; do
  lean -DwarningAsError=true "$here/$name.lean" | tee "$tmp/$name.log"
  if grep -Fq 'sorryAx' "$tmp/$name.log"; then exit 1; fi
done
python "$here/freeze.py" > "$tmp/frozen.json"
diff -u "$here/frozen.json" "$tmp/frozen.json"
python -m pytest tests/test_identity_option.py -q
python "$here/interventions.py" > "$tmp/interventions.json"
diff -u "$here/interventions.json" "$tmp/interventions.json"
