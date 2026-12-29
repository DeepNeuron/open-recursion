import json
from pathlib import Path

from research.parallax.math006 import audit, extensions, synthesis as s


def test_registered_panel():
    expected = json.loads(Path(audit.__file__).with_name('panel.json').read_text())
    assert audit.run() == expected


def test_exploratory_moves():
    assert extensions.run() == dict(two=248, atomic=240, both=256, isolated=8, reachable=248)


def test_distinct_barriers():
    initial = (1, 2, 4)
    local = (-1, -1, -1, 1, -1, 1, 1, -1)
    a = s.transform(local)
    assert all(s.evaluate(a, b)['score'] < s.evaluate(a, initial)['score']
               for b in s.neighbors(initial))
    assert s.synthesize(local, 2)[-1]['score'] == s.best(a, s.bases(3))['score']
    isolated = (-1, -1, -1, 1, 1, -1, -1, -1)
    a = s.transform(isolated)
    assert all(s.evaluate(a, b) is None for b in s.neighbors(initial))
    assert (1, 2, 7) in s.neighbors(initial, compound=True)
    assert s.evaluate(a, (1, 2, 7))['cost'] == 12
    assert s.synthesize(isolated, compound=True)[-1]['score'] > s.evaluate(a, initial)['score']
