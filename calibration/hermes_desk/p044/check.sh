#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
lean -DwarningAsError=true calibration/hermes_desk/p044/Repair.lean
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m calibration.hermes_desk.p044.published > "$tmp/Published.lean"
tail -n +2 calibration/hermes_desk/p044/Published.lean >> "$tmp/Published.lean"
lean -DwarningAsError=true "$tmp/Published.lean"
