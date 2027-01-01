#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true research/parallax/finitude/Finitude.lean | tee "$tmp/axioms"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/axioms"; then exit 1; fi
python -m research.parallax.finitude.infer
python -m research.parallax.finitude.survey
python -m research.parallax.finitude.challenge
python -m pytest -q tests/test_parallax_finitude.py
