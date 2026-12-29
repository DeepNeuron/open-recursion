#!/usr/bin/env bash
set -euo pipefail
dir=calibration/hermes_desk/p037
lean --version | grep -F 'version 4.19.0,'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$dir/../p034/Discovery.lean" "$dir/Search.lean" "$tmp/"
node "$dir/benchmark.cjs" --lean > "$tmp/Replay.lean"
(
  cd "$tmp"
  export LEAN_PATH="$tmp"
  for mod in Discovery Search Replay; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
    echo "Checked $mod"
  done
)
