#!/usr/bin/env bash
# Reuse Part IV's typed command reader, omitting its free completions.
set -euo pipefail
cd "$(dirname "$0")/../.."
src=$(mktemp --suffix=.cpp)
trap 'rm -f "$src"' EXIT
sed 's/for (bool typed:{false,true})/for (bool typed:{true})/' research/geocentric4/commands.cpp > "$src"
grep -Fq 'for (bool typed:{true})' "$src"
g++ -std=c++17 -O2 -Wall -I"$1" "$src" -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$2"
