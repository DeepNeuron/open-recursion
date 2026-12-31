from itertools import product, combinations
from hashlib import sha256

from research.sovereign_013.principle import (
    ROOT, MENU, step, run, words, exact, infer, library, design, acquire, audit,
    moment, schedules, observed, score, sign, json)
from research.sovereign_013.frame import gate, fixtures, CONFLICT, FACTS


def test_preregistration():
    assert sha256((ROOT/'menu.json').read_bytes()).hexdigest() in (
        ROOT.parents[1]/'prereg/PRE-8613.yaml').read_text()
    assert MENU['degrees']==list(range(4)) and MENU['shots']==list(range(2,17,2))
    assert list(MENU['buttons'])==list('R+-')


def test_exhaustive():
    report = json.loads((ROOT/'report.json').read_text())
    assert report==audit()
    assert (report['words'],report['closed'],report['readouts'],report['pairs'])==(7108,308,6,1)
    assert sum(t['trials'] for t in report['degrees'])==81000
    assert sum(t['incorrect'] for t in report['degrees'])==0


def test_affine_and_closed():
    assert len(set(words()))==sum((n+1)*3**n for n in range(7))
    for w in words():
        assert infer(w)==exact(w)
        if infer(w) is not None:
            for s in ((-9,8),(10,-2)):
                assert run(s,w)[1]==s
    assert min(len(w)-1 for w in words() if exact(w) and exact(w)[1])==6


def test_passive_and_cost():
    for x,v in product(range(-4,5),repeat=2):
        for n in range(8):
            w='R'*n+'|'
            assert run((x,v),w)[0]==run((-x,-v),w)[0]
        for d in MENU['degrees']:
            p=design(d)
            assert p['presses']==6*p['shots']
            assert acquire((x,v),p)[1]==(x,v)
            assert acquire((x,v),p,0)[0]==[(x*x)]*p['shots']
            assert acquire((x,v),p,-1)[0]==acquire((-x,-v),p,1)[0]


def test_minimum_balanced_schedule():
    for d,n in enumerate((2,4,8,16)):
        assert design(d)['shots']==n
        # Direct partition of index powers, independent of schedule generation.
        for k in range(2,n+1,2):
            works = [seq for seq in combinations(range(k),k//2)
                     if all(2*sum(i**j for i in seq)==sum(i**j for i in range(k))
                            for j in range(1,d+1))]
            assert len(works)==(2 if k==n else 0)
            assert len(works)==2*len(list(schedules(k,d)))
        assert moment(design(d)['weights'],d+1)!=0


def test_frozen_canaries():
    f=fixtures()
    assert json.loads(json.dumps(f))==json.loads((ROOT/'principle.ecanary.json').read_text())
    assert [r['name'] for r in f[1:12]]==MENU['controls']
    assert [r['decision'] for r in f]==[
        'RIGHT','NO_GAIN','REJECT','NO_GAIN','UNRESOLVED','UNRESOLVED','UNRESOLVED',
        'LEFT','UNRESOLVED','UNRESOLVED','UNRESOLVED',CONFLICT,'LEFT','LEFT','LEFT','RIGHT']
    assert f[2]['before']['failure']=='opposites tie'
    assert f[4]['naive']==0 and f[5]['naive']==-1
    assert sum(row['decision']=='LEFT' for row in f)==4


def test_preservation_and_margin():
    e=fixtures()[0]['attempt']
    for field in FACTS:
        assert gate(FACTS,{k:v for k,v in FACTS.items() if k!=field},e)=='REJECT'
    for error in range(-12,13):
        reads=e['reads'].copy()
        reads[0]+=error
        r=gate(FACTS,FACTS,dict(e,reads=reads,error=abs(error)))
        assert r in ('RIGHT','UNRESOLVED')
    assert score([1,None],[1,-1]) is None
    assert score([],[1,-1]) is None
    assert score([True,1],[1,-1]) is None
    assert gate(FACTS,FACTS,dict(e,error=-1))=='UNRESOLVED'
    assert gate(FACTS,FACTS,dict(e,cost=0))=='UNRESOLVED'
