#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/skill_provenance
python -m calibration.hermes_desk.skill_provenance.score >/dev/null
lean "$d/Geometry.lean"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
lean --run "$d/Replay.lean" "$d/responses.csv" >"$tmp"
python -m calibration.hermes_desk.skill_provenance.verify "$d/responses.csv" "$tmp"
