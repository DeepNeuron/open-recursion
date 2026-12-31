import json

from research.sovereign_014.audit import ROOT
from research.sovereign_014.repair import experiment
from research.sovereign_014.consensus import repair, replay


def test_single_deletion_limits():
    rows = experiment()
    assert json.loads(json.dumps(rows)) == json.loads((ROOT / "repair.json").read_text())
    assert rows['1']['suspects'] == [17]
    assert rows['0']['suspects'] == rows['2']['suspects'] == []
    assert rows['1']['repaired']['codes'] == 181
    assert rows['2']['codes'] == 172
    assert rows['affine'][0] == rows['linear'][0] == rows['witness_violations'] == 18


def test_budgeted_search():
    a, b, c = replay()
    assert [a, b, c] == json.loads((ROOT / "consensus.json").read_text())
    assert a['after']['codes'] == b['after']['codes'] == 181
    assert not c['candidates']


def test_no_silent_tie_break():
    a, b = ((0, 0, 0), (0, 0, 1)), ((0, 0, 0), (1, 0, 0))
    assert repair([a, b], 1, 1) == [[0], [1]]
