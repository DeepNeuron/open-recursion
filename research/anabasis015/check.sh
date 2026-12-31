#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if [[ $# == 1 ]]; then
    python -B extract.py "$1" > "$tmp/proposals.txt"
    cmp proposals.txt "$tmp/proposals.txt"
    echo "014 proposals matched"
fi
python -B policy.py > "$tmp/frozen.json"
cmp frozen.json "$tmp/frozen.json"
python -B verify.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python -B sensitivity.py > "$tmp/sensitivity.json"
cmp sensitivity.json "$tmp/sensitivity.json"
python -B link.py > "$tmp/Linked.lean"
cp Composition.lean License.lean "$tmp/"
cd "$tmp"
export LEAN_PATH=.
lean --version
for mod in Composition License Linked; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
printf 'Verified archive decision profiles: '
grep -c '^example' Linked.lean
