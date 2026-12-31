#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/irrecoverable
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true "$here/Uncertainty.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/proofs"; then exit 1; fi
python -m research.parallax.irrecoverable.audit > "$tmp/report.json"
diff -u "$here/report.json" "$tmp/report.json"
python -m pytest -q tests/test_irrecoverable.py tests/test_retry_freshness.py tests/test_retry_lineage.py
