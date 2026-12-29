#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p055b
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/Repair.lean" "$p/Release.lean"
  python -m calibration.hermes_desk.p055b.replay
  cat "$p/Observed.lean"
} > "$tmp/Replay.lean"
lean -j1 -DwarningAsError=true "$tmp/Replay.lean"
for wrong in supports refutes inconclusive; do
  if grep -q "^theorem observed .* = \\.$wrong " "$tmp/Replay.lean"; then
    continue
  fi
  sed -E "/^theorem observed /s/= \\.[a-z]+ :=/= .$wrong :=/" \
    "$tmp/Replay.lean" > "$tmp/Other.lean"
  if lean -j1 -DwarningAsError=true "$tmp/Other.lean" > "$tmp/log" 2>&1; then
    echo "Unexpected verdict accepted: $wrong"
    exit 1
  fi
  grep -q decide "$tmp/log"
  echo "Rejected $wrong"
done
echo 'Verified public margins and registered outcome'
