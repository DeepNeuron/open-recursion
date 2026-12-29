#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp ../math027/{Routing,Phase}.lean ../math028/Transport.lean *.lean "$work/"
python3 ../math027/emit.py > "$work/Rows.lean"
python3 ../math028/emit.py > "$work/Grids.lean"
python3 emit.py > "$work/Tables.lean"
leanbin=$(command -v lean)
cd "$work"
export LEAN_PATH="$work"
for module in Light Routing Rows Phase Grids Transport Rules Tables Certificates; do
  "$leanbin" -j2 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for theorem in partitions expensive upper lower light tension margins; do
  name="Joint.$theorem"
  line=$(grep -F "'$name' " log)
  case "$line" in
    "'$name' does not depend on any axioms"|"'$name' depends on axioms: [propext, Classical.choice, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
done
echo 'All 7 MATH-029 axiom checks passed.'
