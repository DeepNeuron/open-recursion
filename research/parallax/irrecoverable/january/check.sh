#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../../.."
here=research/parallax/irrecoverable
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
export LEAN_PATH="$tmp"
(
  cd "$here"
  lean -DwarningAsError=true -o "$tmp/Uncertainty.olean" Uncertainty.lean
  lean -DwarningAsError=true -o "$tmp/January.olean" january/January.lean
  lean -DwarningAsError=true --run january/January.lean january/vectors.json
  lean -DwarningAsError=true january/Freshness.lean
) | tee "$tmp/proofs"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/proofs"; then exit 1; fi
suite=research.parallax.irrecoverable.january.suite
python -m "$suite" --reference > "$tmp/client.json"
python -m "$suite" --compare "$tmp/client.json"
python -m "$suite" --freshness --reference > "$tmp/freshness.json"
python -m "$suite" --freshness --compare "$tmp/freshness.json"
python -m pytest -q tests/test_january_conformance.py tests/test_january_freshness.py tests/test_irrecoverable.py
