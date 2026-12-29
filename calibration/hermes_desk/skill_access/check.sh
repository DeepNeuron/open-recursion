#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/skill_access
python -m calibration.hermes_desk.skill_access.score >/dev/null
lean "$d/Access.lean"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
lean --run "$d/Replay.lean" "$d/responses.csv" >"$tmp"
python -m calibration.hermes_desk.skill_access.verify "$d/responses.csv" "$tmp"
