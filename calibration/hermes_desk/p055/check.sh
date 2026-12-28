#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p055
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/Lexical.lean" "$p/Release.lean" "$p/Constant.lean"
  python -m calibration.hermes_desk.p055.replay
} > "$tmp/Check.lean"
lean -j1 -DwarningAsError=true "$tmp/Check.lean"
