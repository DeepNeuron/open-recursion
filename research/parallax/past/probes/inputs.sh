#!/usr/bin/env bash
set -euo pipefail
out=${1:?supply an input directory}
mkdir -p "$out"
while read -r expected name path; do
  dest="$out/$name"
  if [[ ! -e "$dest" ]]; then
    curl --fail --silent --show-error "https://raw.githubusercontent.com/$path" -o "$dest"
  fi
  test "$(git hash-object --no-filters "$dest")" = "$expected" || {
    echo "wrong input $name" >&2
    exit 1
  }
  echo "verified $name"
done < "$(dirname "$0")/sources.txt"
