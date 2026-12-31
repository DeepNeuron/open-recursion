#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for item in freeze:frozen transfer:report bridge:bridge; do
    python -B "${item%:*}.py" > "$tmp/result.json"
    cmp "${item#*:}.json" "$tmp/result.json"
done
python -B link.py > "$tmp/Linked.lean"
cp ../anabasis009/{Machine,Replay}.lean Trace.lean Boundary.lean "$tmp/"
cd "$tmp"
export LEAN_PATH=.
lean --version
for mod in Machine Replay Trace Boundary Linked; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
