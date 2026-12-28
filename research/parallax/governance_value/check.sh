#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version | grep -F 'version 4.19.0,'
lean -DwarningAsError=true -o "$tmp/Governance.olean" Governance.lean | tee "$tmp/log"
if grep -Eq 'sorryAx|native_decide|ofReduceBool|warning:|error:' "$tmp/log"; then exit 1; fi
LEAN_PATH="$tmp" lean -DwarningAsError=true --run Replay.lean > "$tmp/lean"
python oracle.py --rows > "$tmp/python"
cmp "$tmp/python" "$tmp/lean"
python oracle.py | tee "$tmp/counts"
cmp counts.json "$tmp/counts"
