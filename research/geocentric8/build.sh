#!/usr/bin/env bash
# Compile three isolated, syntax-only readouts on the same prefix.
set -euo pipefail
cd "$(dirname "$0")/../.."
src=$(mktemp --suffix=.cpp)
trap 'rm -f "$src"' EXIT
python -m research.geocentric8.reader > "$src"
g++ -std=c++17 -O2 -Wall -I"$1" "$src" -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$2"
