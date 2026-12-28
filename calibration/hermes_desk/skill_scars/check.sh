#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/skill_scars
python -m calibration.hermes_desk.skill_scars.score >/dev/null
lean "$d/Scars.lean"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
python -m calibration.hermes_desk.skill_scars.tables | diff -u "$d/TABLES.md" -
lean --run "$d/Replay.lean" "$d/responses.csv" >"$tmp"
python -m calibration.hermes_desk.skill_scars.verify "$d/responses.csv" "$tmp"
lean --run "$d/Balance.lean" "$d/responses.csv" >"$tmp"
python -m calibration.hermes_desk.skill_scars.balanced | diff -u - "$tmp"
echo 'Matched all 48 exploratory balance audit lines.'
