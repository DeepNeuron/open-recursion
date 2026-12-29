#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "$here"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp ./*.lean "$work/"
python3 emit.py > "$work/Rows.lean"
leanbin=$(command -v lean)
cd "$work"
export LEAN_PATH="$work"
for module in Routing Rows Phase Certificates Grid; do
  "$leanbin" -j2 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for theorem in disks phaseRows phaseCost leakage gains phaseBudget degree_moments cubic_moments \
  nodes88 nodesQuadratic residuals88 residualsQuadratic margin sign_failure cubic_peak; do
  name="Routing.$theorem"
  line=$(grep -F "'$name' " log)
  case "$line" in
    "'$name' does not depend on any axioms"|"'$name' depends on axioms: [propext, Classical.choice, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
done
test "$(grep -Fc 'Verified 14489644 aggregate states by reversal.' log)" = 2
echo 'All 15 MATH-027 axiom checks and both executable replays passed.'
