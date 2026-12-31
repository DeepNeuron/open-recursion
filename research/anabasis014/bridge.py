"""Optional replay with pinned 013 code in a trusted local checkout."""
from hashlib import sha256
from pathlib import Path
import json
import runpy
import sys

from . import keep, score


def compare(directory):
    for name, digest in (
        ("reader.py", "f1be0f607cdacde3addfb79a9bc72adc818a5b65b557f7ea5d1fb1a62c74d6fb"),
        ("frozen.json", "4fe60cd2aaf30c3520c6da494ac4e27fe8e98379efb349060a26f831ee9a05d5"),
    ):
        if sha256((directory/name).read_bytes()).hexdigest() != digest:
            raise ValueError("expected pinned 013 inputs")
    reader = runpy.run_path(str(directory/"reader.py"))
    rules = json.loads((directory/"frozen.json").read_text())
    checks = reopened = 0
    for rows, truth in score.past():
        chosen = keep.keep(rows)

        def explain(words, archive):
            return {reader["contributors"](3, w) for w in reader["compatible"](words, archive)}

        old = explain(reader["atoms"](3), rows)
        for name, cases in rules.items():
            words = reader["language"](3, tuple(cases[0]["table"]))
            full, revised = explain(words, rows), explain(words, chosen)
            if full != revised or full != score.old_review(rows, name == "parity"):
                raise ValueError("changed 013 support")
            checks += 1
            if name == "union" and len(old) == 1 and truth not in old:
                reopened += old < revised and truth in revised
    if (checks, reopened) != (400, 69):
        raise ValueError("unexpected panel")
    print(f"013 matched {checks} supports, {reopened} false certainties reopened")


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
