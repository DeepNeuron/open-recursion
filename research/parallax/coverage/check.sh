#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=research/parallax/coverage
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
python "$p/experiment.py" > "$temp/replay.json"
cmp "$temp/replay.json" "$p/evidence.json"
lean --version | grep -F 'version 4.19.0,'
lean "$p/Coverage.lean" | tee "$temp/lean.log"
if grep -Eq 'sorryAx|warning:|error:' "$temp/lean.log"; then exit 1; fi
python -m pytest tests/test_parallax_056.py -q
