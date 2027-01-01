#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/exteriority
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
for file in SafeDetection Exteriority; do
  lean -DwarningAsError=true "$here/$file.lean" | tee "$tmp/$file"
  if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/$file"; then exit 1; fi
done
python -m research.parallax.exteriority.checker
python -m research.parallax.exteriority.challenge
python -m pytest -q tests/test_parallax_exteriority.py
