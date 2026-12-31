#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
export LEAN_PATH="$out"
lean --version
for m in Evidence Threshold Prefix Lower Upper Order Race Upfront; do
  lean -j1 -DElab.async=false -DwarningAsError=true -o "$out/$m.olean" "$m.lean"
done
