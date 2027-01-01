#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
here=research/anabasis025
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python -B -m research.anabasis025.replay > "$work/report.json"
cmp "$here/report.json" "$work/report.json"
cp "$here"/*.lean "$work/"
cd "$work"
export LEAN_PATH=.
lean --version
for mod in Grounding SixTokens; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
echo 'ANABASIS-025 frozen reader, forward replay, archive erasures and Lean checks passed.'
