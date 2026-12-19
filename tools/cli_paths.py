"""Input paths shared by the offline reporting tools."""
import argparse
import errno
from pathlib import Path
from stat import S_ISREG

import validate


def load_yaml(path: Path):
    """Read a record from a stable checkout using the validator's parser."""
    # Check before opening. A named pipe can wait indefinitely for a writer.
    # stat() preserves missing paths and access errors for each caller.
    if not S_ISREG(path.stat().st_mode):
        raise OSError(errno.EINVAL, "expected a regular file", str(path))
    return validate.load_yaml(path)


class ReportRoot(argparse.Action):
    """Require a nonempty directory argument and reject conflicting repeats."""

    def __call__(self, parser, namespace, value, option_string=None):
        # Path("") selects the current directory before the tool can tell.
        if value == "":
            raise argparse.ArgumentError(self, "expected a nonempty path (use '.' for the current directory)")
        path = Path(value)
        previous = getattr(namespace, self.dest)
        if previous is not self.default and path != previous:
            raise argparse.ArgumentError(self, "conflicting directory arguments")
        setattr(namespace, self.dest, path)
