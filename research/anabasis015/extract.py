"""Materialize #473's deletion proposals from a trusted local checkout."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys


def pack(rows):
    return sum(1 << (2*(x-1) + bit) for x, bit in rows)


def extract(directory):
    source = directory/"keep.py"
    if sha256(source.read_bytes()).hexdigest() != "787818ca06a36467547d7eaf7772bf51b6496db49d06c9762b7ac1ffcf2cac0a":
        raise ValueError("expected the registered 014 encoder")
    module = runpy.run_path(str(source))
    if module["commitment"]() != "1a313b45c940dafe2d265a67b04a3947cbb137410016d9109d0e20146279fefa":
        raise ValueError("014 selection mismatch")
    for archive in module["panel"]():
        try:
            chosen = module["keep"](archive)
        except ValueError:
            continue
        if len(chosen) < len(archive):
            yield f"{pack(archive):04x} {pack(chosen):04x}"


if __name__ == "__main__":
    print(*extract(Path(sys.argv[1])), sep="\n")
