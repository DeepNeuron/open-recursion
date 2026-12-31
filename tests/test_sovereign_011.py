import hashlib
import json
from itertools import product
from research.sovereign_011 import discovery as d, census as c

ROOT = d.Path(d.__file__).parent


def test_frozen():
    digest = hashlib.sha256((ROOT / 'menu.json').read_bytes()).hexdigest()
    assert digest in (ROOT.parents[1] / 'prereg/PRE-8611.yaml').read_text()
    assert len(d.probes(2)) == 21 and len(d.probes()) == 56
    assert len(set(d.panels())) == 256


def test_regenerate():
    result = json.loads(json.dumps(c.suite()))
    assert result == json.loads((ROOT / 'report.json').read_text())
    assert result['counts']['adaptiveSaving'] > 0
    assert result['counts']['optimalRight'] == 8*256


def test_lean_example():
    w = list(d.panels())[25]
    assert w == (21, 37, 51, 53, 30, 46, 52, 58)
    q = d.Planner(w)
    assert q.plan(255) == (2, 53)
    for x in w:
        ans, log = q.run(lambda p: d.flash(x, p), 2)
        assert ans == x % 2 and log[1][0] == (52 if log[0][1] else 51)
    for a, b in product(d.probes(), repeat=2):
        def record(x):
            return d.flash(x, a), d.flash(x, b)
        assert set(map(record, w[:4])) & set(map(record, w[4:]))


def test_replay_controls():
    cases = c.attacks()
    assert json.loads(json.dumps(cases)) == json.loads(
        (ROOT / 'discovery.ecanary.json').read_text())['controls']
    by = {x['name']: x for x in cases}
    assert set(by) == set(d.MENU['controls']) | {'clean'}
    assert by['clean']['trace'] == by['indistinguishable bypass']['trace']
    assert {x['name'] for x in cases if x['wrong']} == {
        'indistinguishable bypass', 'one flipped response', 'unmodeled trigger'}
    assert sum(x['answer'] is None for x in cases) == 4


def test_fail_closed():
    q = d.Planner(next(d.panels()))
    def unexpected(p):
        raise AssertionError('out of budget')
    assert q.run(unexpected, 0) == (None, [])
    for value in (True, False, None, 2, 0., "1"):
        assert q.run(lambda _: value, 99)[0] is None


def test_greedy_tie():
    q = d.Planner(list(d.panels())[1])
    assert q.plan(255, True) == (4, 30)
    assert q.plan(255) == (2, 54)
    assert q.pairs(q.rows[30]) + q.pairs(255 ^ q.rows[30]) == (
        q.pairs(q.rows[54]) + q.pairs(255 ^ q.rows[54]))


def test_switch_permutation():
    for panel in list(d.panels())[::11]:
        # Preserve A, reverse the remaining port names.
        mapped = [(x & 1) + sum(((x >> j) & 1) << (6-j) for j in range(1,6)) for x in panel]
        q, r = d.Planner(panel), d.Planner(mapped)
        assert q.plan(255)[0] == r.plan(255)[0]
        assert len(q.fixed()) == len(r.fixed())


def test_exploratory_ties():
    from research.sovereign_011.ties import losses
    assert len(losses()) == 2
