#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p049b
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/../p048/Recognition.lean" "$p/Elicit.lean" "$p/Release.lean"
  python -m calibration.hermes_desk.p049b.replay
} > "$tmp/Replay.lean"
lean -j1 -DwarningAsError=true "$tmp/Replay.lean"
sed -E '/^theorem observed/ {s/= false := by decide/= FLIP := by decide/; s/= true := by decide/= false := by decide/; s/= FLIP := by decide/= true := by decide/;}' \
  "$tmp/Replay.lean" > "$tmp/Opposite.lean"
if lean -j1 -DwarningAsError=true "$tmp/Opposite.lean" > "$tmp/log" 2>&1; then
  echo "Accepted the opposite verdict"
  exit 1
fi
grep -q 'decide' "$tmp/log"
echo "Verified public margins and rejected opposite verdict"
