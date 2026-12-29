#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export LEAN_PATH="$build"
for mod in Panel Rings Terminal Precedence; do
    lean -DwarningAsError=true -o "$build/$mod.olean" "$mod.lean"
done
lean -DwarningAsError=true Audit.lean | tee "$build/log"
if grep -q sorryAx "$build/log"; then exit 1; fi
