import json
from itertools import product
from pathlib import Path

import pytest

from research.parallax.past import census, openra


def test_census():
    data = census.census()
    assert data == json.loads(Path(census.__file__).with_name('counts.json').read_text())
    assert (data['tables'], data['pairs'], data['errors']) == (6**6, 3*6**6, [])
    # Pick singleton, two distinct immediate rows, then non-stable transitions.
    assert data['gap'] == 3 * 4 * 3 * (27**2 - 15**2)


def test_reuse_labels_and_predict_next_observation():
    view = (0, 0, 1, 1, 1)
    table = [[(0, t)] for t in (0, 2, 0, 3, 3)]
    levels = census.refine(table, view)
    assert len(set(levels[-1])) == 4
    memory = census.pack(view, levels[-1])
    assert memory == (0, 1, 0, 1, 1)
    transitions = {}
    for s, ((y, t),) in enumerate(table):
        key = view[s], memory[s]
        triple = y, view[t], memory[t]
        assert transitions.setdefault(key, triple) == triple


def test_reachable_delayed_bits():
    for n in range(1, 9):
        # Shift in the chosen action. Every state reachable from zero in n steps.
        table = [[(s >> (n-1), (2*s+a) % (2**n)) for a in range(2)]
                 for s in range(2**n)]
        levels = census.refine(table, [0]*len(table))
        assert [len(set(row)) for row in levels] == [2**k for k in range(n+1)]
        assert census.witness(table, 0, 1) == (0,)*n
        for word in product((0, 1), repeat=n):
            s = 0
            for a in word:
                s = table[s][a][1]
            assert tuple(census.replay(table, s, (0,)*n)) == word


REPORT = """ReportVersion: 1
Status: Success
EndReason: MaxTicks
Seed: 12
EngineVersion: test
ModVersion: test
Language: en
Difficulty:
MapUid: abc
WorldTick: 500
NetFrame: 501
FinalSyncHash: -77
IsGameOver: False
LastVerifiedSyncFrame: -1
TPS: 99
Players:
\t0:
\t\tInternalName: GDI
\t\tWinState: Lost
\t\tObjectives:
\t\t\t0:
\t\t\t\tType: Primary
\t\t\t\tRequired: true
\t\t\t\tState: Failed
\t\t\t\tDescription: Gate: North
"""


def test_endpoint():
    assert not openra.compare(REPORT, REPORT.replace('TPS: 99','TPS: 77'))
    for old, new in [('Lost','Won'), ('Failed','Completed'), ('500','501'), ('abc','xyz')]:
        assert openra.compare(REPORT, REPORT.replace(old, new))
    playback = REPORT.replace('MaxTicks', 'ReplayFinished').replace(': -1', ': 60')
    assert not openra.compare(REPORT, playback, True)
    assert openra.compare(REPORT, playback) == ['EndReason']
    with pytest.raises(ValueError):
        openra.compare(REPORT, playback.replace(': 60', ': -1'), True)


@pytest.mark.parametrize('other', [REPORT.replace('-77','0'), REPORT+'Seed: 1',
                                  REPORT.replace('Success','StallTimeout'),
                                  REPORT.replace('State: Failed','State:')])
def test_no_false_pass(other):
    with pytest.raises(ValueError):
        openra.compare(other, other)


def test_sales_oracle_memory_and_evidence_loss():
    from research.parallax.past import sales

    table, view, bounds = sales.benchmark()
    levels = census.refine(table, view)
    assert [len(set(census.pack(view, level))) for level in levels] == [1, 4, 16]
    assert bounds == (-2, 3, 5)
    assert sales.retry() == [('failed', 'first'), ('failed', 'duplicate')]
