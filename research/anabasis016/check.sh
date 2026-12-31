#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/anabasis016
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -B -m research.anabasis016.anchors > "$tmp/frozen.json"
cmp "$here/frozen.json" "$tmp/frozen.json"
python -B -m research.anabasis016.replay > "$tmp/report.json"
cmp "$here/report.json" "$tmp/report.json"
cp "$here"/*.lean "$tmp/"
cd "$tmp"
export LEAN_PATH=.
lean --version
for mod in Recovery Seven; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
echo 'Frozen plans, direct replay and Lean checks passed.'
