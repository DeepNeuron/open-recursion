#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ld=$(cd "${1:?provide LeanDuet checkout}" && pwd -P)
test "$(git -C "$ld" rev-parse HEAD)" = 66d9b124a2782fbec2bb90aff348d0b89037de15
if [[ $# == 2 ]]; then
  ml=$(cd "$2" && pwd -P)
  test "$(git -C "$ml" rev-parse HEAD)" = c44e0c8ee63ca166450922a373c7409c5d26b00b
  git -C "$ml" diff --quiet HEAD --
  deps=$(cd "$ml" && lake env printenv LEAN_PATH | python3 -c 'import os,sys; print(os.pathsep.join(os.path.abspath(p) for p in sys.stdin.read().strip().split(os.pathsep) if p))')
  export LEAN_PATH="$deps"
  leanbin=$(cd "$ml" && lake env which lean)
  export PATH="$(dirname "$leanbin"):$PATH"
else
  : "${LEAN_PATH:?provide a clean Mathlib checkout or a prepared absolute LEAN_PATH}"
fi
python3 -B replay.py "$ld"
