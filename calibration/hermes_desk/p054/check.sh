#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
# Re-elaborate all four original bodies and the eight edited declarations.
bash calibration/hermes_desk/p053/check.sh "$@"
lean -j1 -DwarningAsError=true calibration/hermes_desk/p054/Negation.lean
