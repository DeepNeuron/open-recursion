#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export LEAN_PATH="$tmp"
for file in Closure History Grid Extent; do
  lean -j1 -DwarningAsError=true -o "$tmp/$file.olean" "research/hephaestus016/$file.lean"
done | tee "$tmp/axioms"
test "$(grep -Ec 'depends on axioms|does not depend on any axioms' "$tmp/axioms")" = 20
if grep -E 'sorryAx|ofReduceBool' "$tmp/axioms"; then exit 1; fi
python3 - <<'PY'
from research.hephaestus016 import standing as s

past = [r for r in s.rules() if s.fits(r, s.HISTORY, 1)]
future = [g for g in s.rules() if any((f ^ g).bit_count() <= 7 for f in past)]
shared = [p for p in s.GRID if all(g & s.BIT[p] for g in future)]
least = min(g.bit_count() for g in future)
if least != 13 or shared != [(1, 6), (1, 7), (1, 8), (2, 7), (2, 8), (3, 8)]:
    raise ValueError((least, shared))
print(len(past), "past rules,", len(future), "future rules,", least, "minimum declines")
print("Common declines:", shared)
PY
