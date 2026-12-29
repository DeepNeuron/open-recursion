#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/skill_rejections
python -m calibration.hermes_desk.skill_rejections.score >/dev/null
python -m calibration.hermes_desk.skill_rejections.tables | diff -u "$d/TABLES.md" -
python -m calibration.hermes_desk.skill_rejections.tables --ledger | diff -u "$d/ledger.csv" -
lean "$d/Ordering.lean"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
lean --run "$d/Replay.lean" "$d/responses.csv" >"$tmp"
python -m calibration.hermes_desk.skill_rejections.verify "$d/responses.csv" "$tmp"
extra=$(mktemp)
trap 'rm -f "$tmp" "$extra"' EXIT
lean --run "$d/Contrast.lean" "$tmp" >"$extra"
python -m calibration.hermes_desk.skill_rejections.contrast | diff -u - "$extra"
cat "$extra"
