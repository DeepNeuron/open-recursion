#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/self_knowledge
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true "$here/SelfKnowledge.lean" | tee "$tmp/lean.log"
if grep -Eq 'sorryAx|ofReduceBool|ofReduceNat' "$tmp/lean.log"; then exit 1; fi
python -m pytest tests/test_self_knowledge.py -q
python "$here/paired.py" > "$tmp/census.json"
diff -u "$here/census.json" "$tmp/census.json"
python "$here/audit.py"
python "$here/stress.py" > "$tmp/stress.json"
diff -u "$here/stress.json" "$tmp/stress.json"
