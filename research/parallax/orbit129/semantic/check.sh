#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export LEAN_PATH="$build"
lean -DwarningAsError=true -o "$build/Bounds.olean" Bounds.lean
lean -DwarningAsError=true -o "$build/Tight.olean" Tight.lean
lean -DwarningAsError=true Audit.lean
