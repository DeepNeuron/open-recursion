#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export LEAN_PATH="$tmp"
(cd ../.. && python -m calibration.self_discovered_physics.certificates) > "$tmp/Laws.lean"
cmp Laws.lean "$tmp/Laws.lean"
lean --version
for m in Span Laws Tapes
do
    lean -j1 -DElab.async=false -DwarningAsError=true -o "$tmp/$m.olean" "$m.lean"
done
