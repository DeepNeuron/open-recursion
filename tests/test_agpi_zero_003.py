import json
from pathlib import Path
import subprocess
import sys

import pytest

from research.agpi_zero_003 import protocol as p

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_003"


def test_replay():
    assert subprocess.check_output([sys.executable, str(ROOT/"measure.py")]) == (ROOT/"report.json").read_bytes()
    subprocess.run([sys.executable, str(ROOT/"independent.py")], check=True)


def test_evidence_boundary():
    with pytest.raises(ValueError, match="Boolean"):
        p.propose("0"*32, "blocks", lambda *_: 1)
    with pytest.raises(ValueError, match="bad table"):
        p.propose("0"*31, "blocks", lambda *_: True)


@pytest.mark.parametrize("t", ["0"*32, "1"*32, "01"*16])
def test_extreme_tables_and_rollback(t):
    for bad in range(39):
        replies = []
        def ask(width, guess):
            replies.append(width)
            return (guess == ((p.A+p.B) & ((1 << width)-1))) ^ (len(replies) == bad)
        outcome = p.propose(t, "blocks", ask)
        assert len(dict(outcome.accepted)) == 32
        assert "".join(str(b) for _, b in sorted(outcome.accepted)) == "01100110100101101001011010011001"
        assert outcome.calls == (38 if not bad else 40 if bad >= 36 else 41)


def test_boundary_is_real():
    report = json.loads((ROOT/"report.json").read_text())
    assert report["two_fault"][:4] == [0, 1, 1, 1]
