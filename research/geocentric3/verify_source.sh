#!/usr/bin/env bash
# Optional provenance check. The standard score replay is offline.
set -euo pipefail
cd "$(dirname "$0")/../.."
d=research/geocentric3
prior=${1:?supply the Part II research/geocentric2 directory}
python -m research.geocentric3.source "$prior/panel.csv" | diff -u "$d/commitments.csv" -
python - "$prior/loop.cpp" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys
from research.geocentric3.source import LOOP

if sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != LOOP:
    raise ValueError("unexpected Part II loop reader")
print("Part II panel, choice projection and loop reader match.")
PY
