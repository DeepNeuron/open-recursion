#!/usr/bin/env bash
# Give the fixed Part IV decoder room for examples and a one-line observation.
set -euo pipefail
cd "$(dirname "$0")/../.."
src=$(mktemp --suffix=.cpp)
trap 'rm -f "$src"' EXIT
sed -e 's/512/768/g; s/256/512/g' \
    -e "s/line\[0\]=='c'/line[0]=='c' || line[0]=='m'/" \
    -e "/const auto \&legal=/i\        bool memo = line[0]=='m';" \
    -e 's/for (bool typed:{false,true})/for (bool typed:{!memo})/' \
    -e 's/step<12/step<48/; s/step<11/step<47/' \
    -e 's/k<=4/k<=(memo?0:4)/' research/geocentric4/commands.cpp > "$src"
grep -Fq 'for (bool typed:{!memo})' "$src"
g++ -std=c++17 -O2 -Wall -I"$1" "$src" -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$2"
