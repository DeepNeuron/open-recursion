import hashlib
import json
from itertools import combinations, product
from research.sovereign_012 import instrument as m, margin, canaries


def load(name):
    return json.loads((m.ROOT / name).read_text())


def test_frozen_menu():
    h = hashlib.sha256((m.ROOT/'menu.json').read_bytes()).hexdigest()
    assert h in (m.ROOT.parents[1]/'prereg/PRE-8612.yaml').read_text()
    assert m.MENU['lengths'] == list(range(6,17))


def test_complete():
    result = json.loads(json.dumps(m.census()))
    assert result == load('report.json')
    t = result['totals']
    assert t['separated'] == t['pairs'] == 5938
    assert t['baseline'] < t['separated']
    assert t.get('wrong',0) == t.get('withheld',0) == 0
    assert sum(2*int(k)*v['pairs'] for k,v in result['byLength'].items()) == t['correct']


def test_population_and_phases():
    for n in m.MENU['lengths']:
        seen = set()
        for key, seqs in m.classes(n).items():
            for s in seqs:
                orbit = {m.rotate(s,d) for d in range(n)}
                assert min(orbit) == s and not seen.intersection(orbit)
                seen.update(orbit)
                assert tuple(m.direct(s,(0,i)) for i in range(n)) == key
        assert len(seen) == 2**n


def test_lean_witnesses():
    for a,b,k,counts in [('001011','001101',3,[1,0]),
                         ('000100111011','000110111001',4,[0,1])]:
        for p in product(range(len(a)), repeat=k-1):
            assert m.direct(a,p) == m.direct(b,p)
        t = m.invent(a,b)
        assert len(t) == k and [m.count(w,t) for w in (a,b)] == counts
        assert m.invent(b,a) == t


def test_search_order():
    for row in load('report.json')['examples'].values():
        a,b = row['a'],row['b']
        p = tuple(row['taps'])
        candidates = [c for c in combinations(range(len(a)),len(p))
                      if 0 in c and m.direct(a,c) != m.direct(b,c)]
        assert min(candidates,key=lambda c:(max(c),c)) == p


def test_canaries():
    controls = canaries.challenges()
    assert json.loads(json.dumps(controls)) == load('invention.ecanary.json')['controls']
    assert {c['name'] for c in controls} == set(m.MENU['controls']) | {'clean'}
    assert {c['name'] for c in controls if c['wrong']} == {
        'reversed clock','one count error','timing slip','outside rival list'}
    assert sum(c['verdict'] is None for c in controls) == 4
    assert m.decide(1,0,True) is None and m.decide(1,0,2) is None


def test_error_balls():
    assert json.loads(json.dumps(margin.audit())) == load('margin.json')
    for n in m.MENU['lengths']:
        all_sets = {margin.orbit(n,t) for k in [3,4] for t in combinations(range(n),k)}
        assert set(margin.unique(n,4)) == all_sets
    for x,y in product(range(4),repeat=2):
        for a,b in product(range(4),repeat=2):
            assert set(margin.ball([x,y])).isdisjoint(margin.ball([a,b])) == (abs(x-a)+abs(y-b)>2)
