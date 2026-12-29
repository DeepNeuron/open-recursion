#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p048
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat "$p/Recognition.lean" "$p/Published.lean" >"$tmp/Verification.lean"
python -m calibration.hermes_desk.p048.published >>"$tmp/Verification.lean"
lean -j1 -DwarningAsError=true "$tmp/Verification.lean"
