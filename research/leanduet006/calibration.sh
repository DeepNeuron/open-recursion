#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export LEAN_PATH="$tmp"
for unit in Foundations Worlds Freedom Probes Calibration;do
    lean -DwarningAsError=true -o "$tmp/$unit.olean" "$unit.lean"
done
lean -DwarningAsError=true Postscript.lean > "$tmp/report"
if grep -q sorryAx "$tmp/report"; then exit 1;fi
cmp calibration-axioms.txt "$tmp/report"
echo "Calibration supplement verified"
