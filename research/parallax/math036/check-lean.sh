#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp Memory.lean Layers.lean Phase.lean Ratio.lean "$work/"
python3 emit.py > "$work/Inputs.lean"
leanbin=$(command -v lean)
cd "$work"
export LEAN_PATH="$work"
for module in Inputs Memory Layers Phase Ratio; do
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
for name in transition invariant nine history sumHistory; do
  check "Memory.$name"
done
for name in signOnly monotone13 monotone33 monotone35 variation phaseMargin; do
  check "Layers.$name"
done
for name in radial order35 order37 order39 channel leak13; do
  check "Phase.$name"
done
for name in weighted linearBound mixed foldBound; do
  check "Ratio.$name"
done
echo 'All 21 MATH-036 axiom checks passed.'
