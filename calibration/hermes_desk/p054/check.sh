#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
# Re-elaborate all four original bodies and the eight edited declarations.
bash calibration/hermes_desk/p053/check.sh "$@"
p=calibration/hermes_desk/p054
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
  cat "$p/Negation.lean" "$p/Release.lean"
  python -m calibration.hermes_desk.p054.replay
} > "$tmp/NegationReport.lean"
lean -j1 -DwarningAsError=true "$tmp/NegationReport.lean"
