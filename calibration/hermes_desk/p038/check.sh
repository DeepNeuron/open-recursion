#!/usr/bin/env bash
set -euo pipefail
lean --version | grep -F 'version 4.19.0,'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp calibration/hermes_desk/p038/Translation.lean "$tmp/"
python -m calibration.hermes_desk.p038.certificate > "$tmp/Ballots.lean"
(
  cd "$tmp"
  export LEAN_PATH="$tmp"
  for mod in Translation Ballots; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
    echo "Checked $mod"
  done
)
