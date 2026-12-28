#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p052b
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/Repair.lean" "$p/Release.lean"
  python -m calibration.hermes_desk.p052b.replay
} >"$tmp/Replay.lean"
lean -j1 -DwarningAsError=true "$tmp/Replay.lean"
for alt in supports refutes inconclusive; do
  if grep -q "^theorem observed .* = [.]$alt " "$tmp/Replay.lean"; then continue; fi
  sed -E "/^theorem observed/ s/= [.][a-z]+ :=/= .$alt :=/" "$tmp/Replay.lean" > "$tmp/False.lean"
  if lean -j1 -DwarningAsError=true "$tmp/False.lean" >"$tmp/error" 2>&1; then
    echo "Accepted an incorrect verdict"
    exit 1
  fi
  grep -q "decide" "$tmp/error"
done
echo "Verified the pooled constraints and rejected both alternative outcomes"
