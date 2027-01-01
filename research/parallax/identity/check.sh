#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true research/parallax/identity/Identity.lean | tee "$tmp/axioms"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/axioms"; then exit 1; fi
python -m research.parallax.identity.infer
python -m research.parallax.identity.challenge
python -m pytest -q tests/test_parallax_identity.py
