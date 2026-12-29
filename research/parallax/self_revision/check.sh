#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/self_revision
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true "$here/Revision.lean" | tee "$tmp/proofs"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/proofs"; then exit 1; fi
python "$here/revision.py" > "$tmp/report.json"
diff -u "$here/report.json" "$tmp/report.json"
python "$here/audit.py"
python -m pytest tests/test_self_revision.py -q
