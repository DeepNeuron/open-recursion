#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean -DwarningAsError=true -o "$tmp/Memory.olean" Memory.lean > "$tmp/core"
cmp axioms.txt "$tmp/core"
LEAN_PATH="$tmp" lean -DwarningAsError=true Sequence.lean > "$tmp/report"
if grep -q 'sorryAx' "$tmp/report"; then exit 1; fi
cmp sequence-axioms.txt "$tmp/report"
python -B - <<'PY'
from memory import count
total = 0
for n in range(31):
    for a in range(n+1):
        b = n-a
        for z in range(a*b+1):
            ways = count(a, b, z)
            interior = min(a, b, z, a*b-z) >= 2
            if ways == 0 or (ways > 1) != interior:
                raise ValueError((a, b, z, ways))
            total += 1
print('Multiplicity criterion agrees on', total, 'exact observations through length 30')
PY
