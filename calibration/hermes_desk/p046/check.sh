#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p046
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/Coevolution.lean"
  python -m calibration.hermes_desk.p046.crosscheck
} > "$tmp/Check.lean"
lean -j1 -DwarningAsError=true "$tmp/Check.lean"
