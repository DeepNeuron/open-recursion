#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp Adaptive.lean Moving.lean "$work/"
python3 emit.py > "$work/Inputs.lean"
leanbin=$(command -v lean)
cd "$work"
export LEAN_PATH="$work"
for module in Inputs Adaptive Moving; do
  "$leanbin" -j2 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
check() {
  local line
  line=$(grep -F "'$1' " log)
  case "$line" in
    "'$1' does not depend on any axioms"|"'$1' depends on axioms: [propext]"|"'$1' depends on axioms: [propext, Classical.choice, Quot.sound]"|"'$1' depends on axioms: [propext, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
}
for name in commonSlope meanBound tangent countBounds probes treeFlag select switchCost budget; do
  check "Adaptive.$name"
done
for name in centers bridge transport delivery range24 range23 unrestrictedPool far{0..3} near{0..15} wide{0..10}; do
  check "Moving.$name"
done
echo 'All 47 MATH-035 axiom checks passed.'
