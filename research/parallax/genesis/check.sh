#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/genesis
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true "$here/Genesis.lean" | tee "$tmp/axioms"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/axioms"; then exit 1; fi
python -m research.parallax.genesis.discover
python -m research.parallax.genesis.challenge > "$tmp/census"
cat "$tmp/census"
diff -u "$here/census.txt" "$tmp/census"
python -m pytest -q tests/test_parallax_genesis.py
