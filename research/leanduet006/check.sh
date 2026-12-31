#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export LEAN_PATH="$tmp" PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
sha256sum -c design.sha256
lean --version
for unit in Foundations Worlds Freedom Probes;do
    lean -DwarningAsError=true -o "$tmp/$unit.olean" "$unit.lean"
done
lean -DwarningAsError=true Check.lean > "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms";then exit 1;fi
cmp axioms.txt "$tmp/axioms"
echo "Lean checks passed"
python synth.py > "$tmp/machines"
cmp machines.json "$tmp/machines"
"${CC:-cc}" -O2 -std=c11 -Wall -Wextra -Werror census.c -o "$tmp/census"
"$tmp/census" > "$tmp/census.json"
cmp census.json "$tmp/census.json"
python audit.py > "$tmp/audit"
cmp audit.json "$tmp/audit"
echo "Synthesis, exhaustive control census and independent finite checks reproduced"
