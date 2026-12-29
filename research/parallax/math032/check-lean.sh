#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp ../math027/{Routing,Phase}.lean ../math028/Transport.lean ../math029/Rules.lean Propagation.lean "$work/"
python3 ../math027/emit.py > "$work/Rows.lean"
python3 ../math028/emit.py > "$work/Grids.lean"
python3 emit.py > "$work/NetData.lean"
leanbin=$(command -v lean)
cd "$work"
export LEAN_PATH="$work"
for module in Routing Rows Phase Grids Transport Rules NetData Propagation; do
  "$leanbin" -j2 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for name in Transport.signal Network.balanced Network.bound Network.signed Network.allocations; do
  line=$(grep -F "'$name' " log)
  case "$line" in
    "'$name' does not depend on any axioms"|"'$name' depends on axioms: [propext]"|"'$name' depends on axioms: [propext, Classical.choice, Quot.sound]"|"'$name' depends on axioms: [propext, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
done
echo 'All 5 axiom checks passed, including four MATH-032 lemmas.'
