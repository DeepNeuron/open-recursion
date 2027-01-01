#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/anabasis022
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python -B -m research.anabasis022.replay > "$work/report.json"
cmp "$here/report.json" "$work/report.json"
cp "$here"/*.lean "$work/"
cd "$work"
lean --version
for mod in Geometry Witness; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
echo 'ANABASIS-022 frozen reader, replay and Lean checks passed.'
