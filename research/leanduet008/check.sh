#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
lean --version
lean -DwarningAsError=true Sovereign.lean > "$tmp/report"
if grep -q 'sorryAx' "$tmp/report"; then exit 1; fi
cmp axioms.txt "$tmp/report"
python audit.py > "$tmp/counts"
cmp audit.json "$tmp/counts"
python menus.py > "$tmp/menus"
cmp menus.json "$tmp/menus"
echo "Lean, finite dialogue census and joint menu supplement passed"
