#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/jurisdiction
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true "$here/Jurisdiction.lean" | tee "$tmp/axioms"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/axioms"; then exit 1; fi
lean -DwarningAsError=true --run "$here/Replay.lean" "$here/cases.json"
python -m research.parallax.jurisdiction.checker > "$tmp/plans.json"
python -m research.parallax.jurisdiction.challenge
python -m pytest -q tests/test_parallax_jurisdiction.py
