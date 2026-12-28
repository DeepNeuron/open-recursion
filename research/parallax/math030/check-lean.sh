#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp ../math027/{Routing,Phase}.lean ../math028/Transport.lean ../math029/Light.lean Bound.lean "$work/"
python3 ../math027/emit.py > "$work/Rows.lean"
python3 ../math028/emit.py > "$work/Grids.lean"
leanbin=$(command -v lean)
(
  cd "$work"
  export LEAN_PATH="$work"
  for module in Routing Rows Phase Grids Transport Light Bound; do
    "$leanbin" -j2 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
  done
) | tee "$work/log"
for name in Routing.gains Transport.signal Transport.leakage28 Joint.light \
  MediationBound.orders MediationBound.combine MediationBound.rounding MediationBound.excluded MediationBound.correlation; do
  line=$(grep -F "'$name' " "$work/log")
  case "$line" in
    "'$name' does not depend on any axioms"|"'$name' depends on axioms: [propext, Classical.choice, Quot.sound]"|"'$name' depends on axioms: [propext, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
done
echo 'All 9 axiom checks passed, including five MATH-030 lemmas.'
"$leanbin" -DwarningAsError=true --run Replay.lean rules/*.jsonl
