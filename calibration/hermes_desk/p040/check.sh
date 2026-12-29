#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -m calibration.hermes_desk.p040.certificate > "$tmp/Check.lean"
# Keep Revision.lean usable as a template, with generated inputs only in tmp.
tail -n +2 calibration/hermes_desk/p040/Revision.lean >> "$tmp/Check.lean"
lean -DwarningAsError=true "$tmp/Check.lean"
lean -DwarningAsError=true calibration/hermes_desk/p040/Panel.lean
python -m calibration.hermes_desk.p040.published > "$tmp/Published.lean"
tail -n +2 calibration/hermes_desk/p040/Published.lean >> "$tmp/Published.lean"
lean -DwarningAsError=true "$tmp/Published.lean"
