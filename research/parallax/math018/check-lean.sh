#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
lib=$(cd "${1:?pass a clean Mathlib v4.19.0 checkout}" && pwd -P)
test "$(git -C "$lib" rev-parse HEAD)" = c44e0c8ee63ca166450922a373c7409c5d26b00b
git -C "$lib" diff --quiet HEAD --
cd "$lib"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
deps=$(lake env printenv LEAN_PATH | python3 -c 'import os,sys;print(os.pathsep.join(os.path.abspath(p) for p in sys.stdin.read().strip().split(os.pathsep) if p))')
leanbin=$(lake env which lean)
cp "$here/"*.lean "$work/"
cd "$work"
export LEAN_PATH="$work:$deps"
for module in Leakage; do
  "$leanbin" -j1 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for theorem in Leakage.transport Leakage.projected Leakage.local_system Leakage.next_label Leakage.odd_part Leakage.truncate Leakage.central Leakage.retention Leakage.late_leakage Leakage.integrated Leakage.certificate Leakage.displacement Leakage.cell Leakage.equal_leakage Leakage.matching; do
  line=$(grep -F "'$theorem' " log)
  case "$line" in
    "'$theorem' does not depend on any axioms"|"'$theorem' depends on axioms: [propext]"|"'$theorem' depends on axioms: [propext, Classical.choice, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
done
echo 'All 15 MATH-018 axiom checks passed.'
