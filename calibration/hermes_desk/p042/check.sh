#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
lean -DwarningAsError=true calibration/hermes_desk/p042/Routing.lean
lean -DwarningAsError=true calibration/hermes_desk/p042/Panel.lean
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m calibration.hermes_desk.p042.published > "$tmp/Published.lean"
tail -n +2 calibration/hermes_desk/p042/Published.lean >> "$tmp/Published.lean"
lean -DwarningAsError=true "$tmp/Published.lean"
