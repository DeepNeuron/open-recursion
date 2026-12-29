#!/usr/bin/env bash
# Use a clean Mathlib v4.19.0 checkout prepared as in README.md.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
lib=$(cd "${1:?pass the Mathlib checkout}" && pwd -P)
pin=c44e0c8ee63ca166450922a373c7409c5d26b00b
test "$(git -C "$lib" rev-parse HEAD)" = "$pin"
git -C "$lib" diff --quiet HEAD --
cd "$lib"
lean --version | grep -F 'version 4.19.0,'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# Lake may return paths relative to its working directory.
deps=$(lake env printenv LEAN_PATH | python3 -c 'import os,sys;print(os.pathsep.join(os.path.abspath(p) for p in sys.stdin.read().strip().split(os.pathsep) if p))')
leanbin=$(lake env which lean)
cp "$here/"*.lean "$work/"
cd "$work"
export LEAN_PATH="$work:$deps"
for module in Moments Affine Rank Slack Barrier Symmetric; do
  echo "Checking $module"
  "$leanbin" -j1 -DwarningAsError=true -o "$module.olean" "$module.lean"
done | tee log
for theorem in captured affine spectral fullTest truncated flat symmetric joint smallTail derivativeStep unitBound; do
  grep -Fxq "'Coherence.$theorem' depends on axioms: [propext, Classical.choice, Quot.sound]" log
done
echo 'All eleven theorem axiom audits passed.'
