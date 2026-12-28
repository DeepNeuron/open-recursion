#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
lean -j1 -DwarningAsError=true calibration/hermes_desk/p054b/Thickness.lean
