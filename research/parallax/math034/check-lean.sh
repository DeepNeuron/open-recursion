#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp Transport.lean "$work/"
python3 emit.py > "$work/SunData.lean"
leanbin=$(command -v lean)
cd "$work"
export LEAN_PATH="$work"
for module in SunData Transport; do
  "$leanbin" -j2 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for name in bias signal control averaging leakage scales cutoff lines edgeBounds; do
  line=$(grep -F "'Resonance.$name' " log)
  case "$line" in
    "'Resonance.$name' does not depend on any axioms"|"'Resonance.$name' depends on axioms: [propext, Classical.choice, Quot.sound]"|"'Resonance.$name' depends on axioms: [propext, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
done
echo 'All 9 MATH-034 axiom checks passed.'
