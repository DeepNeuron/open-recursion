#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$here"
python -B freeze.py > "$tmp/frozen.json"
cmp frozen.json "$tmp/frozen.json"
python -B transfer.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python -B lookup.py
if [[ $# == 1 ]]; then
    python -B bridge.py "$1" > "$tmp/reuse.json"
    cmp reuse.json "$tmp/reuse.json"
    echo "008 replay matched"
fi
cp Machine.lean Replay.lean Cost.lean "$tmp/"
python -B link.py > "$tmp/Linked.lean"
cd "$tmp"
export LEAN_PATH=.
lean --version
for mod in Machine Replay Cost Linked; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
