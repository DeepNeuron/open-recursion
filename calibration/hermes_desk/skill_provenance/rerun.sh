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
export SERVER=$(find "$work/llama" -name llama-server -type f -print -quit)
chmod +x "$SERVER"
cat > "$work/launch" <<'EOF'
#!/bin/sh
export LD_LIBRARY_PATH="$(dirname "$SERVER")"
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
EOF
chmod +x "$work/launch"
timeout 5400 python -m calibration.hermes_desk.skill_provenance.collect \
    "$work/launch" "$work/weights" "$checkout" "$output"
python -m calibration.hermes_desk.skill_provenance.score "$output"
