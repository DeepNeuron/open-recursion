"""Counterexamples and exact checks for Affinity V."""
from itertools import product
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

HERE = Path(__file__).resolve().parents[1] / 'research/affinity005'
memory = runpy.run_path(str(HERE / 'memory.py'))
infer, recover = memory['infer'], memory['recover']


def test_registered_replay():
    saved = (HERE / 'audit.json').read_bytes()
    assert subprocess.check_output([sys.executable, '-B', 'audit.py'], cwd=HERE) == saved
    stats = json.loads(saved)
    assert sum(s['records'] for s in stats.values()) == 3731
    assert all(s['mismatches'] == 0 and s['first'] is None for s in stats.values())
    assert [stats[m]['clean_unique'] for m in memory['MODES']] == [357, 25, 91, 25]
    exact = stats['exact']
    assert exact['ambiguous_forced'] == exact['records'] - exact['singleton'] == 735
    assert exact['ambiguous_positive'] == 140


def test_same_policy_different_pasts():
    result = recover(3, 3, 7)
    assert set(result['examples']) == {'AABBAB', 'ABAABB'}
    assert result['losses'] == [[3], [2, 3], [1, 2]]
    assert result['orders'] == ['<<<', '?<<', '>?<']


def test_inherited_transfer_and_error():
    assert recover(1, 1, 1)['examples'] == ['AB']
    for mode in ('baseline', 'error'):
        assert set(recover(1, 1, 1, mode)['examples']) == {'AB', 'BA'}
    assert infer(1, 1, 0, 'baseline')['histories'] == 1
    assert infer(1, 1, 0, 'error')['histories'] == 2
    assert recover(2, 2, -1, 'error')['examples'] == ['BBAA']
    assert recover(2, 2, 6, 'baseline')['examples'] == ['AABB']


def test_empty_unobserved_and_extreme():
    assert recover(0, 0, 0)['examples'] == ['']
    assert recover(0, 6, mode='local')['examples'] == ['BBBBBB']
    assert infer(3, 2, mode='local')['orders'] == ['??']*3
    assert recover(10, 8, 80)['examples'] == ['A'*10+'B'*8]
    assert infer(10, 8, 0)['losses'] == [[0]]*10


def test_witnesses_against_pair_count():
    groups = {}
    for n in range(10):
        for w in product('AB', repeat=n):
            z = sum(w[i] == 'A' and w[j] == 'B' for i in range(n) for j in range(i+1, n))
            groups.setdefault((w.count('A'), w.count('B'), z), set()).add(''.join(w))
    for key, group in groups.items():
        got = recover(*key, limit=1024)['examples']
        assert len(got) == len(group) and set(got) == group


@pytest.mark.parametrize('args', [
    (1, 1, -1), (3, 3, 10), (1, 1, 4, 'baseline'), (1, 2, -2, 'error'),
    (0, 2, 0, 'local'), (1, 1, None), (1, 1, 0, 'other'), (-1, 1, 0),
    (True, 2, 1), (100, 1, 1)])
def test_reject_impossible_or_malformed(args):
    with pytest.raises(ValueError):
        infer(*args)
