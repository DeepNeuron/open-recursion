#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p051
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/Conditional.lean" "$p/Release.lean"
  python -m calibration.hermes_desk.p051.replay
} > "$tmp/Check.lean"
lean -j1 -DwarningAsError=true "$tmp/Check.lean"
