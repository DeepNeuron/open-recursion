#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
lean -DwarningAsError=true -o "$tmp/Mutual.olean" Mutual.lean > "$tmp/parent"
cmp axioms.txt "$tmp/parent"
cd affinity
LEAN_PATH="$tmp" lean -DwarningAsError=true Affinity.lean > "$tmp/child"
if grep -q 'sorryAx' "$tmp/child"; then exit 1; fi
cmp axioms.txt "$tmp/child"
python audit.py > "$tmp/audit"
cmp audit.json "$tmp/audit"
echo "Ordered recurrence proofs and all seven generator tables passed"
