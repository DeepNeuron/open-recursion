#!/usr/bin/env bash
# Single-thread CPU inference for the separate word/action task.
set -euo pipefail
cd "$(dirname "$0")/../.."
src=$(mktemp --suffix=.cpp)
trap 'rm -f "$src"' EXIT
python -m research.geocentric8.reader | sed 's/n_threads=4/n_threads=1/;s/n_threads_batch=4/n_threads_batch=1/;s/auto model = llama_model_load_from_file(argv\[1\], llama_model_default_params());/auto cfg=llama_model_default_params(); cfg.use_mmap=false; auto model=llama_model_load_from_file(argv[1],cfg);/' > "$src"
grep -q 'cfg.use_mmap=false' "$src"
grep -q 'par.n_threads=1; par.n_threads_batch=1;' "$src"
g++ -std=c++17 -O2 -Wall -I"$1" "$src" -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$2"
