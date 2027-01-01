#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/admissibility
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true --run "$here/Admissibility.lean" "$here/cases.json" | tee "$tmp/lean"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/lean"; then exit 1; fi
python -m research.parallax.admissibility.checker > "$tmp/reports.json"
python -m research.parallax.admissibility.audit
python -m pytest -q tests/test_parallax_admissibility.py
