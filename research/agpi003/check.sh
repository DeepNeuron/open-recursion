#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/agpi003
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version | grep -F 'version 4.19.0,'
lean "$d/Right.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|warning:|error:' "$tmp/proofs"; then exit 1; fi
python -m research.agpi003.observer > "$tmp/results"
diff -u "$d/observer.json" "$tmp/results"
python -m pytest tests/test_agpi003.py tests/test_agpi003_observer.py -q
