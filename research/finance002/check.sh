#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -j1 -DwarningAsError=true -o "$tmp/Authorization.olean" Authorization.lean | tee "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
LEAN_PATH="$tmp" lean -j1 -DwarningAsError=true --run Replay.lean > "$tmp/hits"
python -B - "$tmp/hits" <<'PY'
from pathlib import Path
import sys
from model import Event, State, step

def walk(state, depth):
    if depth:
        for event in Event:
            nxt, ok = step(state, event)
            yield 49 if ok else 48
            yield from walk(nxt, depth - 1)

py = bytes(walk(State(), 5))
lean = Path(sys.argv[1]).read_bytes()
if len(py) != 111110 or lean != py:
    raise SystemExit(f"trace mismatch (Python {len(py)}, Lean {len(lean)})")
print(f"Lean and Python agree on all {len(py)} nonempty prefixes ({py.count(b'1')} positive).")
PY
