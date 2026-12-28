#!/usr/bin/env bash
# Usage: bash rerun.sh /absolute/path/to/pinned/hermes-agent /absolute/path/new.csv
# Run with Hermes dependencies installed, Python 3.12, x86-64 Linux.
set -euo pipefail
checkout=$(realpath "$1")
output=$(realpath -m "$2")
test ! -e "$output"
cd "$(dirname "$0")/../../.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
(
cd "$work"
curl -fsSL --retry 4 -o llama.zip https://github.com/ggml-org/llama.cpp/releases/download/b6062/llama-b6062-bin-ubuntu-x64.zip
echo "60b45c227a66f21a8d073512f0f9b2462fd96c5588fe2a9ec1b7316e68afbe0e  llama.zip" | sha256sum -c -
unzip -q llama.zip -d llama
test -n "$(find llama -name llama-server -type f -print -quit)"
mkdir weights
curl -fsSL --retry 3 -o weights/qwen.gguf 'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf'
curl -fsSL --retry 3 -o weights/qwen3.gguf 'https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf'
curl -fsSL --retry 3 -o weights/smol.gguf 'https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct-GGUF/resolve/593b5a2e04c8f3e4ee880263f93e0bd2901ad47f/smollm2-360m-instruct-q8_0.gguf'
)
(
cd "$work"
for header in include/llama.h ggml/include/{ggml,ggml-alloc,ggml-backend,ggml-cpu,ggml-opt}.h; do
    curl -fsSL --retry 3 "https://raw.githubusercontent.com/ggml-org/llama.cpp/b6062/$header" -o "${header##*/}"
done
sha256sum -c - <<'DIGESTS'
8344c5eb56ce9d0e0d45e1ef59846e0dcd0e4f84eb9bb68a6126252247bc0338  ggml-alloc.h
4e48987475e38d75dd91eb4fe18462c869b7d070f67b883a01212ea8027c947c  ggml-backend.h
9272845c82bb6af8f9f0af4442c82f7c002a3830591f0cf8f0080f8081636f48  ggml-cpu.h
cd0dfc2e127579d6a5aefabedbd90ff72bfadea1e87cbbb1c257f4b18f5e44e8  ggml-opt.h
6c3bcddbdebf558b92744babe808949aaa685ba4e5c09cc72c9e786ee7a89200  ggml.h
f295a651e2610a8762074469941cc5d88dcb32d58589e466342dfe5a14740e05  llama.h
DIGESTS
)
export GGML_DIR=$(dirname "$(find "$work/llama" -name libllama.so -type f -print -quit)")
d=calibration/hermes_desk/skill_rejections
g++ -std=c++17 -Wall -O2 -I"$work" "$d/probe.cpp" -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$work/probe"
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
timeout 5400 python -m calibration.hermes_desk.skill_rejections.collect \
    "$work/probe" "$work/weights" "$checkout" "$output"
python -m calibration.hermes_desk.skill_rejections.score "$output"
lean --run "$d/Replay.lean" "$output" > "$work/replay"
python -m calibration.hermes_desk.skill_rejections.verify "$output" "$work/replay"
