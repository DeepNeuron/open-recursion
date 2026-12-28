#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/skill_debt
python -m calibration.hermes_desk.skill_debt.score >/dev/null
lean "$d/Debt.lean"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
lean --run "$d/Replay.lean" "$d/responses.csv" >"$tmp"
python -m calibration.hermes_desk.skill_debt.verify "$d/responses.csv" "$tmp"
