#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
P=calibration/hermes_desk/p045
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$P/Rupture.lean"
  python -m calibration.hermes_desk.p045.published
  cat "$P/Published.lean"
} > "$tmp/Replay.lean"
lean -j1 -DwarningAsError=true "$tmp/Replay.lean"
