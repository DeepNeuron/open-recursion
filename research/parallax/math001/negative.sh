#!/usr/bin/env bash
# Called inside check-lean.sh after the positive fixture compiles.
set -euo pipefail
# Make both maps identity. The negative specimen remains a permutation.
sed -e '/^def y /,/^  | _ => x/cdef y (x : V) : V := x' \
    -e '/^def z /,/^  | _ => x/cdef z (x : V) : V := x' Fixture.lean > Wrong.lean
if lean -j1 Wrong.lean > wrong.log 2>&1; then
  echo "Identity mutation unexpectedly passed"
  exit 1
fi
if ! grep -Fq 'Tactic `decide` proved that the proposition' wrong.log || ! grep -qx 'is false' wrong.log; then
  cat wrong.log
  exit 1
fi
echo "Lean rejected the identity mutation"
