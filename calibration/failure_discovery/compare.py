"""Compare every ternary verdict on four inputs against the Lean checker."""

import subprocess
from collections import Counter
from itertools import product
from pathlib import Path

from .check import Verdict, audit


def main():
    run = subprocess.run(
        ["lean", "-DwarningAsError=true", "--run", str(Path(__file__).with_name("FailureDiscovery.lean"))],
        check=True, stdout=subprocess.PIPE, text=True,
    )
    # Generate canonical partitions independently by renaming arbitrary labels.
    partitions = set()
    for labels in product("abcd", repeat=4):
        names = {}
        partitions.add("".join(str(names.setdefault(x, len(names))) for x in labels))
    codes = {Verdict.INVARIANT: "I", Verdict.VIOLATION: "V", Verdict.UNRESOLVED: "?"}
    counts = Counter()
    for line in run.stdout.splitlines():
        key, verdicts = line.split()
        partitions.remove(key)
        for vals, code in zip(product((None, False, True), repeat=4), verdicts, strict=True):
            reports = {i: v for i, v in enumerate(vals) if v is not None}
            result = audit(dict(enumerate(key)), reports)
            if codes[result.verdict] != code:
                raise AssertionError((key, vals, result, code))
            counts[result.verdict.value] += 1
    if partitions or counts.total() != 1215:
        raise ValueError("incomplete comparison")
    print(counts.total(), "agree", dict(counts))


if __name__ == "__main__":
    main()
