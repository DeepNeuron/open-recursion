#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
p=calibration/hermes_desk/p055
lean -j1 -DwarningAsError=true "$p/Lexical.lean"
