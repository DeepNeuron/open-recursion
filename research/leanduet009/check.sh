#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
lean --version
lean -DwarningAsError=true Mutual.lean > "$tmp/report"
if grep -q 'sorryAx' "$tmp/report"; then exit 1; fi
cmp axioms.txt "$tmp/report"
for name in audit switches; do
  python "$name.py" > "$tmp/$name"
  cmp "$name.json" "$tmp/$name"
done
echo "Mutual transformation proofs, registered census and plan-switching checks passed"
