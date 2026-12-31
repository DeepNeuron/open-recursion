from itertools import product
from pathlib import Path
import subprocess
import sys

import pytest

from research.agpi_zero_004.distrust import examine

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_004"


def test_public_replay():
    output = subprocess.check_output([sys.executable, str(ROOT / "measure.py")])
    assert output == (ROOT / "report.json").read_bytes()
    subprocess.run([sys.executable, str(ROOT / "independent.py")], check=True)


def test_actual_questioner_on_every_short_dialogue():
    # Vary guesses with the observed prefix. Rescore each real query.
    for n in range(1, 6):
        for checks in range(4):
            for replies in product((True, False), repeat=n+checks):
                seen = []

                def ask(width, proposal):
                    seen.append((width, proposal))
                    return replies[len(seen)-1]

                a = examine(n, checks, lambda i, w: (i+w.bit_count()) % 2, ask)
                assert [k for k, _ in seen] == list(range(1, n+1)) + [n]*checks
                assert seen[n:] == [(n, a.draft)]*checks
                costs = [sum(((w % (1 << k)) == q) != r
                             for (k, q), r in zip(seen, replies, strict=True))
                         for w in range(1 << n)]
                assert min(costs) == a.minimum_errors
                for w, cost in enumerate(costs):
                    if cost == 0:
                        assert a.released == w
                    elif cost <= checks:
                        assert a.released is None


def test_inconsistency_does_not_localize_the_error():
    def run(true_word, bad):
        transcript = []

        def ask(n, q):
            r = (q == true_word % (1 << n)) ^ (len(transcript)+1 in bad)
            transcript.append((n, q, r))
            return r

        return examine(2, 2, lambda *_: 0, ask), transcript

    # One false data reply or two false denials give identical evidence.
    a, trace = run(2, {2})
    assert (a, trace) == run(0, {3, 4})
    assert a.minimum_errors == 1 and a.released is None
    assert run(0, {2, 3, 4}) == run(2, set())


@pytest.mark.parametrize("n,k,g,r", [(0, 1, 0, True), (1, -1, 0, True),
                                      (1, 1, 2, True), (1, 1, 0, 1)])
def test_invalid_inputs(n, k, g, r):
    with pytest.raises(ValueError):
        examine(n, k, lambda *_: g, lambda *_: r)
