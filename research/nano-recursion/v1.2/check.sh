#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export LEAN_PATH="$build"
for unit in Proof Singles Run; do
  lean -DwarningAsError=true -o "$build/$unit.olean" -c "$build/$unit.c" "$unit.lean"
done
leanc -O2 -o "$build/run" "$build/Proof.c" "$build/Singles.c" "$build/Run.c"
"$build/run" pairs.txt
# Negative controls deliberately corrupt the first row, preserving row count.
for mutant in digit witness; do
  awk -v m="$mutant" 'NR==1 {
    if(m=="digit") $4=$3
    else $5="0" substr($5,2)
  } {print}' pairs.txt > "$build/bad.txt"
  if "$build/run" "$build/bad.txt" >"$build/log" 2>&1; then
    echo "accepted invalid $mutant" >&2
    exit 1
  fi
  grep -q 'invalid pair 1$' "$build/log" || { cat "$build/log"; exit 1; }
done
echo "Lean rejected identical twins and a broken witness"
