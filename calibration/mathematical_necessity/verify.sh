#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export LEAN_PATH="$tmp"
(cd ../.. && python -m calibration.mathematical_necessity.export) > "$tmp/Learned.lean"
cmp Learned.lean "$tmp/Learned.lean"
lean --version
for m in Patterns Ring Necessity Budget Adaptive Learned
do
    lean -j1 -DElab.async=false -DwarningAsError=true -o "$tmp/$m.olean" "$m.lean"
done
