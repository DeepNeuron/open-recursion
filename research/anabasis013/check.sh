#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -B calibration.py > "$tmp/frozen.json"
cmp frozen.json "$tmp/frozen.json"
python -B replay.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
if [[ $# == 1 ]]; then
    python -B compare012.py "$1"
fi
python -B link.py > "$tmp/Linked.lean"
cp Discovery.lean History.lean Closure.lean "$tmp/"
cd "$tmp"
export LEAN_PATH=.
lean --version
for mod in Discovery History Closure Linked; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
done | tee axioms
if grep -q sorryAx axioms; then exit 1; fi
printf 'Checked calibration and language examples: '
grep -c '^example' Linked.lean
