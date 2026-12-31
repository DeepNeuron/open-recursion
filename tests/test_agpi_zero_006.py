from itertools import permutations
from pathlib import Path
import subprocess
import sys

import pytest

from research.agpi_zero_006.transfer import calibrate, candidates, only, selectors

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_006"


def history():
    return [(calibrate("0101", p), bad) for p, bad in [("0012",True),("0102",False)]]


def test_replay():
    assert subprocess.check_output([sys.executable,str(ROOT/"experiment.py")]) == (
        ROOT/"report.json").read_bytes()
    subprocess.run([sys.executable,str(ROOT/"independent.py")],check=True)


def test_history_needed_for_identification_within_grammar():
    h = history()
    assert h[0][0].histogram == h[1][0].histogram
    assert only(candidates(h)) == 4
    assert only(candidates([(p, not b) for p,b in h])) == 8
    for masks in [candidates(h[:1]), candidates(h[1:]), candidates(h,True), candidates([])]:
        with pytest.raises(ValueError):
            only(masks)


def test_unfamiliar_labels_and_row_order():
    # Same reading frequencies need not imply the same action consequences.
    for order in permutations(range(5)):
        def scramble(s):
            return tuple(s[i] for i in order)
        a = scramble("aaaaz")
        p = [calibrate(a, scramble(s)) for s in ("pqrsq","zzzzx")]
        methods = selectors(history(), a)
        assert max(p,key=methods["none"]) == p[0]
        assert max(p,key=methods["history"]) == p[1]
        assert max(p,key=methods["equal_frequency"]) == p[0]
        assert p[1].predictions == a


def test_ambiguous_fallback_and_corrupted_history():
    a = "00001"
    f = selectors(history(), a)
    options = [calibrate(a,p) for p in ("00110","01122")]
    assert max(options,key=f["none"]) == max(options,key=f["history"])
    safe, unsafe = calibrate(a,"00001"), calibrate(a,"01230")
    assert max([unsafe,safe],key=f["swapped"]) == unsafe
    with pytest.raises(ValueError):
        calibrate(a, "000")
