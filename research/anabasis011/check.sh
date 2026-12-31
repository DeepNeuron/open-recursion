#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -B plan.py > "$tmp/frozen.json"
cmp frozen.json "$tmp/frozen.json"
python -B transfer.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
if [[ $# == 1 ]]; then
    python -B bridge.py "$1" > "$tmp/reuse.json"
    cmp reuse.json "$tmp/reuse.json"
    echo "010 replay matched"
fi
python -B link.py > "$tmp/Linked.lean"
cp Adaptive.lean Fixed.lean History.lean "$tmp/"
cd "$tmp"
export LEAN_PATH=.
lean --version
for mod in Adaptive Fixed History Linked; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
