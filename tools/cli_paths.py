"""Path arguments shared by the offline reporting tools."""
import argparse
from pathlib import Path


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
