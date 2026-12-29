#!/usr/bin/env bash
# Descriptive engineering run only. Keep the original build scripts intact.
set -euo pipefail
cd "$(dirname "$0")/../.."
src=$(mktemp --suffix=.cpp)
trap 'rm -f "$src"' EXIT
python -m research.geocentric8.reader |
  sed -e 's/n_threads=4/n_threads=1/' -e 's/n_threads_batch=4/n_threads_batch=1/' \
      -e 's/n_ubatch=256/n_ubatch=64/' \
      -e 's/auto model = llama_model_load_from_file(argv\[1\], llama_model_default_params());/auto cfg=llama_model_default_params(); cfg.use_extra_bufts=false; auto model=llama_model_load_from_file(argv[1],cfg);/' > "$src"
grep -q 'cfg.use_extra_bufts=false' "$src"
grep -q 'par.n_threads=1; par.n_threads_batch=1;' "$src"
grep -q 'n_ubatch=64' "$src"
g++ -std=c++17 -O2 -Wall -I"$1" "$src" -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$2"
