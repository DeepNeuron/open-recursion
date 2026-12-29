#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../../.."
p=calibration/hermes_desk/p047/teachback
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/../Memory.lean" "$p/Teach.lean"
  python -m calibration.hermes_desk.p047.teachback.published
} > "$tmp/Replay.lean"
lean -j1 -DwarningAsError=true "$tmp/Replay.lean"
