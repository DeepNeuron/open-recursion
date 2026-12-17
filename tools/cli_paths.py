"""Path arguments shared by the offline reporting tools."""
import argparse
from pathlib import Path


def nonempty_path(value: str) -> Path:
    # Path("") becomes ".", which can produce a valid report for the wrong tree.
    if value == "":
        raise argparse.ArgumentTypeError("expected a nonempty path (use '.' for the current directory)")
    return Path(value)
