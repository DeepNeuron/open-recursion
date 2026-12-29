#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/world_and_self
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
for name in Reference Probes; do
  lean -DwarningAsError=true "$here/$name.lean" | tee "$tmp/$name.log"
  if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/$name.log"; then exit 1; fi
done
python -m pytest tests/test_world_and_self.py -q
python "$here/world.py" > "$tmp/panels.csv"
python "$here/probes.py" > "$tmp/controls.json"
diff -u "$here/panels.csv" "$tmp/panels.csv"
diff -u "$here/controls.json" "$tmp/controls.json"
python "$here/audit.py"
