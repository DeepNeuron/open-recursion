#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/anabasis020
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python -B -m research.anabasis020.replay > "$work/report.json"
cmp "$here/report.json" "$work/report.json"
cp "$here"/*.lean "$work/"
cd "$work"
export LEAN_PATH=.
lean --version
for mod in Evolution Witnesses; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
echo 'ANABASIS-020 frozen reader, replay and Lean checks passed.'
