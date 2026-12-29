#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p047
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/Memory.lean" "$p/Published.lean"
  python -m calibration.hermes_desk.p047.published
} > "$tmp/Replay.lean"
lean -j1 -DwarningAsError=true "$tmp/Replay.lean"
