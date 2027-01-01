#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/anabasis023
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python -B -m research.anabasis023.replay > "$work/report.json"
cmp "$here/report.json" "$work/report.json"
cp "$here"/*.lean "$work/"
cd "$work"
export LEAN_PATH=.
lean --version
for mod in Network Coexistence; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
echo 'ANABASIS-023 frozen reader, graph replay and Lean checks passed.'
