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
cp "$here/../math003/Conservation.lean" "$work/"
cd "$work"
export LEAN_PATH="$work:$deps"
for module in Compatibility Conservation Overlap; do
  "$leanbin" -j1 -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for theorem in fractionalPeak certificate gap interference balance midpoint dissipation compatible; do
  grep -Fxq "'Overlap.$theorem' depends on axioms: [propext, Classical.choice, Quot.sound]" log
done
echo 'All eight axiom checks passed.'
