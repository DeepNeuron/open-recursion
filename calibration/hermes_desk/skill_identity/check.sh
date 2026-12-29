#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/skill_identity
python -m calibration.hermes_desk.skill_identity.score >/dev/null
lean "$d/Identity.lean"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
lean --run "$d/Replay.lean" "$d/responses.csv" >"$tmp"
python -m calibration.hermes_desk.skill_identity.verify "$d/responses.csv" "$tmp"
