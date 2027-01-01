#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/anabasis021
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python -B -m research.anabasis021.replay > "$work/report.json"
cmp "$here/report.json" "$work/report.json"
cp "$here"/*.lean "$work/"
cd "$work"
export LEAN_PATH=.
lean --version
for mod in Clocks Prediction; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
echo 'ANABASIS-021 frozen reader, replay and Lean checks passed.'
