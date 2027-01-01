#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
(
  cd research/finance003
  lean -j1 -DwarningAsError=true -o "$tmp/Discretion.olean" Discretion.lean | tee "$tmp/axioms"
  if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
  LEAN_PATH="$tmp" lean -j1 -DwarningAsError=true --run Replay.lean > "$tmp/matrix"
)
python -B - "$tmp/matrix" <<'PY'
from pathlib import Path
import sys
from research.finance003.challenge import audit

if not __debug__:
    raise SystemExit("Run with Python assertions enabled")
n, expected = audit()
actual = Path(sys.argv[1]).read_bytes()
if len(expected) != 288**2 or expected != actual:
    raise SystemExit(f"Matrix mismatch (Python {len(expected)}, Lean {len(actual)})")
print(f"{n} plans, {len(actual)} pairs, {actual.count(b'1')} refinements. Lean and Python agree.")
PY
