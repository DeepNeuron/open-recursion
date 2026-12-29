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
for module in Hierarchy Replay; do
  "$leanbin" -j1 -DElab.async=false -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for theorem in Hierarchy.paired Hierarchy.centered Hierarchy.split_mask Hierarchy.outside_factor Hierarchy.pool Hierarchy.ledger Hierarchy.cost Hierarchy.tail_bound Hierarchy.controller Hierarchy.plateau Hierarchy.mask_ledger Hierarchy.degree_cost Hierarchy.monotone_mix Replay.row_cover Replay.trace_bound Replay.extract Replay.diagonal_charge Replay.transfer Replay.song_scale Replay.saturation Replay.alternating Replay.soft_active; do
  line=$(grep -F "'$theorem' " log)
  case "$line" in
    "'$theorem' does not depend on any axioms"|"'$theorem' depends on axioms: [propext]"|"'$theorem' depends on axioms: [propext, Classical.choice, Quot.sound]") ;;
    *) echo "Unexpected axiom list $line"; exit 1 ;;
  esac
done
echo 'All twenty-two MATH-013 axiom checks passed.'
