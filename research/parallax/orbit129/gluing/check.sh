#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export LEAN_PATH="$build"
lean -DwarningAsError=true -o "$build/Panel.olean" Panel.lean
(cd ../comparison && lean -DwarningAsError=true -o "$build/Overlap.olean" Overlap.lean)
lean -DwarningAsError=true Certificate.lean
