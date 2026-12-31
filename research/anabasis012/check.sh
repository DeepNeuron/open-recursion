#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -B experiment.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python -B link.py > "$tmp/Panel.lean"
cp Order.lean Odds.lean Cost.lean "$tmp/"
cd "$tmp"
export LEAN_PATH=.
lean --version
for mod in Order Odds Cost Panel; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
printf 'Verified probability and decoding examples: '
grep -c '^example' Panel.lean
