from pathlib import Path
import subprocess
import sys

from research.agpi_zero_008.consolidate import (
    ALIGN, WORDS, answer, capture, consolidate, groups, plan, programs
)

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_008"


def test_report():
    assert subprocess.check_output([sys.executable, str(ROOT / "experiment.py")]) == (
        ROOT / "report.json").read_bytes()
    subprocess.run([sys.executable, str(ROOT / "independent.py")], check=True)


def test_scope_cues_and_surprises():
    for cue, available in [(True,True), (False,True), (None,True), (True,False)]:
        # Default to alignment on missing cue. Replaying the original label
        # after expiry permits exactly its old programs.
        wide = bool(cue and available)
        cells = groups(lambda w: consolidate(capture(w), wide))
        for i, w in enumerate(WORDS):
            tag = consolidate(capture(w), wide)
            cell = cells[tag]
            for goal in list(ALIGN) + [1 << i]:
                p = plan(cell, goal)
                if goal == 1 << i and not wide:
                    assert p is None
                    continue
                reads = []
                def ask(j):
                    reads.append(j)
                    return w[j-1]
                assert answer(p, ask) == ((goal >> i) & 1)
                assert len(reads) <= 1


def test_scope_expansion_is_irreversible_after_expiry():
    x,y = (0,0,0,0),(0,1,1,0)
    assert capture(x)[0] == capture(y)[0]
    assert consolidate(capture(x),True) != consolidate(capture(y),True)
    old = groups(lambda w: capture(w)[0])
    assert all(len(programs(c)) == 8 for c in old)
    assert all(plan(c, c & -c) is None for c in old)


def test_fixed_read_before_goal_and_reversal():
    for c in groups(lambda w: w[:3]):
        assert all(i in (0,4) for i,_ in programs(c).values())
    for c in groups(lambda w: consolidate(capture(w),True)):
        for p in programs(c).values():
            assert (answer(p, lambda _:0) != answer(p, lambda _:1)) == bool(p[0])


def test_fault_audit_is_outside_profile_universe():
    # Ten comparisons, one bad edge or none. For the same all-aligned
    # world the raw records differ. No fresh orientation read reveals it.
    def observation(bad):
        pairs = [(i,j) for i in range(5) for j in range(i+1,5)]
        archive = {p:int(p == bad) for p in pairs}
        recovered = []
        for i in range(1,5):
            votes = [archive[0,i]] + [archive[0,j] ^ archive[min(i,j),max(i,j)]
                                     for j in range(1,5) if j != i]
            recovered.append(int(sum(votes)>2))
        return tuple(recovered), archive[0,1]
    x, a = observation(None)
    y, b = observation((0,1))
    assert x == y and capture(x) == capture(y) and a != b
