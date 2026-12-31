#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset PYTHONOPTIMIZE
lean --version
lean -DwarningAsError=true Siblings.lean > "$tmp/proofs"
if grep -q 'sorryAx' "$tmp/proofs"; then exit 1; fi
cmp axioms.txt "$tmp/proofs"
python -B audit.py > "$tmp/results"
cmp audit.json "$tmp/results"
echo "Affinity VI proofs and four-regime census replay passed"
