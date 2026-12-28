#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/causal_agency
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
csv=${1:-"$d/receipts.csv"}
python -m calibration.hermes_desk.causal_agency.score "$csv" > "$tmp/report.json"
if [[ $# -eq 0 ]]; then diff -u "$d/report.json" "$tmp/report.json"; fi
(
  cd "$d"
  lean -o "$tmp/Agency.olean" Agency.lean
)
LEAN_PATH="$tmp" lean --run "$d/Replay.lean" "$csv" > "$tmp/replay"
cat "$tmp/replay"
python -m calibration.hermes_desk.causal_agency.verify "$csv" "$tmp/replay"
