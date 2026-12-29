#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp ../math027/{Routing,Phase}.lean Transport.lean "$work/"
python3 ../math027/emit.py > "$work/Rows.lean"
python3 emit.py > "$work/Grids.lean"
leanbin=$(command -v lean)
cd "$work"
export LEAN_PATH="$work"
for module in Routing Rows Phase Grids Transport; do
  "$leanbin" -j2 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for theorem in budget coverage mass signal leakage28 top control boundary; do
  name="Transport.$theorem"
  line=$(grep -F "'$name' " log)
  case "$line" in
    "'$name' does not depend on any axioms"|"'$name' depends on axioms: [propext, Classical.choice, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
done
echo 'All 8 MATH-028 axiom checks passed.'
