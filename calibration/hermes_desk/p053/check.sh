#!/usr/bin/env bash
# Use a local LEAN_PATH, or pass a Mathlib v4.19.0 checkout with built imports.
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p053
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python "$p/sources.py" > "$tmp/Proofs.lean"
if [[ $# -eq 1 ]]; then
  (cd "$1" && lake env lean -j1 -DElab.async=false -DwarningAsError=true "$tmp/Proofs.lean")
else
  lean -j1 -DElab.async=false -DwarningAsError=true "$tmp/Proofs.lean"
fi
{
  cat "$p/Counts.lean" "$p/Release.lean"
  python -m calibration.hermes_desk.p053.replay
} > "$tmp/Report.lean"
lean -j1 -DwarningAsError=true "$tmp/Report.lean"
