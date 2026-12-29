#!/usr/bin/env bash
# Run from a Lean 4.33.0 environment with the pinned PSI checkout as $1.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
psi=$(cd "${1:?path to physical-superintelligence/aaronson-ambainis}" && pwd)
pin=2a6ceaef872ae993708950f951989134084b851a
test "$(git -C "$psi" rev-parse HEAD)" = "$pin"
test "$(lean --version | cut -d' ' -f3 | tr -d ,)" = 4.33.0
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
git -C "$psi" archive "$pin" AaronsonAmbainis | tar -xf -
cp "$here/"*.lean .
python3 "$here/emit.py" > Fixture.lean
deps=$(cd "$psi" && lake env printenv LEAN_PATH)
export LEAN_PATH="$work:$deps"
# In small-memory mode use just the Mathlib imports needed by the proof.
# The statements, definitions and proof bodies come from git archive.
if [[ ${2:-} == --small ]]; then
  sed -i '1cimport Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic\nimport Mathlib.Algebra.MvPolynomial.CommRing\nimport Mathlib.Algebra.MvPolynomial.Degrees\nimport Mathlib.LinearAlgebra.Matrix.Determinant.Basic\nimport Mathlib.Tactic.Ring' AaronsonAmbainis/Defs.lean
fi
for f in AaronsonAmbainis/{Defs,Statements,DetDefs,DetBij/{Basic,Identity,Perm,Bijection}} Accounting Local Walk Stack Endpoint Butterfly Compare Witness Fixture; do
  echo "Checking $f"
  lean -j1 -o "$f.olean" "$f.lean"
done | tee log
if grep -E 'sorryAx|uses .sorry.|^.*error:' log; then exit 1; fi
for thm in Butterfly.constructive reference candidate concrete legalWings Butterfly.walk Butterfly.repair_law Butterfly.Stack.preserve Butterfly.Stack.collision Butterfly.walkToPSI; do
  grep -Fqx "'$thm' depends on axioms: [propext, Classical.choice, Quot.sound]" log
done
bash "$here/negative.sh"
