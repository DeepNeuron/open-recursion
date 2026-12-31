#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
here=research/anabasis014
python -B "$here/keep.py" > "$tmp/commitment"
cmp "$here/frozen.sha256" "$tmp/commitment"
python -B -m research.anabasis014.score > "$tmp/report.json"
cmp "$here/report.json" "$tmp/report.json"
python -B -m research.anabasis014.codebook
if [[ $# == 1 ]]; then
    python -B -m research.anabasis014.bridge "$1"
fi
python -B -m research.anabasis014.link > "$tmp/Linked.lean"
cp "$here"/*.lean "$tmp/"
cd "$tmp"
export LEAN_PATH=.
lean --version
for mod in Foresight Cancellation Certificates Linked; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
printf 'Checked literal optimum examples: '
grep -c '^example' Linked.lean
